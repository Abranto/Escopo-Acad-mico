from flask_login import login_user
from models import Relato, User, db
from io import BytesIO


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


def test_cria_relato_com_pergunta_e_area_personalizada(client):
    dados = payload()
    dados.update({"areas": ["Outro"], "customAreas": "Sociologia,Política", "isQuestion": True})
    resposta = client.post("/api/v1/relatos", json=dados)
    assert resposta.status_code == 201
    resultado = resposta.get_json()
    assert resultado["type"] == "pergunta"
    assert resultado["isQuestion"] is True


def test_filtra_apenas_perguntas(client):
    com_pergunta = payload()
    com_pergunta["isQuestion"] = True
    client.post("/api/v1/relatos", json=com_pergunta)
    sem_pergunta = payload()
    sem_pergunta["course"] = "Direito"
    client.post("/api/v1/relatos", json=sem_pergunta)

    resposta = client.get("/api/v1/relatos?tipo=pergunta")
    assert resposta.status_code == 200
    assert len(resposta.get_json()) == 1


def test_comenta_em_relato(client):
    criado = client.post("/api/v1/relatos", json=payload())
    relato_id = criado.get_json()["id"]

    resposta = client.post(f"/api/v1/relatos/{relato_id}/comentarios", json={"text": "Minha turma recomenda revisar os casos práticos antes da aula."})
    assert resposta.status_code == 201

    detalhes = client.get(f"/api/v1/relatos/{relato_id}")
    assert len(detalhes.get_json()["comments"]) == 1


def test_rejeita_comentario_curto(client):
    criado = client.post("/api/v1/relatos", json=payload())
    resposta = client.post(f"/api/v1/relatos/{criado.get_json()['id']}/comentarios", json={"text": "x"})
    assert resposta.status_code == 400


def test_rejeita_imagem_com_extensao_invalida(client):
    dados = payload()
    resposta = client.post("/api/v1/relatos", data={
        **dados,
        "areas": ["Tecnologia"],
        "image": (BytesIO(b"conteudo-malicioso"), "arquivo.exe")
    })
    assert resposta.status_code == 400


def test_relato_com_um_caractere_e_valido(client):
    dados = payload()
    dados["text"] = "A"
    resposta = client.post("/api/v1/relatos", json=dados)
    assert resposta.status_code == 201