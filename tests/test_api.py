from models import Relato, db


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