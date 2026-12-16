# API de Tarefas

![Testes](https://github.com/ESTURRARI/api-tarefas/actions/workflows/testes.yml/badge.svg)

API REST para organizar tarefas por **status**, **prioridade** e **prazo**, feita com **FastAPI** e **PostgreSQL**.

## Tecnologias

| Camada | Tecnologia |
|---|---|
| API | Python, FastAPI, Uvicorn |
| Banco de dados | PostgreSQL (SQLite para rodar local e nos testes) |
| ORM e validação | SQLAlchemy 2, Pydantic |
| Testes | Pytest + TestClient, rodando no GitHub Actions |
| Ambiente | Docker e Docker Compose |

## Rotas

| Método | Rota | O que faz |
|---|---|---|
| `POST` | `/tarefas` | Cria uma tarefa |
| `GET` | `/tarefas` | Lista tarefas (filtros: `status`, `prioridade`, `busca`) |
| `GET` | `/tarefas/resumo` | Total por status e quantas estão atrasadas |
| `GET` | `/tarefas/{id}` | Mostra uma tarefa |
| `PATCH` | `/tarefas/{id}` | Atualiza só os campos enviados |
| `DELETE` | `/tarefas/{id}` | Exclui uma tarefa |

Exemplo de tarefa:

```json
{
  "titulo": "Estudar FastAPI",
  "descricao": "Ler a documentação oficial",
  "status": "a_fazer",
  "prioridade": "alta",
  "prazo": "2027-01-15"
}
```

## Como rodar

**Com Docker (API + PostgreSQL):**

```bash
docker compose up --build
```

**Sem Docker (usa SQLite):**

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Depois abra a documentação interativa em http://localhost:8000/docs

## Testes

```bash
pytest -v
```

Os testes cobrem criação, validação de campos, filtros, atualização parcial, exclusão, erro 404 e o cálculo de tarefas atrasadas.

## Estrutura

```
app/
  main.py       # rotas
  models.py     # tabela do banco
  schemas.py    # formatos de entrada e saída
  database.py   # conexão com o banco
tests/
  test_tarefas.py
```
