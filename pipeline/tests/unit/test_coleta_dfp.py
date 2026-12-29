from io import BytesIO
from zipfile import ZipFile

import pytest
import requests

from capex.coleta.dfp import ErroColeta, baixar_dfp


def _zip_valido():
    conteudo = BytesIO()
    with ZipFile(conteudo, "w") as arquivo_zip:
        arquivo_zip.writestr("exemplo.csv", "coluna;valor\nitem;1\n")
    return conteudo.getvalue()


class Resposta:
    def __init__(self, status_code, content=b""):
        self.status_code = status_code
        self.content = content


def test_baixa_ok(tmp_path):
    zip_esperado = _zip_valido()
    chamadas = []

    def get_falso(url, timeout):
        chamadas.append((url, timeout))
        return Resposta(200, zip_esperado)

    caminho = baixar_dfp(2025, tmp_path, get=get_falso)

    assert caminho.name == "dfp_cia_aberta_2025.zip"
    assert caminho.read_bytes() == zip_esperado
    with ZipFile(caminho) as arquivo_zip:
        assert arquivo_zip.testzip() is None
    assert len(chamadas) == 1
    assert "dfp_cia_aberta_2025.zip" in chamadas[0][0]
    assert chamadas[0][1] is not None
    assert not caminho.with_suffix(".zip.tmp").exists()


def test_404_cita_ano(tmp_path):
    def get_falso(url, timeout):
        return Resposta(404)

    with pytest.raises(ErroColeta, match="2025"):
        baixar_dfp(2025, tmp_path, get=get_falso)


def test_zip_corrompido_preserva_arquivo_anterior(tmp_path):
    destino = tmp_path / "dfp_cia_aberta_2025.zip"
    zip_antigo = _zip_valido()
    destino.write_bytes(zip_antigo)

    def get_falso(url, timeout):
        return Resposta(200, b"xx")

    with pytest.raises(ErroColeta, match="ZIP"):
        baixar_dfp(2025, tmp_path, get=get_falso)

    assert destino.read_bytes() == zip_antigo
    assert not (tmp_path / "dfp_cia_aberta_2025.zip.tmp").exists()


def test_tenta_tres_vezes(tmp_path):
    chamadas = 0

    def get_com_timeout(url, timeout):
        nonlocal chamadas
        chamadas += 1
        raise requests.Timeout("timeout simulado")

    with pytest.raises(ErroColeta, match="2025"):
        baixar_dfp(2025, tmp_path, get=get_com_timeout)

    assert chamadas == 3

