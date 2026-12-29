from datetime import datetime
from decimal import Decimal, InvalidOperation
from urllib.parse import urlencode

import requests

from capex.coleta.dfp import ErroColeta


URL_IPCA = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados"


def baixar_ipca(ano_inicial: int, ano_final: int, get=requests.get) -> list[tuple[int, int, Decimal]]:
    """Busca as variações mensais do IPCA e retorna (ano, mês, variação)."""
    if ano_inicial > ano_final:
        raise ErroColeta("O ano inicial do IPCA não pode ser posterior ao ano final.")

    parametros = urlencode(
        {
            "formato": "json",
            "dataInicial": f"01/01/{ano_inicial}",
            "dataFinal": f"31/12/{ano_final}",
        }
    )
    url = f"{URL_IPCA}?{parametros}"

    for tentativa in range(1, 4):
        try:
            resposta = get(url, timeout=30)
        except requests.RequestException as erro:
            if tentativa == 3:
                raise ErroColeta(
                    f"Falha ao baixar IPCA de {ano_inicial} a {ano_final} após 3 tentativas: {erro}"
                ) from erro
            continue

        if resposta.status_code == 404:
            raise ErroColeta(
                f"Série do IPCA não encontrada para {ano_inicial} a {ano_final} (HTTP 404)."
            )
        if resposta.status_code >= 500 and tentativa < 3:
            continue
        if resposta.status_code >= 400:
            raise ErroColeta(
                f"Falha ao baixar IPCA: resposta HTTP {resposta.status_code}."
            )
        break
    else:
        raise ErroColeta(f"Não foi possível baixar IPCA de {ano_inicial} a {ano_final}.")

    try:
        dados = resposta.json()
    except (ValueError, TypeError) as erro:
        raise ErroColeta("A resposta da API do IPCA não contém JSON válido.") from erro
    if not isinstance(dados, list):
        raise ErroColeta("A resposta da API do IPCA tem formato inválido.")
    if not dados:
        raise ErroColeta("A resposta da API do IPCA está vazia; nenhum dado mensal foi retornado.")

    valores = []
    for item in dados:
        try:
            data = datetime.strptime(item["data"], "%d/%m/%Y")
            variacao = Decimal(str(item["valor"]))
            if not variacao.is_finite():
                raise InvalidOperation
        except (KeyError, TypeError, ValueError, InvalidOperation) as erro:
            raise ErroColeta("A API do IPCA retornou um registro mensal inválido.") from erro
        valores.append((data.year, data.month, variacao))

    return sorted(valores, key=lambda item: (item[0], item[1]))
