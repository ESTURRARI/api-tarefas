"""Formatos de entrada e saída da API (Pydantic)."""
from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class Status(str, Enum):
    a_fazer = "a_fazer"
    fazendo = "fazendo"
    feito = "feito"


class Prioridade(str, Enum):
    baixa = "baixa"
    media = "media"
    alta = "alta"


class TarefaCriar(BaseModel):
    titulo: str = Field(min_length=1, max_length=120, examples=["Estudar FastAPI"])
    descricao: str | None = None
    status: Status = Status.a_fazer
    prioridade: Prioridade = Prioridade.media
    prazo: date | None = None


class TarefaAtualizar(BaseModel):
    """Todos os campos são opcionais: só muda o que for enviado."""
    titulo: str | None = Field(default=None, min_length=1, max_length=120)
    descricao: str | None = None
    status: Status | None = None
    prioridade: Prioridade | None = None
    prazo: date | None = None


class TarefaSaida(TarefaCriar):
    model_config = ConfigDict(from_attributes=True)

    id: int
    criada_em: datetime


class Resumo(BaseModel):
    total: int
    por_status: dict[str, int]
    atrasadas: int
