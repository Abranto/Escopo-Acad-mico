"""Modelos de persistência do domínio de relatos acadêmicos."""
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
        self.password_hash = generate_password_hash(senha)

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
    criado_em = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc), index=True)
    autor_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=True, index=True)
    autor = db.relationship("User", backref="relatos")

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
            "createdAt": self.criado_em.isoformat() if self.criado_em else None,
            "author": self.autor.nome if self.autor else "Estudante",
        }