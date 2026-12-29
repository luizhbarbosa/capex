from decimal import Decimal

import pytest
import requests

from capex.coleta.cadastro import baixar_cadastro
from capex.coleta.dfp import ErroColeta
from capex.coleta.ipca import baixar_ipca


class Resposta:
    def __init__(self, status_code=200, content=b"", dados_json=None):
        self.status_code = status_code
        self.content = content
        self._dados_json = dados_json

    def json(self):
        return self._dados_json


def test_cadastro_ok_grava_csv(tmp_path):
    conteudo = "CNPJ_CIA;SETOR_ATIV\n00.000.000/0001-01;Energia Elétrica\n".encode(
        "latin-1"
    )

    def get_falso(url, timeout):
        assert "cad_cia_aberta.csv" in url
        assert timeout is not None
        return Resposta(content=conteudo)

    caminho = baixar_cadastro(tmp_path, get=get_falso)

    assert caminho.name == "cad_cia_aberta.csv"
    assert caminho.read_bytes() == conteudo
    assert not (tmp_path / "cad_cia_aberta.csv.tmp").exists()


def test_ipca_converte_para_decimal():
    dados = [{"data": "01/01/2025", "valor": "0.16"}]

    def get_falso(url, timeout):
        assert "dataInicial=01%2F01%2F2025" in url
        assert "dataFinal=31%2F12%2F2025" in url
        assert timeout is not None
        return Resposta(dados_json=dados)

    assert baixar_ipca(2025, 2025, get=get_falso) == [(2025, 1, Decimal("0.16"))]


def test_ipca_vazio_gera_erro():
    def get_falso(url, timeout):
        return Resposta(dados_json=[])

    with pytest.raises(ErroColeta, match="vazia|nenhum dado"):
        baixar_ipca(2025, 2025, get=get_falso)


@pytest.mark.parametrize(
    ("funcao", "mensagem_erro"), [("cadastro", "cadastro"), ("ipca", "2025")]
)
def test_tenta_tres_vezes_em_timeout(tmp_path, funcao, mensagem_erro):
    chamadas = 0

    def get_com_timeout(url, timeout):
        nonlocal chamadas
        chamadas += 1
        raise requests.Timeout("timeout simulado")

    with pytest.raises(ErroColeta, match=mensagem_erro):
        if funcao == "cadastro":
            baixar_cadastro(tmp_path, get=get_com_timeout)
        else:
            baixar_ipca(2025, 2025, get=get_com_timeout)

    assert chamadas == 3

