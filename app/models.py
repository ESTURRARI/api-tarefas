"""Tabelas do banco (SQLAlchemy)."""
from datetime import date, datetime

from sqlalchemy import Date, DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Tarefa(Base):
    __tablename__ = "tarefas"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(120))
    descricao: Mapped[str | None] = mapped_column(Text, default=None)
    status: Mapped[str] = mapped_column(String(20), default="a_fazer")
    prioridade: Mapped[str] = mapped_column(String(10), default="media")
    prazo: Mapped[date | None] = mapped_column(Date, default=None)
    criada_em: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
