# criar_banco.py
import os
from app import create_app, db
from app import models  # importa todos os modelos para registrar no metadata

def criar_banco():
    app = create_app()

    # garante que a pasta instance exista
    os.makedirs(app.instance_path, exist_ok=True)

    with app.app_context():
        db.create_all()
        print('Banco de dados e tabelas criados com sucesso!')

if __name__ == '__main__':
    criar_banco()
