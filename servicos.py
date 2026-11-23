"""Regras de negócio puras para publicação de relatos."""

ESTADOS_AULA = ("Interessante", "Dia de avaliação", "Tediosa", "Normal")
AREAS_INTERESSE = ("Tecnologia", "Saúde", "Humanas", "Gestão", "Direito", "Comunicação", "Engenharias", "Educação", "Geral")


class RegraDeNegocioError(ValueError):
    """Erro de validação que pode ser apresentado pela API ou pela interface."""


def validar_relato(dados):
    """Normaliza e valida a entrada antes de qualquer escrita no banco."""
    campos = {
        "course": (dados.get("course") or "").strip(),
        "subject": (dados.get("subject") or "").strip(),
        "semester": (dados.get("semester") or "").strip(),
        "professor": (dados.get("professor") or "").strip(),
        "state": (dados.get("state") or "").strip(),
        "text": (dados.get("text") or "").strip(),
        "areas": dados.get("areas") or ["Geral"],
    }
    nomes = {"course": "curso", "subject": "matéria", "semester": "semestre", "state": "estado", "text": "texto"}
    for campo in ("course", "subject", "semester", "state", "text"):
        if not campos[campo]:
            raise RegraDeNegocioError(f"O campo {nomes[campo]} é obrigatório.")
    if campos["state"] not in ESTADOS_AULA:
        raise RegraDeNegocioError("Estado da aula inválido.")
    if len(campos["text"]) < 30:
        raise RegraDeNegocioError("O relato deve ter pelo menos 30 caracteres.")
    if len(campos["text"]) > 600:
        raise RegraDeNegocioError("O relato deve ter no máximo 600 caracteres.")
    if "<" in campos["text"] or ">" in campos["text"]:
        raise RegraDeNegocioError("HTML não é permitido no relato.")
    if not isinstance(campos["areas"], list) or not 1 <= len(campos["areas"]) <= 3:
        raise RegraDeNegocioError("Selecione de 1 a 3 áreas de interesse.")
    campos["areas"] = list(dict.fromkeys(str(area).strip() for area in campos["areas"] if str(area).strip()))
    if not 1 <= len(campos["areas"]) <= 3 or any(area not in AREAS_INTERESSE for area in campos["areas"]):
        raise RegraDeNegocioError("Área de interesse inválida.")
    return campos