import pytest

import servicos


def dados_validos():
    return {"course": "Engenharia", "subject": "Banco de Dados", "semester": "2026/2", "state": "Interessante", "text": "A aula teve exemplos práticos e ajudou a entender como o conteúdo aparece no projeto."}


def test_validar_relato_normaliza_campos():
    dados = dados_validos()
    dados["course"] = " Engenharia "
    assert servicos.validar_relato(dados)["course"] == "Engenharia"


@pytest.mark.parametrize("campo", ["course", "subject", "semester", "state", "text"])
def test_rejeita_campo_obrigatorio(campo):
    dados = dados_validos()
    dados[campo] = ""
    with pytest.raises(servicos.RegraDeNegocioError):
        servicos.validar_relato(dados)


def test_rejeita_estado_invalido():
    dados = dados_validos()
    dados["state"] = "Excelente"
    with pytest.raises(servicos.RegraDeNegocioError):
        servicos.validar_relato(dados)


def test_rejeita_html():
    dados = dados_validos()
    dados["text"] = "Aula com <script>alert(1)</script> e conteúdo suficiente para o teste."
    with pytest.raises(servicos.RegraDeNegocioError):
        servicos.validar_relato(dados)