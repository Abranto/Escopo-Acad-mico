"""Aplicação web e ponto de entrada do projeto."""
import os
import time

from flask import Flask, jsonify, redirect, request, send_from_directory, url_for
from flask_login import LoginManager, current_user, login_required, login_user, logout_user
from flask_wtf.csrf import CSRFProtect, generate_csrf
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from config import config
from models import AuditLog, Comentario, Curso, Relato, User, db
from api import api


login_manager = LoginManager()
csrf = CSRFProtect()


@login_manager.user_loader
def carregar_usuario(user_id):
    return db.session.get(User, int(user_id))


def create_app(environment=None):
    app = Flask(__name__, template_folder=os.path.dirname(__file__))
    app.config.from_object(config[environment or os.environ.get("FLASK_ENV", "default")])
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "login"
    csrf.init_app(app)
    app.register_blueprint(api)

    @app.after_request
    def security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; img-src 'self' data:"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        return response

    @app.get("/")
    def index():
        return send_from_directory(os.path.dirname(__file__), "index.html")

    @app.get("/publicar")
    @login_required
    def pagina_publicar():
        return send_from_directory(os.path.dirname(__file__), "publicar.html")

    @app.get("/login")
    def pagina_login():
        return send_from_directory(os.path.dirname(__file__), "login.html")

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "escopo-do-campus"}

    login_tentativas = {}

    @app.post("/login")
    def login():
        ip = request.remote_addr or "desconhecido"
        agora = time.monotonic()
        registro = login_tentativas.get(ip)
        if registro and registro[0] >= 5:
            if agora - registro[1] < 300:
                return jsonify({"erro": "Muitas tentativas. Aguarde 5 minutos."}), 429
            login_tentativas.pop(ip, None)

        dados = request.get_json(silent=True) or request.form
        username = (dados.get("username") or "").strip()
        password = dados.get("password") or ""
        usuario = User.query.filter_by(username=username).first()
        if usuario is None or not usuario.check_password(password):
            falhas = login_tentativas.get(ip)
            login_tentativas[ip] = ((falhas[0] + 1 if falhas else 1), agora)
            return jsonify({"erro": "Usuário ou senha inválidos."}), 401

        login_tentativas.pop(ip, None)
        login_user(usuario)
        return jsonify({"id": usuario.id, "nome": usuario.nome, "username": usuario.username, "perfil": usuario.perfil})

    @app.post("/cadastro")
    def cadastro():
        dados = request.get_json(silent=True) or request.form
        nome = (dados.get("nome") or "").strip()
        username = (dados.get("username") or "").strip()
        password = dados.get("password") or ""
        curso_id = dados.get("curso_id")

        if not 2 <= len(nome) <= 120:
            return jsonify({"erro": "Informe um nome entre 2 e 120 caracteres."}), 400
        if not 3 <= len(username) <= 30 or not username.replace("_", "a").replace("-", "a").replace(".", "a").isalnum():
            return jsonify({"erro": "O usuário deve ter de 3 a 30 caracteres: letras, números, ponto, hífen ou sublinhado."}), 400
        if not 8 <= len(password) <= 128:
            return jsonify({"erro": "A senha deve ter entre 8 e 128 caracteres."}), 400
        try:
            curso = db.session.get(Curso, int(curso_id))
        except (TypeError, ValueError):
            curso = None
        if curso is None:
            return jsonify({"erro": "Selecione um curso válido."}), 400
        if User.query.filter_by(username=username).first():
            return jsonify({"erro": "Esse usuário já está em uso."}), 409

        usuario = User(username=username, nome=nome, perfil="estudante", curso=curso)
        usuario.set_password(password)
        db.session.add(usuario)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify({"erro": "Não foi possível criar a conta. Tente outro usuário."}), 409

        login_user(usuario)
        return jsonify({"id": usuario.id, "nome": usuario.nome, "username": usuario.username, "perfil": usuario.perfil, "curso": curso.nome}), 201

    @app.get("/api/v1/cursos")
    def listar_cursos():
        busca = (request.args.get("busca") or "").strip()
        consulta = Curso.query
        if busca:
            consulta = consulta.filter(Curso.nome.ilike(f"%{busca}%"))
            cursos = consulta.order_by(Curso.nome).limit(30).all()
        else:
            cursos = consulta.filter(Curso.nome != "Outro").order_by(Curso.nome).limit(29).all()
            outro = Curso.query.filter_by(nome="Outro").first()
            if outro:
                cursos.append(outro)
        return jsonify([{"id": curso.id, "nome": curso.nome} for curso in cursos])

    @app.post("/api/v1/conta/curso")
    @login_required
    def mudar_curso():
        dados = request.get_json(silent=True) or {}
        try:
            curso = db.session.get(Curso, int(dados.get("curso_id")))
        except (TypeError, ValueError):
            curso = None
        if curso is None:
            return jsonify({"erro": "Selecione um curso válido."}), 400
        current_user.curso = curso
        db.session.commit()
        return jsonify({"curso_id": curso.id, "curso": curso.nome})

    @app.post("/logout")
    @login_required
    def logout():
        logout_user()
        return jsonify({"ok": True})

    @app.get("/api/v1/sessao")
    def sessao():
        if not current_user.is_authenticated:
            return jsonify({"autenticado": False, "csrf_token": generate_csrf()})
        return jsonify({"autenticado": True, "id": current_user.id, "nome": current_user.nome, "username": current_user.username, "perfil": current_user.perfil, "curso": current_user.curso.nome if current_user.curso else "Curso não informado", "curso_id": current_user.curso_id, "csrf_token": generate_csrf()})

    with app.app_context():
        db.create_all()
        _garantir_areas()
        _garantir_cursos()
        if not Relato.query.first():
            _criar_dados_iniciais()
    return app


def _criar_dados_iniciais():
    if not User.query.first():
        estudante = User(username="estudante", nome="Estudante CEUB", perfil="estudante")
        estudante.set_password("Estudante@123")
        moderador = User(username="moderador", nome="Moderador CEUB", perfil="moderador")
        moderador.set_password("Moderador@123")
        db.session.add_all([estudante, moderador])
        db.session.flush()
    else:
        estudante = User.query.filter_by(username="estudante").first()
    exemplos = [
        ("Engenharia de Computação", "Circuitos I", "2026/1", "Interessante", "A matéria começa com muita prática. Na primeira aula já saí sabendo montar um circuito simples e o professor explica cada etapa sem pular o raciocínio.", "Tecnologia,Engenharias"),
        ("Psicologia", "Psicologia Social", "2026/1", "Normal", "A aula alterna textos curtos e conversa em grupo. Vale chegar com a leitura feita porque as melhores discussões acontecem a partir dos exemplos da turma.", "Saúde,Humanas"),
        ("Direito", "Direito Constitucional", "2026/2", "Dia de avaliação", "A avaliação cobra mais a aplicação dos conceitos do que a definição decorada. As revisões em sala ajudam bastante e os casos reais deixam o conteúdo menos abstrato.", "Direito,Humanas"),
    ]
    db.session.add_all([Relato(curso=c, materia=m, semestre=s, estado=e, texto=t, areas=a, autor_id=estudante.id if estudante else None) for c, m, s, e, t, a in exemplos])
    db.session.commit()


def _garantir_areas():
    colunas = {coluna["name"] for coluna in inspect(db.engine).get_columns("relato")}
    if "areas" not in colunas:
        db.session.execute(text("ALTER TABLE relato ADD COLUMN areas VARCHAR(300) NOT NULL DEFAULT 'Geral'"))
        db.session.commit()
    colunas = {coluna["name"] for coluna in inspect(db.engine).get_columns("relato")}
    if "autor_id" not in colunas:
        db.session.execute(text("ALTER TABLE relato ADD COLUMN autor_id INTEGER REFERENCES usuario(id)"))
        db.session.commit()
    colunas = {coluna["name"] for coluna in inspect(db.engine).get_columns("relato")}
    if "pergunta" not in colunas:
        db.session.execute(text("ALTER TABLE relato ADD COLUMN pergunta BOOLEAN NOT NULL DEFAULT 0"))
        db.session.commit()
    if "imagem" not in colunas:
        db.session.execute(text("ALTER TABLE relato ADD COLUMN imagem VARCHAR(255)"))
        db.session.commit()
    colunas = {coluna["name"] for coluna in inspect(db.engine).get_columns("relato")}
    if "faculdade" not in colunas:
        db.session.execute(text("ALTER TABLE relato ADD COLUMN faculdade VARCHAR(140)"))
        db.session.commit()


def _garantir_cursos():
    colunas_usuario = {coluna["name"] for coluna in inspect(db.engine).get_columns("usuario")}
    if "curso_id" not in colunas_usuario:
        db.session.execute(text("ALTER TABLE usuario ADD COLUMN curso_id INTEGER REFERENCES curso(id)"))
        db.session.commit()
    nomes = [
        "Administração", "Análise e Desenvolvimento de Sistemas", "Arquitetura e Urbanismo",
        "Biomedicina", "Ciência da Computação", "Ciências Biológicas", "Ciências Contábeis",
        "Ciências Econômicas", "Cinema e Mídias Digitais", "Design de Interiores", "Design Gráfico",
        "Direito", "Educação Física", "Enfermagem", "Engenharia Ambiental e Sanitária",
        "Engenharia Civil", "Engenharia de Computação", "Engenharia de Produção",
        "Engenharia Elétrica", "Engenharia Mecânica", "Estética e Cosmética", "Farmácia",
        "Fisioterapia", "Gastronomia", "Geografia", "Gestão Comercial", "Gestão de Recursos Humanos",
        "Gestão Financeira", "História", "Jornalismo", "Letras - Inglês", "Letras - Português",
        "Marketing", "Matemática", "Medicina", "Medicina Veterinária", "Nutrição", "Odontologia",
        "Pedagogia", "Psicologia", "Publicidade e Propaganda", "Relações Internacionais",
        "Relações Públicas", "Secretariado Executivo", "Serviço Social", "Sistemas de Informação",
        "Teologia", "Turismo", "Outro"
    ]
    existentes = {curso.nome for curso in Curso.query.all()}
    db.session.add_all([Curso(nome=nome) for nome in nomes if nome not in existentes])
    db.session.commit()


app = create_app()

if __name__ == "__main__":
    app.run(debug=False)