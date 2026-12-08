def test_home_entrega_interface(client):
    resposta = client.get("/")
    assert resposta.status_code == 200
    assert b"Escopo do campus" in resposta.data
    assert b"report-form" not in resposta.data
    assert b"data-lang" not in resposta.data


def test_pagina_publicar_entrega_formulario(client):
    resposta = client.get("/publicar")
    assert resposta.status_code == 302
    assert "/login?next=%2Fpublicar" in resposta.headers["Location"]

    cursos = client.get("/api/v1/cursos").get_json()
    curso_id = next(curso["id"] for curso in cursos if curso["nome"] == "Direito")
    client.post("/cadastro", json={"nome": "Pessoa Teste", "username": "pessoa_teste", "password": "Senha-forte-123", "curso_id": curso_id})
    resposta = client.get("/publicar")
    assert resposta.status_code == 200
    assert b'id="report-form"' in resposta.data
    assert b'name="college"' in resposta.data
    assert b"Marcar esta publica" in resposta.data


def test_interface_principal_e_generica(client):
    resposta = client.get("/")
    assert b"CEUB" not in resposta.data


def test_pagina_login_entrega_formulario(client):
    resposta = client.get("/login")
    assert resposta.status_code == 200
    assert b'id="login-form"' in resposta.data
    assert resposta.headers["X-Frame-Options"] == "DENY"


def test_health(client):
    resposta = client.get("/health")
    assert resposta.status_code == 200
    assert resposta.get_json()["status"] == "ok"