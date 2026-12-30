from decimal import Decimal

from app.servicos.ranking import (
    distribuir_uf,
    fator,
    montar_ranking,
    resumir_setor,
    tendencia,
)


IPCA = {2024: Decimal("10"), 2025: Decimal("0")}


def _linha(cnpj, ano, capex, receita, situacao="ok", setor="Energia Elétrica"):
    return {
        "cnpj": cnpj,
        "ano": ano,
        "capex": Decimal(str(capex)) if capex is not None else None,
        "receita": Decimal(str(receita)) if receita is not None else None,
        "situacao": situacao,
        "setor_id": 3,
        "setor": setor,
    }


def test_energia():
    linhas = [
        _linha("alfa", 2025, "150000", "1000000"),
        _linha("alfa", 2023, "100000", "800000"),
        _linha("gama", 2025, "80000", "400000"),
    ]

    resumo = resumir_setor(linhas, fator(IPCA, 2025))

    assert resumo["capex"] == Decimal("230000")
    assert resumo["intensidade"] == Decimal("230000") / Decimal("1400000")
    assert abs(resumo["variacao"] - (Decimal(150) / Decimal(110) - 1)) < Decimal("0.000001")
    assert resumo["tendencia"] == "crescendo"


def test_telecom():
    linhas = [
        _linha("beta", 2025, "200000", "2000000", setor="Telecomunicações"),
        _linha("beta", 2023, "200000", "1500000", setor="Telecomunicações"),
    ]

    resumo = resumir_setor(linhas, fator(IPCA, 2025))

    assert resumo["intensidade"] == Decimal("0.10")
    assert abs(resumo["variacao"] - (Decimal(200) / Decimal(220) - 1)) < Decimal("0.000001")
    assert resumo["tendencia"] == "estavel"


def test_receita_zero():
    linhas = [
        _linha("epsilon", 2025, "10000", "0"),
        _linha("delta", 2025, None, "400000", "conferir"),
    ]

    resumo = resumir_setor(linhas, Decimal("1"))

    assert resumo["capex"] == Decimal("10000")
    assert resumo["intensidade"] is None
    assert resumo["tendencia"] == "sem_base"
    assert resumo["empresas"] == 1
    assert resumo["empresas_fora"] == 1


def test_limites():
    assert tendencia(Decimal("110"), Decimal("100")) == (
        Decimal("0.1"),
        "crescendo",
    )
    assert tendencia(Decimal("90"), Decimal("100")) == (
        Decimal("-0.1"),
        "caindo",
    )


def test_sem_base():
    assert tendencia(Decimal("100"), Decimal("0")) == (None, "sem_base")
    assert tendencia(Decimal("100"), None) == (None, "sem_base")
    assert tendencia(None, Decimal("100")) == (None, "sem_base")


def test_local():
    distribuicao = distribuir_uf(
        Decimal("1000"),
        "BA",
        [{"uf": "SP", "valor": Decimal("300"), "fonte": "fonte fictícia"}],
    )

    assert distribuicao == [
        {"uf": "SP", "valor": Decimal("300"), "origem_uf": "informado"},
        {"uf": "BA", "valor": Decimal("700"), "origem_uf": "sede"},
    ]

    uf_unica = distribuir_uf(
        Decimal("1000"),
        "BA",
        [{"uf": "MG", "valor": None, "fonte": "fonte fictícia"}],
    )
    assert uf_unica == [
        {"uf": "MG", "valor": Decimal("1000"), "origem_uf": "informado"}
    ]

    sem_valores = distribuir_uf(
        Decimal("1000"),
        "BA",
        [
            {"uf": "SP", "valor": None, "fonte": "fonte fictícia"},
            {"uf": "MG", "valor": None, "fonte": "fonte fictícia"},
        ],
    )
    assert sem_valores == [
        {"uf": "BA", "valor": Decimal("1000"), "origem_uf": "sede"}
    ]


def test_montar_ranking():
    setores = [
        {"setor": "A", "capex": Decimal("10")},
        {"setor": "B", "capex": Decimal("20")},
        {"setor": "C", "capex": None},
    ]

    assert [setor["setor"] for setor in montar_ranking(setores)] == ["B", "A", "C"]
