"""Regras de negócio puras para publicação de relatos."""

ESTADOS_AULA = ("Interessante", "Dia de avaliação", "Tediosa", "Normal", "Outro")
AREAS_INTERESSE = ("Tecnologia", "Saúde", "Humanas", "Gestão", "Direito", "Comunicação", "Engenharias", "Educação", "Geral", "Outro")


class RegraDeNegocioError(ValueError):
    """Erro de validação apresentado pela API ou pela interface."""


def validar_relato(dados):
    campos = {
        "course": (dados.get("course") or dados.get("curso") or "").strip(),
        "college": (dados.get("college") or dados.get("faculdade") or "").strip(),
        "subject": (dados.get("subject") or dados.get("materia") or "").strip(),
        "semester": (dados.get("semester") or dados.get("semestre") or "").strip(),
        "state": (dados.get("state") or dados.get("estado") or "").strip(),
        "text": (dados.get("text") or dados.get("texto") or "").strip(),
        "areas": dados.get("areas") or ["Geral"],
        "isQuestion": str(dados.get("isQuestion") or dados.get("pergunta") or "").lower() in ("true", "1", "on", "yes", "sim"),
    }
    nomes = {"course": "curso", "subject": "matéria", "semester": "semestre", "state": "estado", "text": "texto"}
    for campo in ("course", "subject", "semester", "state", "text"):
        if not campos[campo]:
            raise RegraDeNegocioError(f"O campo {nomes[campo]} é obrigatório.")
    if len(campos["college"]) > 140:
        raise RegraDeNegocioError("O nome da faculdade deve ter no máximo 140 caracteres.")
    if "<" in campos["college"] or ">" in campos["college"]:
        raise RegraDeNegocioError("HTML não é permitido no nome da faculdade.")
    if campos["state"] not in ESTADOS_AULA:
        raise RegraDeNegocioError("Estado da aula inválido.")
    if len(campos["text"]) < 1:
        raise RegraDeNegocioError("O relato deve ter pelo menos 1 caractere.")
    if len(campos["text"]) > 600:
        raise RegraDeNegocioError("O relato deve ter no máximo 600 caracteres.")
    if "<" in campos["text"] or ">" in campos["text"]:
        raise RegraDeNegocioError("HTML não é permitido no relato.")

    if campos["state"] == "Outro":
        custom = (dados.get("customState") or dados.get("estado_outro") or "").strip()
        if len(custom) < 3:
            raise RegraDeNegocioError("Informe o estado personalizado da aula.")
        campos["state"] = f"Outro: {custom[:60]}"

    if not isinstance(campos["areas"], list) or not 1 <= len(campos["areas"] ) <= 3:
        raise RegraDeNegocioError("Selecione de 1 a 3 áreas de interesse.")
    campos["areas"] = list(dict.fromkeys(str(area).strip() for area in campos["areas"] if str(area).strip()))
    if len(campos["areas"]) > 3:
        raise RegraDeNegocioError("Selecione de 1 a 3 áreas de interesse.")
    if any(area not in AREAS_INTERESSE for area in campos["areas"]):
        raise RegraDeNegocioError("Área de interesse inválida.")
    return campos


def validar_comentario(texto):
    texto = (texto or "").strip()
    if len(texto) < 2:
        raise RegraDeNegocioError("O comentário deve ter pelo menos 2 caracteres.")
    if len(texto) > 500:
        raise RegraDeNegocioError("O comentário deve ter no máximo 500 caracteres.")
    if "<" in texto or ">" in texto:
        raise RegraDeNegocioError("HTML não é permitido no comentário.")
    return texto