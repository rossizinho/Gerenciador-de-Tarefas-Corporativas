# app/routes.py

from flask import Blueprint, render_template, url_for, flash, redirect, request, abort
from flask_login import login_user, current_user, logout_user, login_required
from functools import wraps
from . import db
from .models import User, Tarefa, Setor, Perfil, StatusTarefa
from .forms import LoginForm, RegistrationForm, UsuarioForm, TarefaForm, EditUserForm

main = Blueprint('main', __name__)


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            abort(403)
        return f(*args, **kwargs)

    return decorated_function


@main.route("/")
@main.route("/home")
def home():
    if current_user.is_authenticated:
        if current_user.is_admin():
            return redirect(url_for('main.admin_dashboard'))
        else:
            return redirect(url_for('main.funcionario_dashboard'))
    return redirect(url_for('main.login'))


@main.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.home'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.verificar_senha(form.senha.data):
            login_user(user)
            flash('Login realizado com sucesso!', 'success')
            return redirect(url_for('main.home'))
        else:
            flash('Login falhou. Verifique seu email e senha.', 'danger')
    return render_template('login.html', title='Login', form=form)



@main.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.login'))


@main.route("/dashboard")
@login_required
def funcionario_dashboard():
    if current_user.is_admin():
        return redirect(url_for('main.admin_dashboard'))

    query = Tarefa.query.filter_by(id_funcionario_atribuido=current_user.id)

    f_prioridade = request.args.get('prioridade', '')
    f_prazo = request.args.get('prazo', '')

    if f_prioridade:
        query = query.filter(Tarefa.prioridade == f_prioridade)
    if f_prazo:
        query = query.filter(Tarefa.prazo == f_prazo)

    tarefas = query.order_by(Tarefa.prazo.asc()).all()

    return render_template('funcionario_dashboard.html',
                           title='Minhas Tarefas',
                           tarefas=tarefas,
                           f_prioridade=f_prioridade,
                           f_prazo=f_prazo)


@main.route("/admin/dashboard")
@login_required
@admin_required
def admin_dashboard():
    query = Tarefa.query

    # Pega os valores do filtro da URL
    f_status = request.args.get('status', '')
    f_funcionario = request.args.get('funcionario', '')
    f_setor = request.args.get('setor', '')

    # Aplica os filtros na busca ao banco de dados
    if f_status:
        query = query.filter(Tarefa.status == StatusTarefa[f_status])
    if f_funcionario:
        query = query.filter(Tarefa.id_funcionario_atribuido == f_funcionario)
    if f_setor:
        query = query.filter(Tarefa.id_setor == f_setor)

    tarefas = query.order_by(Tarefa.prazo.asc()).all()

    funcionarios = User.query.filter(User.perfil == Perfil.Funcionario).all()
    setores = Setor.query.filter(Setor.nome != 'A ser definido').all()

    # A MUDANÇA ESTÁ AQUI: Enviamos os filtros de volta para a página
    return render_template('admin_dashboard.html',
                           title='Painel Admin',
                           tarefas=tarefas,
                           funcionarios=funcionarios,
                           setores=setores,
                           f_status=f_status,
                           f_funcionario=f_funcionario,
                           f_setor=f_setor)


@main.route('/admin/gerenciar_usuarios')
@login_required
@admin_required
def gerenciar_usuarios():
    usuarios = User.query.filter(User.id != current_user.id).order_by(User.nome).all()
    return render_template('gerenciar_usuarios.html', title="Gerenciar Usuários", usuarios=usuarios)


@main.route('/admin/editar_usuario/<int:user_id>', methods=['GET', 'POST'])  # <-- AQUI ESTÁ A CORREÇÃO
@login_required
@admin_required
def editar_usuario(user_id):
    user = User.query.get_or_404(user_id)
    form = EditUserForm(obj=user)

    if request.method == 'GET':
        form.perfil.data = user.perfil.name
        form.setor.data = user.setor

    if form.validate_on_submit():
        user.nome = form.nome.data
        user.email = form.email.data
        user.perfil = Perfil[form.perfil.data]
        user.setor = form.setor.data
        db.session.commit()
        flash('Usuário atualizado com sucesso!', 'success')
        return redirect(url_for('main.gerenciar_usuarios'))

    return render_template('editar_usuario.html', title="Editar Usuário", form=form, user=user)


@main.route("/admin/criar_usuario", methods=['GET', 'POST'])
@login_required
@admin_required
def criar_usuario():
    form = UsuarioForm()
    if form.validate_on_submit():
        novo_usuario = User(nome=form.nome.data, email=form.email.data, senha=form.senha.data,
                            perfil=Perfil[form.perfil.data], setor=form.setor.data)
        db.session.add(novo_usuario)
        db.session.commit()
        flash('Usuário criado com sucesso!', 'success')
        return redirect(url_for('main.admin_dashboard'))
    return render_template('criar_usuario.html', title='Criar Usuário', form=form)


@main.route("/admin/criar_tarefa", methods=['GET', 'POST'])
@login_required
@admin_required
def criar_tarefa():
    form = TarefaForm()
    if form.validate_on_submit():
        responsavel = form.responsavel.data
        nova_tarefa = Tarefa(titulo=form.titulo.data, descricao=form.descricao.data, prazo=form.prazo.data,
                             prioridade=form.prioridade.data, responsavel=responsavel, setor=responsavel.setor)
        db.session.add(nova_tarefa)
        db.session.commit()
        flash('Tarefa criada com sucesso!', 'success')
        return redirect(url_for('main.admin_dashboard'))
    return render_template('criar_tarefa.html', title='Criar Tarefa', form=form)


@main.route("/tarefa/<int:tarefa_id>/concluir", methods=['POST'])
@login_required
def concluir_tarefa(tarefa_id):
    tarefa = Tarefa.query.get_or_404(tarefa_id)
    if tarefa.responsavel != current_user and not current_user.is_admin():
        abort(403)
    tarefa.status = StatusTarefa.Concluida
    db.session.commit()
    flash('Tarefa marcada como concluída!', 'success')
    return redirect(request.referrer or url_for('main.home'))