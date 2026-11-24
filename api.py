"""API REST versionada do Escopo do campus."""
from flask import Blueprint, jsonify, request
from flask_login import current_user, login_required

import servicos
from models import Relato, db

api = Blueprint("api", __name__, url_prefix="/api/v1")


@api.get("/relatos")
def listar_relatos():
    consulta = Relato.query
    curso = request.args.get("curso")
    semestre = request.args.get("semestre")
    estado = request.args.get("estado")
    busca = (request.args.get("busca") or "").strip()
    if curso:
        consulta = consulta.filter_by(curso=curso)
    if semestre:
        consulta = consulta.filter_by(semestre=semestre)
    if estado:
        consulta = consulta.filter_by(estado=estado)
    if busca:
        consulta = consulta.filter(
            db.or_(Relato.curso.ilike(f"%{busca}%"), Relato.materia.ilike(f"%{busca}%"), Relato.texto.ilike(f"%{busca}%"))
        )
    relatos = consulta.order_by(Relato.criado_em.desc()).all()
    return jsonify([relato.to_dict() for relato in relatos])


@api.get("/relatos/<int:relato_id>")
def detalhar_relato(relato_id):
    relato = db.session.get(Relato, relato_id)
    if relato is None:
        return jsonify({"erro": "Relato não encontrado."}), 404
    return jsonify(relato.to_dict())


@api.post("/relatos")
def criar_relato():
    dados = request.get_json(silent=True) or {}
    try:
        relato = servicos.validar_relato(dados)
    except servicos.RegraDeNegocioError as erro:
        return jsonify({"erro": str(erro)}), 400
    novo = Relato(curso=relato["course"], materia=relato["subject"], semestre=relato["semester"], professor=relato["professor"], estado=relato["state"], texto=relato["text"], areas=",".join(relato["areas"]), autor_id=current_user.id if current_user.is_authenticated else None)
    db.session.add(novo)
    db.session.commit()
    return jsonify(novo.to_dict()), 201


def pode_modificar(relato):
    return current_user.is_authenticated and (
        current_user.perfil == "moderador" or relato.autor_id == current_user.id
    )


@api.put("/relatos/<int:relato_id>")
def atualizar_relato(relato_id):
    relato = db.session.get(Relato, relato_id)
    if relato is None:
        return jsonify({"erro": "Relato não encontrado."}), 404
    if not pode_modificar(relato):
        return jsonify({"erro": "Você não pode alterar este relato."}), 403

    dados = request.get_json(silent=True) or {}
    dados_completos = {**relato.to_dict(), **dados}
    dados_completos["areas"] = dados.get("areas") or dados_completos.get("areas")
    try:
        validado = servicos.validar_relato(dados_completos)
    except servicos.RegraDeNegocioError as erro:
        return jsonify({"erro": str(erro)}), 400

    relato.curso = validado["course"]
    relato.materia = validado["subject"]
    relato.semestre = validado["semester"]
    relato.professor = validado["professor"]
    relato.estado = validado["state"]
    relato.texto = validado["text"]
    relato.areas = ",".join(validado["areas"])
    db.session.commit()
    return jsonify(relato.to_dict())


@api.delete("/relatos/<int:relato_id>")
def excluir_relato(relato_id):
    relato = db.session.get(Relato, relato_id)
    if relato is None:
        return jsonify({"erro": "Relato não encontrado."}), 404
    if not pode_modificar(relato):
        return jsonify({"erro": "Você não pode excluir este relato."}), 403
    db.session.delete(relato)
    db.session.commit()
    return jsonify({"ok": True})