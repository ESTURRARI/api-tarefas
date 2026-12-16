"""API de Tarefas — FastAPI + SQLAlchemy.

Documentação interativa: http://localhost:8000/docs
"""
from datetime import date

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models
from .database import Base, engine, get_db
from .schemas import Prioridade, Resumo, Status, TarefaAtualizar, TarefaCriar, TarefaSaida

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API de Tarefas",
    description="API REST para organizar tarefas por status, prioridade e prazo.",
    version="1.0.0",
)


def buscar_ou_404(db: Session, tarefa_id: int) -> models.Tarefa:
    tarefa = db.get(models.Tarefa, tarefa_id)
    if tarefa is None:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    return tarefa


@app.get("/", tags=["Geral"])
def raiz():
    return {"mensagem": "API de Tarefas no ar. Veja /docs"}


@app.post("/tarefas", response_model=TarefaSaida, status_code=status.HTTP_201_CREATED, tags=["Tarefas"])
def criar_tarefa(dados: TarefaCriar, db: Session = Depends(get_db)):
    tarefa = models.Tarefa(**dados.model_dump())
    db.add(tarefa)
    db.commit()
    db.refresh(tarefa)
    return tarefa


@app.get("/tarefas", response_model=list[TarefaSaida], tags=["Tarefas"])
def listar_tarefas(
    status_filtro: Status | None = Query(default=None, alias="status"),
    prioridade: Prioridade | None = None,
    busca: str | None = Query(default=None, description="Procura no título"),
    db: Session = Depends(get_db),
):
    consulta = select(models.Tarefa).order_by(models.Tarefa.id)
    if status_filtro:
        consulta = consulta.where(models.Tarefa.status == status_filtro.value)
    if prioridade:
        consulta = consulta.where(models.Tarefa.prioridade == prioridade.value)
    if busca:
        consulta = consulta.where(models.Tarefa.titulo.ilike(f"%{busca}%"))
    return db.scalars(consulta).all()


@app.get("/tarefas/resumo", response_model=Resumo, tags=["Tarefas"])
def resumo(db: Session = Depends(get_db)):
    tarefas = db.scalars(select(models.Tarefa)).all()
    por_status = {s.value: 0 for s in Status}
    for t in tarefas:
        por_status[t.status] += 1
    atrasadas = sum(1 for t in tarefas if t.prazo and t.prazo < date.today() and t.status != "feito")
    return Resumo(total=len(tarefas), por_status=por_status, atrasadas=atrasadas)


@app.get("/tarefas/{tarefa_id}", response_model=TarefaSaida, tags=["Tarefas"])
def obter_tarefa(tarefa_id: int, db: Session = Depends(get_db)):
    return buscar_ou_404(db, tarefa_id)


@app.patch("/tarefas/{tarefa_id}", response_model=TarefaSaida, tags=["Tarefas"])
def atualizar_tarefa(tarefa_id: int, dados: TarefaAtualizar, db: Session = Depends(get_db)):
    tarefa = buscar_ou_404(db, tarefa_id)
    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(tarefa, campo, valor.value if hasattr(valor, "value") else valor)
    db.commit()
    db.refresh(tarefa)
    return tarefa


@app.delete("/tarefas/{tarefa_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Tarefas"])
def excluir_tarefa(tarefa_id: int, db: Session = Depends(get_db)):
    tarefa = buscar_ou_404(db, tarefa_id)
    db.delete(tarefa)
    db.commit()
