def test_home_entrega_interface(client):
    resposta = client.get("/")
    assert resposta.status_code == 200
    assert b"Escopo do campus" in resposta.data


def test_health(client):
    resposta = client.get("/health")
    assert resposta.status_code == 200
    assert resposta.get_json()["status"] == "ok"