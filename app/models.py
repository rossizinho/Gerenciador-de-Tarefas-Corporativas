# app/models.py

from . import db, bcrypt, login_manager
from flask_login import UserMixin
from sqlalchemy import Enum as SQLAlchemyEnum
from datetime import datetime
import enum


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class Perfil(enum.Enum):
    Administrador = 'Administrador'
    Funcionario = 'Funcionário'


class StatusTarefa(enum.Enum):
    Em_Andamento = 'Em Andamento'
    Concluida = 'Concluída'


class Setor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), unique=True, nullable=False)
    usuarios = db.relationship('User', backref='setor', lazy=True)
    tarefas = db.relationship('Tarefa', backref='setor', lazy=True)

    def __repr__(self):
        return self.nome


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha_hash = db.Column(db.String(60), nullable=False)
    perfil = db.Column(SQLAlchemyEnum(Perfil), nullable=False)
    id_setor = db.Column(db.Integer, db.ForeignKey('setor.id'), nullable=True)
    tarefas_atribuidas = db.relationship('Tarefa', backref='responsavel', lazy=True)

    @property
    def senha(self):
        raise AttributeError('senha não é um atributo legível')

    @senha.setter
    def senha(self, senha_texto):
        self.senha_hash = bcrypt.generate_password_hash(senha_texto).decode('utf-8')

    def verificar_senha(self, senha_texto):
        return bcrypt.check_password_hash(self.senha_hash, senha_texto)

    def is_admin(self):
        return self.perfil == Perfil.Administrador


class Tarefa(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    descricao = db.Column(db.Text, nullable=True)
    data_criacao = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    prazo = db.Column(db.Date, nullable=True)
    prioridade = db.Column(db.Integer, nullable=False)
    status = db.Column(SQLAlchemyEnum(StatusTarefa), nullable=False, default=StatusTarefa.Em_Andamento)
    id_funcionario_atribuido = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    id_setor = db.Column(db.Integer, db.ForeignKey('setor.id'), nullable=False)