"""Modelos de persistência do domínio do Escopo do Campus."""
from datetime import datetime, timezone

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()


class User(db.Model, UserMixin):
    __tablename__ = "usuario"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    nome = db.Column(db.String(120), nullable=False, default="")
    perfil = db.Column(db.String(20), nullable=False, default="estudante")
    password_hash = db.Column(db.String(256), nullable=False, default="")

    def set_password(self, senha):
        self.password_hash = generate_password_hash(senha, method="scrypt")

    def check_password(self, senha):
        return bool(self.password_hash) and check_password_hash(self.password_hash, senha)


class Relato(db.Model):
    __tablename__ = "relato"

    id = db.Column(db.Integer, primary_key=True)
    curso = db.Column(db.String(120), nullable=False, index=True)
    materia = db.Column(db.String(120), nullable=False, index=True)
    semestre = db.Column(db.String(20), nullable=False, index=True)
    professor = db.Column(db.String(120), nullable=True)
    estado = db.Column(db.String(30), nullable=False, index=True)
    texto = db.Column(db.String(600), nullable=False)
    areas = db.Column(db.String(300), nullable=False, default="Geral")
    pergunta = db.Column(db.Boolean, nullable=False, default=False, index=True)
    imagem = db.Column(db.String(255), nullable=True)
    criado_em = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
    autor_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=True, index=True)
    autor = db.relationship("User", backref="relatos")

    comentarios = db.relationship("Comentario", backref="relato", cascade="all, delete-orphan", lazy="select")

    def to_dict(self):
        return {
            "id": self.id,
            "course": self.curso,
            "subject": self.materia,
            "semester": self.semestre,
            "professor": self.professor or "",
            "state": self.estado,
            "text": self.texto,
            "areas": [area for area in (self.areas or "Geral").split(",") if area],
            "isQuestion": bool(self.pergunta),
            "type": "pergunta" if self.pergunta else "relato",
            "imageUrl": f"/api/v1/uploads/{self.imagem}" if self.imagem else None,
            "createdAt": self.criado_em.isoformat() if self.criado_em else None,
            "author": self.autor.nome if self.autor else "Estudante",
            "comments": [comentario.to_dict() for comentario in self.comentarios],
        }


class Comentario(db.Model):
    __tablename__ = "comentario"

    id = db.Column(db.Integer, primary_key=True)
    texto = db.Column(db.String(500), nullable=False)
    criado_em = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
    relato_id = db.Column(db.Integer, db.ForeignKey("relato.id"), nullable=False, index=True)
    autor_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=True, index=True)
    autor = db.relationship("User", backref="comentarios")

    def to_dict(self):
        return {
            "id": self.id,
            "text": self.texto,
            "createdAt": self.criado_em.isoformat() if self.criado_em else None,
            "author": self.autor.nome if self.autor else "Visitante",
        }


class AuditLog(db.Model):
    __tablename__ = "audit_log"

    id = db.Column(db.Integer, primary_key=True)
    evento = db.Column(db.String(80), nullable=False, index=True)
    detalhe = db.Column(db.String(500), nullable=False, default="")
    ator = db.Column(db.String(120), nullable=False, default="anonimo")
    ip = db.Column(db.String(45), nullable=True)
    criado_em = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc), index=True)