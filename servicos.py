"""Regras de negócio puras para publicação de relatos."""

ESTADOS_AULA = ("Interessante", "Dia de avaliação", "Tediosa", "Normal", "Outro")
AREAS_INTERESSE = ("Tecnologia", "Saúde", "Humanas", "Gestão", "Direito", "Comunicação", "Engenharias", "Educação", "Geral", "Outro")


class RegraDeNegocioError(ValueError):
    """Erro de validação apresentado pela API ou pela interface."""


def validar_relato(dados):
    campos = {
        "course": (dados.get("customCourse") or dados.get("course") or dados.get("curso") or "").strip(),
        "subject": (dados.get("customSubject") or dados.get("subject") or dados.get("materia") or "").strip(),
        "semester": (dados.get("customSemester") or dados.get("semester") or dados.get("semestre") or "").strip(),
        "professor": (dados.get("customProfessor") or dados.get("professor") or "").strip(),
        "state": (dados.get("state") or dados.get("estado") or "").strip(),
        "text": (dados.get("text") or dados.get("texto") or "").strip(),
        "areas": dados.get("areas") or ["Geral"],
        "question": (dados.get("question") or dados.get("pergunta") or "").strip(),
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
    if len(campos["question"]) > 300:
        raise RegraDeNegocioError("A pergunta deve ter no máximo 300 caracteres.")

    if campos["state"] == "Outro":
        custom = (dados.get("customState") or dados.get("estado_outro") or "").strip()
        if len(custom) < 3:
            raise RegraDeNegocioError("Informe o estado personalizado da aula.")
        campos["state"] = f"Outro: {custom[:60]}"

    if not isinstance(campos["areas"], list) or not 1 <= len(campos["areas"] ) <= 3:
        raise RegraDeNegocioError("Selecione de 1 a 3 áreas de interesse.")
    campos["areas"] = list(dict.fromkeys(str(area).strip() for area in campos["areas"] if str(area).strip()))
    if "Outro" in campos["areas"]:
        custom_areas = dados.get("customAreas") or dados.get("areas_outros") or ""
        if isinstance(custom_areas, list):
            custom_areas = ",".join(custom_areas)
        for area in [item.strip() for item in str(custom_areas).split(",") if item.strip()]:
            campos["areas"].append(area[:40])
        campos["areas"] = list(dict.fromkeys(campos["areas"]))
    if len(campos["areas"]) > 3:
        raise RegraDeNegocioError("Selecione de 1 a 3 áreas de interesse.")
    if any(area not in AREAS_INTERESSE and len(area) > 40 for area in campos["areas"]):
        raise RegraDeNegocioError("Área de interesse inválida.")
    for area in campos["areas"]:
        if area not in AREAS_INTERESSE:
            if dados.get("customAreas") is None and dados.get("areas_outros") is None:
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