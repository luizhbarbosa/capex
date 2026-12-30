from datetime import datetime, timezone
from decimal import Decimal

from fastapi.testclient import TestClient

from app.banco import get_conn
from app.main import app
from app.repositorios import consultas


def _cliente_com_conn_ficticia():
    def conn_ficticia():
        yield object()

    app.dependency_overrides[get_conn] = conn_ficticia
    return TestClient(app)


def _execucao_2025(_conn):
    return [
        {
            "id": 1,
            "inicio": datetime(2027, 1, 4, 2, 50, 0, tzinfo=timezone.utc),
            "fim": datetime(2027, 1, 4, 3, 0, 0, tzinfo=timezone.utc),
            "status": "sucesso",
            "ano_referencia": 2025,
            "empresas_ok": 2,
            "empresas_com_falha": 0,
            "mensagem": None,
        }
    ]


def test_ranking_ordenado(monkeypatch):
    monkeypatch.setattr(consultas, "ultima_execucao", _execucao_2025)
    monkeypatch.setattr(
        consultas,
        "listar_areas",
        lambda _conn: [{"id": 2, "nome": "Elétrica"}],
    )
    monkeypatch.setattr(
        consultas,
        "setores_da_area",
        lambda _conn, area_id: [
            {"id": 1, "nome": "Telecomunicações"},
            {"id": 3, "nome": "Energia Elétrica"},
        ],
    )
    monkeypatch.setattr(
        consultas,
        "ipca",
        lambda _conn: [
            {"ano": 2024, "variacao_percentual": Decimal("0")},
            {"ano": 2025, "variacao_percentual": Decimal("0")},
        ],
    )

    dados_por_setor = {
        1: [
            {
                "cnpj": "00.000.000/0001-01",
                "nome": "Telecom Exemplo",
                "uf_sede": "SP",
                "ano": 2025,
                "capex": Decimal("50000000.00"),
                "receita": Decimal("500000000.00"),
                "demonstracao": "DFC_MI",
                "versao": 1,
                "situacao": "ok",
                "fonte": "dfp_cia_aberta_2025.zip",
                "data_coleta": datetime(2027, 1, 4, 3, 0, 0, tzinfo=timezone.utc),
            }
        ],
        3: [
            {
                "cnpj": "00.000.000/0001-02",
                "nome": "Energia Exemplo",
                "uf_sede": "BA",
                "ano": 2025,
                "capex": Decimal("130000000.00"),
                "receita": Decimal("1000000000.00"),
                "demonstracao": "DFC_MI",
                "versao": 1,
                "situacao": "ok",
                "fonte": "dfp_cia_aberta_2025.zip",
                "data_coleta": datetime(2027, 1, 4, 3, 0, 0, tzinfo=timezone.utc),
            },
            {
                "cnpj": "00.000.000/0001-02",
                "nome": "Energia Exemplo",
                "uf_sede": "BA",
                "ano": 2023,
                "capex": Decimal("100000000.00"),
                "receita": Decimal("900000000.00"),
                "demonstracao": "DFC_MI",
                "versao": 1,
                "situacao": "ok",
                "fonte": "dfp_cia_aberta_2023.zip",
                "data_coleta": datetime(2027, 1, 4, 3, 0, 0, tzinfo=timezone.utc),
            },
        ],
    }
    monkeypatch.setattr(
        consultas,
        "dados_do_setor",
        lambda _conn, setor_id, _n: dados_por_setor.get(setor_id, []),
    )

    try:
        resposta = _cliente_com_conn_ficticia().get("/api/areas/2/ranking")
    finally:
        app.dependency_overrides.clear()

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["area"] == "Elétrica"
    assert [item["setor_id"] for item in corpo["setores"]] == [3, 1]
    assert corpo["setores"][0]["setor"] == "Energia Elétrica"
    assert corpo["setores"][0]["capex"] == "130000000.00"
    assert isinstance(corpo["setores"][0]["capex"], str)
    assert corpo["setores"][0]["tendencia"] == "crescendo"
    assert corpo["setores"][1]["capex"] == "50000000.00"


def test_area_404(monkeypatch):
    monkeypatch.setattr(consultas, "ultima_execucao", _execucao_2025)
    monkeypatch.setattr(
        consultas,
        "listar_areas",
        lambda _conn: [{"id": 1, "nome": "Computação"}],
    )

    try:
        resposta = _cliente_com_conn_ficticia().get("/api/areas/999/ranking")
    finally:
        app.dependency_overrides.clear()

    assert resposta.status_code == 404


def test_empresas(monkeypatch):
    monkeypatch.setattr(consultas, "ultima_execucao", _execucao_2025)
    monkeypatch.setattr(
        consultas,
        "dados_do_setor",
        lambda _conn, _setor_id, _n: [
            {
                "cnpj": "00.000.000/0001-00",
                "nome": "Empresa Exemplo",
                "uf_sede": "BA",
                "ano": 2025,
                "capex": Decimal("20000000.00"),
                "receita": Decimal("200000000.00"),
                "demonstracao": "DFC_MI",
                "versao": 1,
                "situacao": "ok",
                "fonte": "dfp_cia_aberta_2025.zip",
                "data_coleta": datetime(2027, 1, 4, 3, 0, 0, tzinfo=timezone.utc),
            }
        ],
    )
    monkeypatch.setattr(consultas, "locais", lambda _conn, _ano: [])

    try:
        resposta = _cliente_com_conn_ficticia().get("/api/setores/3/empresas")
    finally:
        app.dependency_overrides.clear()

    assert resposta.status_code == 200
    assert resposta.json() == [
        {
            "cnpj": "00.000.000/0001-00",
            "nome": "Empresa Exemplo",
            "capex": "20000000.00",
            "intensidade": 0.1,
            "uf": "BA",
            "origem_uf": "sede",
            "situacao": "ok",
            "fonte": "dfp_cia_aberta_2025.zip",
        }
    ]
