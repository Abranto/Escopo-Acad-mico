"""Recria o banco local com os dados demonstrativos da Iteração 1."""
from app import app, _criar_dados_iniciais
from models import Relato, db

with app.app_context():
    db.drop_all()
    db.create_all()
    _criar_dados_iniciais()
    print(f"Banco populado com {Relato.query.count()} relatos.")