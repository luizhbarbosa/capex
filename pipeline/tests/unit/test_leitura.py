from decimal import Decimal
from zipfile import ZIP_DEFLATED, ZipFile

import pytest

from capex.limpeza.leitura import ler_demonstracao


def test_ignora_penultimo(zip_dfp):
    dados = ler_demonstracao(zip_dfp(2025), 2025, "DFC")
    alfa = dados[dados["cnpj"] == "00.000.000/0001-01"]

    assert Decimal("-999000") not in alfa["valor"].tolist()


def test_maior_versao(zip_dfp):
    dados = ler_demonstracao(zip_dfp(2025), 2025, "DFC")
    alfa = dados[dados["cnpj"] == "00.000.000/0001-01"]

    assert not alfa.empty
    assert set(alfa["versao"]) == {2}


def test_fallback_individual(zip_dfp):
    dados = ler_demonstracao(zip_dfp(2025), 2025, "DFC")
    beta = dados[dados["cnpj"] == "00.000.000/0001-02"]

    assert not beta.empty
    assert set(beta["demonstracao"]) == {"individual"}


def test_escala(zip_dfp):
    dados = ler_demonstracao(zip_dfp(2025), 2025, "DFC")
    linha = dados[
        (dados["cnpj"] == "00.000.000/0001-01")
        & (dados["cd_conta"] == "6.02.01")
    ].iloc[0]

    assert linha["valor"] == Decimal("-120000")


def test_escala_desconhecida(zip_dfp, tmp_path):
    zip_original = zip_dfp(2025)
    zip_alterado = tmp_path / "dfp_escala_desconhecida.zip"
    nome_alvo = "dfp_cia_aberta_DFC_MI_con_2025.csv"

    with ZipFile(zip_original) as original, ZipFile(
        zip_alterado, "w", compression=ZIP_DEFLATED
    ) as alterado:
        for nome in original.namelist():
            conteudo = original.read(nome)
            if nome == nome_alvo:
                conteudo = conteudo.replace(b";MIL;", b";MILHAO;")
            alterado.writestr(nome, conteudo)

    with pytest.raises(ValueError, match="MILHAO"):
        ler_demonstracao(zip_alterado, 2025, "DFC")


def test_le_dre_e_converte_escala(zip_dfp):
    dados = ler_demonstracao(zip_dfp(2025), 2025, "DRE")
    alfa = dados[
        (dados["cnpj"] == "00.000.000/0001-01")
        & (dados["cd_conta"] == "3.01")
    ].iloc[0]

    assert alfa["valor"] == Decimal("1000000")

