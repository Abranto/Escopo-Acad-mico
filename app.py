"""Aplicação web e ponto de entrada do projeto."""
import os

from flask import Flask, send_from_directory
from sqlalchemy import inspect, text

from config import config
from models import Relato, db
from api import api


def create_app(environment=None):
    app = Flask(__name__, template_folder=os.path.dirname(__file__))
    app.config.from_object(config[environment or os.environ.get("FLASK_ENV", "default")])
    db.init_app(app)
    app.register_blueprint(api)

    @app.get("/")
    def index():
        return send_from_directory(os.path.dirname(__file__), "index.html")

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "escopo-do-campus"}

    with app.app_context():
        db.create_all()
        _garantir_areas()
        if not Relato.query.first():
            _criar_dados_iniciais()
    return app


def _criar_dados_iniciais():
    exemplos = [
        ("Engenharia de Computação", "Circuitos I", "2026/1", "Interessante", "A matéria começa com muita prática. Na primeira aula já saí sabendo montar um circuito simples e o professor explica cada etapa sem pular o raciocínio.", "Tecnologia,Engenharias"),
        ("Psicologia", "Psicologia Social", "2026/1", "Normal", "A aula alterna textos curtos e conversa em grupo. Vale chegar com a leitura feita porque as melhores discussões acontecem a partir dos exemplos da turma.", "Saúde,Humanas"),
        ("Direito", "Direito Constitucional", "2026/2", "Dia de avaliação", "A avaliação cobra mais a aplicação dos conceitos do que a definição decorada. As revisões em sala ajudam bastante e os casos reais deixam o conteúdo menos abstrato.", "Direito,Humanas"),
    ]
    db.session.add_all([Relato(curso=c, materia=m, semestre=s, estado=e, texto=t, areas=a) for c, m, s, e, t, a in exemplos])
    db.session.commit()


def _garantir_areas():
    colunas = {coluna["name"] for coluna in inspect(db.engine).get_columns("relato")}
    if "areas" not in colunas:
        db.session.execute(text("ALTER TABLE relato ADD COLUMN areas VARCHAR(300) NOT NULL DEFAULT 'Geral'"))
        db.session.commit()
    classificacoes = {
        "%engenharia%": "Tecnologia,Engenharias",
        "%psicologia%": "Saúde,Humanas",
        "%medicina%": "Saúde",
        "%direito%": "Direito,Humanas",
        "%administra%": "Gestão",
    }
    for curso, areas in classificacoes.items():
        db.session.execute(text("UPDATE relato SET areas = :areas WHERE lower(curso) LIKE :curso AND (areas IS NULL OR areas = 'Geral')"), {"areas": areas, "curso": curso})
    db.session.commit()


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)