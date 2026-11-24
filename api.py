"""API REST versionada do Escopo do campus."""
import os
import secrets

from flask import Blueprint, current_app, jsonify, request, send_from_directory
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename

import servicos
from models import AuditLog, Comentario, Relato, db

api = Blueprint("api", __name__, url_prefix="/api/v1")

ALLOWED_IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
ALLOWED_IMAGE_MIME = {"image/jpeg", "image/png", "image/webp"}


def registrar_auditoria(evento, detalhe):
    db.session.add(AuditLog(
        evento=evento,
        detalhe=(detalhe or "")[:500],
        ator=current_user.nome if current_user.is_authenticated else "anonimo",
        ip=request.remote_addr,
    ))


def pode_modificar(relato):
    return current_user.is_authenticated and (
        current_user.perfil == "moderador" or relato.autor_id == current_user.id
    )


def dados_formulario():
    if request.is_json:
        dados = request.get_json(silent=True) or {}
    else:
        dados = request.form.to_dict(flat=True)
        dados["areas"] = request.form.getlist("areas")
    return dados


def salvar_imagem():
    arquivo = request.files.get("image")
    if arquivo is None or not arquivo.filename:
        return None
    filename = secure_filename(arquivo.filename)
    extensao = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if extensao not in ALLOWED_IMAGE_EXTENSIONS:
        raise servicos.RegraDeNegocioError("Envie apenas JPG, PNG ou WebP.")
    if arquivo.mimetype not in ALLOWED_IMAGE_MIME:
        raise servicos.RegraDeNegocioError("Tipo da imagem não é permitido.")

    arquivo.stream.seek(0)
    header = arquivo.stream.read(12)
    arquivo.stream.seek(0)
    assinatura_jpg = header.startswith(b"\xff\xd8\xff")
    assinatura_png = header.startswith(b"\x89PNG\r\n\x1a\n")
    assinatura_webp = header.startswith(b"RIFF") and header[8:12] == b"WEBP"
    if not (assinatura_jpg or assinatura_png or assinatura_webp):
        raise servicos.RegraDeNegocioError("Arquivo inválido ou corrompido.")

    nome = f"{secrets.token_hex(16)}.{extensao}"
    pasta = os.path.join(current_app.config["UPLOAD_FOLDER"])
    os.makedirs(pasta, exist_ok=True)
    arquivo.save(os.path.join(pasta, nome))
    return nome


@api.get("/relatos")
def listar_relatos():
    consulta = Relato.query
    curso = request.args.get("curso")
    semestre = request.args.get("semestre")
    estado = request.args.get("estado")
    tipo = request.args.get("tipo")
    busca = (request.args.get("busca") or "").strip()
    if curso:
        consulta = consulta.filter_by(curso=curso)
    if semestre:
        consulta = consulta.filter_by(semestre=semestre)
    if estado:
        consulta = consulta.filter_by(estado=estado)
    if tipo == "pergunta":
        consulta = consulta.filter(Relato.pergunta.isnot(None), Relato.pergunta != "")
    if busca:
        consulta = consulta.filter(db.or_(
            Relato.curso.ilike(f"%{busca}%"),
            Relato.materia.ilike(f"%{busca}%"),
            Relato.texto.ilike(f"%{busca}%"),
            Relato.pergunta.ilike(f"%{busca}%"),
        ))
    relatos = consulta.order_by(Relato.criado_em.desc()).all()
    return jsonify([relato.to_dict() for relato in relatos])


@api.get("/relatos/<int:relato_id>")
def detalhar_relato(relato_id):
    relato = db.session.get(Relato, relato_id)
    if relato is None:
        return jsonify({"erro": "Relato não encontrado."}), 404
    dados = relato.to_dict()
    dados["comments"] = [comentario.to_dict() for comentario in Comentario.query.filter_by(relato_id=relato.id).order_by(Comentario.criado_em.asc()).all()]
    return jsonify(dados)


@api.post("/relatos")
def criar_relato():
    dados = dados_formulario()
    try:
        relato = servicos.validar_relato(dados)
        nome_imagem = salvar_imagem()
    except servicos.RegraDeNegocioError as erro:
        return jsonify({"erro": str(erro)}), 400

    novo = Relato(
        curso=relato["course"], materia=relato["subject"], semestre=relato["semester"],
        professor=relato["professor"], estado=relato["state"], texto=relato["text"],
        areas=",".join(relato["areas"]), pergunta=relato["question"], imagem=nome_imagem,
        autor_id=current_user.id if current_user.is_authenticated else None,
    )
    db.session.add(novo)
    db.session.flush()
    registrar_auditoria("criar_relato", f"Relato {novo.id} criado")
    db.session.commit()
    return jsonify(novo.to_dict()), 201


@api.put("/relatos/<int:relato_id>")
def atualizar_relato(relato_id):
    relato = db.session.get(Relato, relato_id)
    if relato is None:
        return jsonify({"erro": "Relato não encontrado."}), 404
    if not pode_modificar(relato):
        return jsonify({"erro": "Você não pode alterar este relato."}), 403

    dados = dados_formulario()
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
    relato.pergunta = validado["question"]
    registrar_auditoria("atualizar_relato", f"Relato {relato.id} atualizado")
    db.session.commit()
    return jsonify(relato.to_dict())


@api.delete("/relatos/<int:relato_id>")
def excluir_relato(relato_id):
    relato = db.session.get(Relato, relato_id)
    if relato is None:
        return jsonify({"erro": "Relato não encontrado."}), 404
    if not pode_modificar(relato):
        return jsonify({"erro": "Você não pode excluir este relato."}), 403
    registrar_auditoria("excluir_relato", f"Relato {relato.id} excluído")
    db.session.delete(relato)
    db.session.commit()
    return jsonify({"ok": True})


@api.get("/relatos/<int:relato_id>/comentarios")
def listar_comentarios(relato_id):
    if db.session.get(Relato, relato_id) is None:
        return jsonify({"erro": "Relato não encontrado."}), 404
    comentarios = Comentario.query.filter_by(relato_id=relato_id).order_by(Comentario.criado_em.asc()).all()
    return jsonify([comentario.to_dict() for comentario in comentarios])


@api.post("/relatos/<int:relato_id>/comentarios")
def criar_comentario(relato_id):
    relato = db.session.get(Relato, relato_id)
    if relato is None:
        return jsonify({"erro": "Relato não encontrado."}), 404
    dados = request.get_json(silent=True) or {}
    texto = (dados.get("text") or "").strip()
    try:
        servicos.validar_comentario(texto)
    except servicos.RegraDeNegocioError as erro:
        return jsonify({"erro": str(erro)}), 400
    comentario = Comentario(
        texto=texto,
        relato_id=relato.id,
        autor_id=current_user.id if current_user.is_authenticated else None,
    )
    db.session.add(comentario)
    db.session.flush()
    registrar_auditoria("criar_comentario", f"Comentário {comentario.id} no relato {relato.id}")
    db.session.commit()
    return jsonify(comentario.to_dict()), 201


@api.get("/uploads/<path:nome>")
def obter_upload(nome):
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], nome)