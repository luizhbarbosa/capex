from fastapi.testclient import TestClient

from app.main import app


def test_saude():
    resposta = TestClient(app).get("/saude")

    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ok"}


def test_cors():
    resposta = TestClient(app).get(
        "/saude",
        headers={"Origin": "https://origem-nao-listada.example"},
    )

    assert resposta.status_code == 200
    assert "access-control-allow-origin" not in resposta.headers
