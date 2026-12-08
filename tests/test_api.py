from flask_login import login_user
from models import Relato, User, db
from io import BytesIO


def payload():
    return {"course": "Administração", "subject": "Gestão de Projetos", "semester": "2026/2", "state": "Normal", "text": "A aula usa um projeto real para explicar planejamento e decisões da turma."}


def test_cria_e_lista_relato(client):
    cliente = criar_conta_e_entrar(client)
    dados = payload()
    dados["college"] = "Universidade de Teste"
    resposta = cliente.post("/api/v1/relatos", json=dados)
    assert resposta.status_code == 201
    assert resposta.get_json()["subject"] == "Gestão de Projetos"
    assert resposta.get_json()["college"] == "Universidade de Teste"
    lista = cliente.get("/api/v1/relatos")
    assert lista.status_code == 200
    assert len(lista.get_json()) == 1


def criar_conta_e_entrar(client):
    cursos = client.get("/api/v1/cursos").get_json()
    curso_id = next(curso["id"] for curso in cursos if curso["nome"] == "Direito")
    resposta = client.post("/cadastro", json={
        "nome": "Pessoa Teste",
        "username": "pessoa_teste",
        "password": "Senha-forte-123",
        "curso_id": curso_id,
    })
    assert resposta.status_code == 201
    return client


def test_anonimo_nao_pode_publicar_relato(client):
    resposta = client.post("/api/v1/relatos", json=payload())
    assert resposta.status_code == 401
    assert "Entre na sua conta" in resposta.get_json()["erro"]
    assert client.get("/api/v1/relatos").get_json() == []


def test_api_rejeita_relato_invalido(client):
    cliente = criar_conta_e_entrar(client)
    resposta = cliente.post("/api/v1/relatos", json={"course": ""})
    assert resposta.status_code == 400
    assert "erro" in resposta.get_json()


def test_api_rejeita_mais_de_tres_areas(client):
    cliente = criar_conta_e_entrar(client)
    dados = payload()
    dados["areas"] = ["Tecnologia", "Gestão", "Humanas", "Direito"]
    resposta = cliente.post("/api/v1/relatos", json=dados)
    assert resposta.status_code == 400
    assert "áreas" in resposta.get_json()["erro"]


def test_filtra_por_curso(client):
    cliente = criar_conta_e_entrar(client)
    cliente.post("/api/v1/relatos", json=payload())
    outro = payload()
    outro["course"] = "Direito"
    cliente.post("/api/v1/relatos", json=outro)
    resposta = cliente.get("/api/v1/relatos?curso=Direito")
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


def test_cadastro_persiste_conta_e_senha_errada_nao_autentica(client):
    cursos = client.get("/api/v1/cursos").get_json()
    curso_id = next(curso["id"] for curso in cursos if curso["nome"] == "Direito")
    resposta = client.post("/cadastro", json={
        "nome": "Pessoa Teste",
        "username": "pessoa_teste",
        "password": "Senha!forte123",
        "curso_id": curso_id,
    })
    assert resposta.status_code == 201
    assert resposta.get_json()["nome"] == "Pessoa Teste"
    assert resposta.get_json()["curso"] == "Direito"
    assert client.get("/api/v1/sessao").get_json()["autenticado"] is True

    with client.application.app_context():
        usuario = User.query.filter_by(username="pessoa_teste").first()
        assert usuario is not None
        assert usuario.password_hash != "Senha!forte123"
        assert usuario.check_password("Senha!forte123")

    client.post("/logout")
    resposta = client.post("/login", json={
        "username": "pessoa_teste",
        "password": "senha-incorreta",
    })
    assert resposta.status_code == 401
    assert client.get("/api/v1/sessao").get_json()["autenticado"] is False


def test_scrypt_usa_salt_diferente_para_cada_hash():
    primeiro = User(username="primeiro", nome="Primeiro", perfil="estudante")
    segundo = User(username="segundo", nome="Segundo", perfil="estudante")
    primeiro.set_password("Senha!forte123")
    segundo.set_password("Senha!forte123")

    assert primeiro.password_hash != segundo.password_hash
    assert primeiro.check_password("Senha!forte123")
    assert segundo.check_password("Senha!forte123")


def test_cadastro_rejeita_usuario_duplicado(client):
    curso_id = client.get("/api/v1/cursos").get_json()[0]["id"]
    dados = {"nome": "Pessoa Teste", "username": "pessoa_teste", "password": "Senha-forte-123", "curso_id": curso_id}
    assert client.post("/cadastro", json=dados).status_code == 201
    resposta = client.post("/cadastro", json=dados)
    assert resposta.status_code == 409


def test_catalogo_cursos_pesquisa_e_mudanca_persistente(client):
    catalogo = client.get("/api/v1/cursos").get_json()
    assert any(curso["nome"] == "Outro" for curso in catalogo)
    cursos = client.get("/api/v1/cursos?busca=engenharia").get_json()
    assert len(cursos) > 1
    assert all("engenharia" in curso["nome"].lower() for curso in cursos)

    cliente = criar_conta_e_entrar(client)
    curso_psicologia = next(curso for curso in client.get("/api/v1/cursos?busca=psicologia").get_json())
    resposta = cliente.post("/api/v1/conta/curso", json={"curso_id": curso_psicologia["id"]})
    assert resposta.status_code == 200
    assert resposta.get_json()["curso"] == "Psicologia"
    assert client.get("/api/v1/sessao").get_json()["curso"] == "Psicologia"


def test_cadastro_exige_curso_do_catalogo(client):
    resposta = client.post("/cadastro", json={
        "nome": "Pessoa Teste",
        "username": "sem_curso",
        "password": "Senha-forte-123",
        "curso_id": 999999,
    })
    assert resposta.status_code == 400
    assert "curso" in resposta.get_json()["erro"].lower()


def test_faculdade_opcional_e_validada(client):
    cliente = criar_conta_e_entrar(client)
    dados = payload()
    criada = cliente.post("/api/v1/relatos", json=dados)
    assert criada.status_code == 201
    assert criada.get_json()["college"] is None

    dados["college"] = "U" * 141
    invalida = cliente.post("/api/v1/relatos", json=dados)
    assert invalida.status_code == 400
    assert "faculdade" in invalida.get_json()["erro"].lower()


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
    cliente = criar_conta_e_entrar(client)
    dados = payload()
    dados.update({"areas": ["Outro"], "customAreas": "Sociologia,Política", "isQuestion": True})
    resposta = cliente.post("/api/v1/relatos", json=dados)
    assert resposta.status_code == 201
    resultado = resposta.get_json()
    assert resultado["type"] == "pergunta"
    assert resultado["isQuestion"] is True


def test_filtra_apenas_perguntas(client):
    cliente = criar_conta_e_entrar(client)
    com_pergunta = payload()
    com_pergunta["isQuestion"] = True
    cliente.post("/api/v1/relatos", json=com_pergunta)
    sem_pergunta = payload()
    sem_pergunta["course"] = "Direito"
    cliente.post("/api/v1/relatos", json=sem_pergunta)

    resposta = cliente.get("/api/v1/relatos?tipo=pergunta")
    assert resposta.status_code == 200
    assert len(resposta.get_json()) == 1


def test_comenta_em_relato(client):
    cliente = criar_conta_e_entrar(client)
    criado = cliente.post("/api/v1/relatos", json=payload())
    relato_id = criado.get_json()["id"]

    resposta = cliente.post(f"/api/v1/relatos/{relato_id}/comentarios", json={"text": "Minha turma recomenda revisar os casos práticos antes da aula."})
    assert resposta.status_code == 201

    detalhes = cliente.get(f"/api/v1/relatos/{relato_id}")
    assert len(detalhes.get_json()["comments"]) == 1


def test_rejeita_comentario_curto(client):
    cliente = criar_conta_e_entrar(client)
    criado = cliente.post("/api/v1/relatos", json=payload())
    resposta = cliente.post(f"/api/v1/relatos/{criado.get_json()['id']}/comentarios", json={"text": "x"})
    assert resposta.status_code == 400


def test_rejeita_imagem_com_extensao_invalida(client):
    cliente = criar_conta_e_entrar(client)
    dados = payload()
    resposta = cliente.post("/api/v1/relatos", data={
        **dados,
        "areas": ["Tecnologia"],
        "image": (BytesIO(b"conteudo-malicioso"), "arquivo.exe")
    })
    assert resposta.status_code == 400


def test_relato_com_um_caractere_e_valido(client):
    cliente = criar_conta_e_entrar(client)
    dados = payload()
    dados["text"] = "A"
    resposta = cliente.post("/api/v1/relatos", json=dados)
    assert resposta.status_code == 201