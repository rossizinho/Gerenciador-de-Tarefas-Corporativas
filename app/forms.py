# app/forms.py

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, TextAreaField, DateField
from wtforms.validators import DataRequired, Email, EqualTo, ValidationError, Length
from wtforms_sqlalchemy.fields import QuerySelectField
from .models import User, Setor, Perfil

def setores_ativos():

    return Setor.query.filter(Setor.nome != 'A ser definido').all()

def funcionarios_ativos():
    return User.query.filter(User.perfil == Perfil.Funcionario).all()

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    senha = PasswordField('Senha', validators=[DataRequired()])
    submit = SubmitField('Login')

class RegistrationForm(FlaskForm):
    nome = StringField('Nome Completo', validators=[DataRequired(), Length(min=3, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    senha = PasswordField('Senha', validators=[DataRequired(), Length(min=6)])
    confirmar_senha = PasswordField('Confirmar Senha', validators=[DataRequired(), EqualTo('senha')])
    submit = SubmitField('Cadastrar')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Este email já está em uso. Por favor, escolha outro.')

class UsuarioForm(FlaskForm):
    nome = StringField('Nome Completo', validators=[DataRequired(), Length(min=3, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    senha = PasswordField('Senha', validators=[DataRequired(), Length(min=6)])
    confirmar_senha = PasswordField('Confirmar Senha', validators=[DataRequired(), EqualTo('senha')])
    perfil = SelectField('Perfil', choices=[('Funcionario', 'Funcionário'), ('Administrador', 'Administrador')], validators=[DataRequired()])
    setor = QuerySelectField('Setor', query_factory=setores_ativos, allow_blank=False, get_label='nome', validators=[DataRequired()])
    submit = SubmitField('Cadastrar Usuário')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Este email já está em uso. Por favor, escolha outro.')

class TarefaForm(FlaskForm):
    titulo = StringField('Título', validators=[DataRequired(), Length(min=5, max=200)])
    descricao = TextAreaField('Descrição')
    prazo = DateField('Prazo', format='%Y-%m-%d', validators=[DataRequired()])
    prioridade = SelectField('Prioridade', choices=[(1, '1 - Urgente'), (2, '2 - Alta'), (3, '3 - Média'), (4, '4 - Baixa')], coerce=int, validators=[DataRequired()])
    responsavel = QuerySelectField('Atribuir a', query_factory=funcionarios_ativos, allow_blank=False, get_label='nome', validators=[DataRequired()])
    submit = SubmitField('Criar Tarefa')

# NOVO FORMULÁRIO PARA EDIÇÃO DE USUÁRIOS PELO ADMIN
class EditUserForm(FlaskForm):
    nome = StringField('Nome Completo', validators=[DataRequired(), Length(min=3, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    perfil = SelectField('Perfil', choices=[(p.name, p.value) for p in Perfil], validators=[DataRequired()])
    setor = QuerySelectField('Setor', query_factory=setores_ativos, allow_blank=False, get_label='nome', validators=[DataRequired()])
    submit = SubmitField('Salvar Alterações')