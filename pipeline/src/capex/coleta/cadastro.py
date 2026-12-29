import os
from pathlib import Path

import requests

from capex.coleta.dfp import ErroColeta


URL_CADASTRO = (
    "https://dados.cvm.gov.br/dados/CIA_ABERTA/CAD/DADOS/cad_cia_aberta.csv"
)


def baixar_cadastro(pasta: Path, get=requests.get) -> Path:
    """Baixa o cadastro de companhias abertas da CVM para a pasta indicada."""
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    destino = pasta / "cad_cia_aberta.csv"
    temporario = destino.with_suffix(destino.suffix + ".tmp")

    for tentativa in range(1, 4):
        try:
            resposta = get(URL_CADASTRO, timeout=30)
        except requests.RequestException as erro:
            if tentativa == 3:
                raise ErroColeta(
                    f"Falha ao baixar o cadastro da CVM após 3 tentativas: {erro}"
                ) from erro
            continue

        if resposta.status_code == 404:
            raise ErroColeta("Cadastro da CVM não encontrado (HTTP 404).")
        if resposta.status_code >= 500 and tentativa < 3:
            continue
        if resposta.status_code >= 400:
            raise ErroColeta(
                f"Falha ao baixar o cadastro da CVM: resposta HTTP {resposta.status_code}."
            )

        try:
            temporario.write_bytes(resposta.content)
            if temporario.stat().st_size == 0:
                raise ErroColeta("O cadastro da CVM veio vazio.")
            os.replace(temporario, destino)
            return destino
        except OSError as erro:
            raise ErroColeta(f"Não foi possível gravar o cadastro da CVM: {erro}") from erro
        finally:
            temporario.unlink(missing_ok=True)

    raise ErroColeta("Não foi possível baixar o cadastro da CVM após 3 tentativas.")
