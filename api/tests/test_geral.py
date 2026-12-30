from datetime import datetime, timezone

from fastapi.testclient import TestClient

from app.banco import get_conn
from app.main import app
from app.repositorios import consultas


def _cliente_com_conn_ficticia():
    def conn_ficticia():
        yield object()

    app.dependency_overrides[get_conn] = conn_ficticia
    return TestClient(app)


def test_status_ok(monkeypatch):
    def ultima_execucao_simulada(_conn):
        return [
            {
                "id": 1,
                "inicio": datetime(2027, 1, 4, 2, 50, 0, tzinfo=timezone.utc),
                "fim": datetime(2027, 1, 4, 3, 0, 0, tzinfo=timezone.utc),
                "status": "sucesso",
                "ano_referencia": 2025,
                "empresas_ok": 12,
                "empresas_com_falha": 0,
                "mensagem": None,
            }
        ]

    monkeypatch.setattr(consultas, "ultima_execucao", ultima_execucao_simulada)

    try:
        resposta = _cliente_com_conn_ficticia().get("/api/status")
    finally:
        app.dependency_overrides.clear()

    assert resposta.status_code == 200
    assert resposta.json() == {
        "ano_referencia": 2025,
        "ano_base": 2023,
        "atualizado_em": "2027-01-04T03:00:00Z",
        "fonte": "CVM - DFP",
    }


def test_status_sem_dados(monkeypatch):
    monkeypatch.setattr(consultas, "ultima_execucao", lambda _conn: [])

    try:
        resposta = _cliente_com_conn_ficticia().get("/api/status")
    finally:
        app.dependency_overrides.clear()

    assert resposta.status_code == 503
    assert resposta.json() == {"detail": "Sem dados carregados"}


def test_areas(monkeypatch):
    monkeypatch.setattr(
        consultas,
        "listar_areas",
        lambda _conn: [
            {"id": 1, "nome": "Computação"},
            {"id": 2, "nome": "Elétrica"},
        ],
    )

    try:
        resposta = _cliente_com_conn_ficticia().get("/api/areas")
    finally:
        app.dependency_overrides.clear()

    assert resposta.status_code == 200
    assert resposta.json() == [
        {"id": 1, "nome": "Computação"},
        {"id": 2, "nome": "Elétrica"},
    ]
