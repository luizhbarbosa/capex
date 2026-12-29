import os
import zlib
from pathlib import Path
from zipfile import BadZipFile, ZipFile

import requests


class ErroColeta(RuntimeError):
    """Falha ao baixar ou validar um arquivo de dados da CVM."""


def baixar_dfp(ano: int, pasta: Path, get=requests.get) -> Path:
    """Baixa e valida o ZIP DFP anual antes de substituir o arquivo de destino."""
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    destino = pasta / f"dfp_cia_aberta_{ano}.zip"
    temporario = destino.with_suffix(destino.suffix + ".tmp")
    url = (
        "https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/"
        f"dfp_cia_aberta_{ano}.zip"
    )
    tentativas = 3

    for tentativa in range(1, tentativas + 1):
        try:
            resposta = get(url, timeout=30)
        except requests.Timeout as erro:
            if tentativa == tentativas:
                raise ErroColeta(
                    f"Timeout ao baixar o DFP de {ano} após {tentativas} tentativas."
                ) from erro
            continue
        except requests.RequestException as erro:
            if tentativa == tentativas:
                raise ErroColeta(
                    f"Falha ao baixar o DFP de {ano} após {tentativas} tentativas: {erro}"
                ) from erro
            continue

        if resposta.status_code == 404:
            raise ErroColeta(f"Não existe arquivo DFP disponível para o ano {ano} (HTTP 404).")
        if resposta.status_code >= 500 and tentativa < tentativas:
            continue
        if resposta.status_code >= 400:
            raise ErroColeta(
                f"Falha ao baixar o DFP de {ano}: resposta HTTP {resposta.status_code}."
            )

        try:
            temporario.write_bytes(resposta.content)
            with ZipFile(temporario) as arquivo_zip:
                membro_corrompido = arquivo_zip.testzip()
            if membro_corrompido is not None:
                raise ErroColeta(
                    f"O ZIP DFP de {ano} está corrompido no arquivo {membro_corrompido}."
                )
            os.replace(temporario, destino)
            return destino
        except (BadZipFile, EOFError, zlib.error) as erro:
            raise ErroColeta(f"O arquivo DFP de {ano} não é um ZIP válido.") from erro
        except OSError as erro:
            raise ErroColeta(f"Não foi possível gravar ou validar o DFP de {ano}: {erro}") from erro
        finally:
            temporario.unlink(missing_ok=True)

    raise ErroColeta(f"Não foi possível baixar o DFP de {ano}.")
