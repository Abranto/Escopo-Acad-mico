"""Modelos de persistência do domínio de relatos acadêmicos."""
from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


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
        }