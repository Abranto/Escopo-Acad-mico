"""API REST versionada do Escopo do campus."""
from flask import Blueprint, jsonify, request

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
    novo = Relato(curso=relato["course"], materia=relato["subject"], semestre=relato["semester"], professor=relato["professor"], estado=relato["state"], texto=relato["text"], areas=",".join(relato["areas"]))
    db.session.add(novo)
    db.session.commit()
    return jsonify(novo.to_dict()), 201