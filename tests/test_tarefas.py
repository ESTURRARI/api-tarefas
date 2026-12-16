"""Testes da API usando um banco SQLite em memória."""
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestSession = sessionmaker(bind=engine)


def get_db_teste():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = get_db_teste


@pytest.fixture(autouse=True)
def banco_limpo():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


client = TestClient(app)


def criar(**dados):
    return client.post("/tarefas", json={"titulo": "Tarefa", **dados})


def test_criar_tarefa():
    r = criar(titulo="Estudar FastAPI", prioridade="alta")
    assert r.status_code == 201
    corpo = r.json()
    assert corpo["titulo"] == "Estudar FastAPI"
    assert corpo["status"] == "a_fazer"
    assert corpo["prioridade"] == "alta"


def test_titulo_vazio_e_recusado():
    assert criar(titulo="").status_code == 422


def test_prioridade_invalida_e_recusada():
    assert criar(prioridade="urgentissima").status_code == 422


def test_listar_e_filtrar():
    criar(titulo="A", status="feito")
    criar(titulo="B", prioridade="alta")
    criar(titulo="Comprar café")
    assert len(client.get("/tarefas").json()) == 3
    assert [t["titulo"] for t in client.get("/tarefas?status=feito").json()] == ["A"]
    assert [t["titulo"] for t in client.get("/tarefas?prioridade=alta").json()] == ["B"]
    assert [t["titulo"] for t in client.get("/tarefas?busca=café").json()] == ["Comprar café"]


def test_atualizar_so_o_que_foi_enviado():
    id_ = criar(titulo="Original", prioridade="baixa").json()["id"]
    r = client.patch(f"/tarefas/{id_}", json={"status": "fazendo"})
    assert r.status_code == 200
    assert r.json()["status"] == "fazendo"
    assert r.json()["prioridade"] == "baixa"


def test_excluir():
    id_ = criar().json()["id"]
    assert client.delete(f"/tarefas/{id_}").status_code == 204
    assert client.get(f"/tarefas/{id_}").status_code == 404


def test_tarefa_inexistente():
    assert client.get("/tarefas/999").status_code == 404
    assert client.patch("/tarefas/999", json={"status": "feito"}).status_code == 404


def test_resumo_conta_atrasadas():
    ontem = (date.today() - timedelta(days=1)).isoformat()
    criar(prazo=ontem)
    criar(prazo=ontem, status="feito")
    criar(status="fazendo")
    r = client.get("/tarefas/resumo").json()
    assert r["total"] == 3
    assert r["por_status"] == {"a_fazer": 1, "fazendo": 1, "feito": 1}
    assert r["atrasadas"] == 1
