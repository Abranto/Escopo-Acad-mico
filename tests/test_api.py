from flask_login import login_user
from models import Relato, User, db


def payload():
    return {"course": "Administração", "subject": "Gestão de Projetos", "semester": "2026/2", "state": "Normal", "text": "A aula usa um projeto real para explicar planejamento e decisões da turma."}


def test_cria_e_lista_relato(client):
    resposta = client.post("/api/v1/relatos", json=payload())
    assert resposta.status_code == 201
    assert resposta.get_json()["subject"] == "Gestão de Projetos"
    lista = client.get("/api/v1/relatos")
    assert lista.status_code == 200
    assert len(lista.get_json()) == 1


def test_api_rejeita_relato_invalido(client):
    resposta = client.post("/api/v1/relatos", json={"course": ""})
    assert resposta.status_code == 400
    assert "erro" in resposta.get_json()


def test_api_rejeita_mais_de_tres_areas(client):
    dados = payload()
    dados["areas"] = ["Tecnologia", "Gestão", "Humanas", "Direito"]
    resposta = client.post("/api/v1/relatos", json=dados)
    assert resposta.status_code == 400
    assert "áreas" in resposta.get_json()["erro"]


def test_filtra_por_curso(client):
    client.post("/api/v1/relatos", json=payload())
    outro = payload()
    outro["course"] = "Direito"
    client.post("/api/v1/relatos", json=outro)
    resposta = client.get("/api/v1/relatos?curso=Direito")
    assert len(resposta.get_json()) == 1
    assert resposta.get_json()[0]["course"] == "Direito"


def test_login_e_sessao(client):
    with client.application.app_context():
        usuario = User(username="felipe", nome="Felipe", perfil="estudante")
        usuario.set_password("Senha@123")
        db.session.add(usuario)
        db.session.commit()

    resposta = client.post("/login", json={"username": "felipe", "password": "Senha@123"})
    assert resposta.status_code == 200
    sessao = client.get("/api/v1/sessao")
    assert sessao.status_code == 200
    assert sessao.get_json()["autenticado"] is True


def test_anonimo_nao_altera_relato(client):
    with client.application.app_context():
        usuario = User(username="autor", nome="Autor", perfil="estudante")
        usuario.set_password("Senha@123")
        db.session.add(usuario)
        db.session.flush()
        relato = Relato(curso="Direito", materia="Constitucional", semestre="2026/2", estado="Normal", texto="Um relato válido com conteúdo suficiente para edição.", autor_id=usuario.id)
        db.session.add(relato)
        db.session.commit()
        relato_id = relato.id

    resposta = client.put(f"/api/v1/relatos/{relato_id}", json={"text": "Outro texto válido com conteúdo suficiente para alteração."})
    assert resposta.status_code == 403


def test_autor_altera_relato(client):
    with client.application.app_context():
        usuario = User(username="autor2", nome="Autor 2", perfil="estudante")
        usuario.set_password("Senha@123")
        db.session.add(usuario)
        db.session.flush()
        relato = Relato(curso="Direito", materia="Constitucional", semestre="2026/2", estado="Normal", texto="Um relato válido com conteúdo suficiente para edição.", autor_id=usuario.id)
        db.session.add(relato)
        db.session.commit()
        relato_id = relato.id

    client.post("/login", json={"username": "autor2", "password": "Senha@123"})
    resposta = client.put(f"/api/v1/relatos/{relato_id}", json={"text": "Outro texto válido com conteúdo suficiente para alteração."})
    assert resposta.status_code == 200


def test_moderador_exclui_relato(client):
    with client.application.app_context():
        usuario = User(username="moderador", nome="Moderador", perfil="moderador")
        usuario.set_password("Senha@123")
        db.session.add(usuario)
        db.session.flush()
        relato = Relato(curso="Gestão", materia="Projetos", semestre="2026/2", estado="Normal", texto="Um relato válido com conteúdo suficiente para exclusão.", autor_id=None)
        db.session.add(relato)
        db.session.commit()
        relato_id = relato.id

    client.post("/login", json={"username": "moderador", "password": "Senha@123"})
    resposta = client.delete(f"/api/v1/relatos/{relato_id}")
    assert resposta.status_code == 200