from decimal import Decimal

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from capex.carga.gravar import gravar


def _registro(cnpj, nome, setor, capex, versao=2):
    return {
        "cnpj": cnpj,
        "ano": 2025,
        "nome": nome,
        "uf_sede": "BA",
        "setor": setor,
        "capex": Decimal(str(capex)),
        "receita": Decimal("2500000.00"),
        "situacao": "ok",
        "fonte": "fonte fictícia de teste",
        "versao": versao,
        "demonstracao": "consolidada",
    }


def _dois_registros():
    return [
        _registro("00.000.000/0001-11", "Empresa Teste Um", "Energia Elétrica", "1000"),
        _registro(
            "00.000.000/0001-12",
            "Empresa Teste Dois",
            "Telecomunicações",
            "2000",
        ),
    ]


def _contagem(conn, tabela, cnpjs):
    return conn.execute(
        text(f"SELECT COUNT(*) FROM {tabela} WHERE cnpj IN (:primeiro, :segundo)"),
        {"primeiro": cnpjs[0], "segundo": cnpjs[1]},
    ).scalar_one()


def test_grava(conn):
    registros = _dois_registros()
    cnpjs = [registro["cnpj"] for registro in registros]

    assert gravar(conn, registros) == 2
    assert _contagem(conn, "empresa", cnpjs) == 2
    assert _contagem(conn, "dado_anual", cnpjs) == 2


def test_idempotente(conn):
    registros = _dois_registros()
    cnpjs = [registro["cnpj"] for registro in registros]
    gravar(conn, registros)
    gravar(conn, registros)

    assert _contagem(conn, "empresa", cnpjs) == 2
    assert _contagem(conn, "dado_anual", cnpjs) == 2


def test_atualiza_versao_maior(conn):
    registro = _registro(
        "00.000.000/0001-13", "Empresa Atualizada", "Energia Elétrica", "1000", 2
    )
    gravar(conn, [registro])
    registro_atualizado = {**registro, "capex": Decimal("3500.00"), "versao": 3}

    gravar(conn, [registro_atualizado])

    salvo = conn.execute(
        text("SELECT capex, versao FROM dado_anual WHERE cnpj = :cnpj AND ano = :ano"),
        {"cnpj": registro["cnpj"], "ano": 2025},
    ).one()
    assert salvo.capex == Decimal("3500.00")
    assert salvo.versao == 3


def test_versao_antiga_nao_sobrescreve(conn):
    registro = _registro(
        "00.000.000/0001-14", "Empresa Versão", "Energia Elétrica", "3500", 3
    )
    gravar(conn, [registro])
    antigo = {**registro, "capex": Decimal("900.00"), "versao": 1}

    gravar(conn, [antigo])

    salvo = conn.execute(
        text("SELECT capex, versao FROM dado_anual WHERE cnpj = :cnpj AND ano = :ano"),
        {"cnpj": registro["cnpj"], "ano": 2025},
    ).one()
    assert salvo.capex == Decimal("3500.00")
    assert salvo.versao == 3


def test_erro_desfaz_registros_do_savepoint(conn):
    registros = [
        _registro("00.000.000/0001-15", "Empresa Válida", "Energia Elétrica", "1000"),
        _registro("00.000.000/0001-16", "Empresa Inválida", "Energia Elétrica", "2000"),
    ]
    registros[1]["setor_id"] = 999999
    cnpjs = [registro["cnpj"] for registro in registros]

    with pytest.raises(IntegrityError):
        with conn.begin_nested():
            gravar(conn, registros)

    assert _contagem(conn, "empresa", cnpjs) == 0
    assert _contagem(conn, "dado_anual", cnpjs) == 0

