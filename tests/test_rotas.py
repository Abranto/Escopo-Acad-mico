def test_home_entrega_interface(client):
    resposta = client.get("/")
    assert resposta.status_code == 200
    assert b"Escopo do campus" in resposta.data
    assert b"report-form" not in resposta.data
    assert b"data-lang" not in resposta.data


def test_pagina_publicar_entrega_formulario(client):
    resposta = client.get("/publicar")
    assert resposta.status_code == 200
    assert b'id="report-form"' in resposta.data
    assert b"Marcar esta publica" in resposta.data


def test_health(client):
    resposta = client.get("/health")
    assert resposta.status_code == 200
    assert resposta.get_json()["status"] == "ok"