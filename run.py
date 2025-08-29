from app import create_app, db
from app.models import User, Setor, Perfil

app = create_app()

with app.app_context():
    db.create_all()


    setores_a_criar = [
        "Desenvolvimento",
        "Suporte Técnico",
        "Marketing",
        "Comercial (Vendas)",
        "Recursos Humanos"
    ]


    for nome_setor in setores_a_criar:
        setor_existente = Setor.query.filter_by(nome=nome_setor).first()
        if not setor_existente:
            novo_setor = Setor(nome=nome_setor)
            db.session.add(novo_setor)


    db.session.commit()


    admin_user = User.query.filter_by(email='administrador@tightcorp.com').first()
    if not admin_user:

        setor_admin = Setor.query.filter_by(nome='Desenvolvimento').first()

        novo_admin = User(
            nome='Administrador',
            email='administrador@tightcorp.com',
            senha='admin123',
            perfil=Perfil.Administrador,
            setor=setor_admin
        )
        db.session.add(novo_admin)
        db.session.commit()


 if __name__ == '__main__':
   app.run(host='0.0.0.0', port=5000)
