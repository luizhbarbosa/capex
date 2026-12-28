"""Configuração de fontes, dados locais e conexão com o banco."""

import os
from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv

load_dotenv()

URL_DFP = (
    "https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/"
    "dfp_cia_aberta_{ano}.zip"
)
URL_CADASTRO = (
    "https://dados.cvm.gov.br/dados/CIA_ABERTA/CAD/DADOS/"
    "cad_cia_aberta.csv"
)
URL_IPCA = (
    "https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados"
    "?formato=json&dataInicial={data_inicial}&dataFinal={data_final}"
)
PASTA_DADOS = Path(__file__).resolve().parents[2] / "dados"
PALAVRAS_CAPEX = (
    "imobilizad",
    "intangiv",
    "ativo de contrato",
    "ativo contratual",
)


def url_banco() -> str:
    """Monta a URL SQLAlchemy com os parâmetros definidos no ambiente."""
    usuario = quote_plus(os.getenv("DB_USER", "root"))
    senha = quote_plus(os.getenv("DB_PASSWORD", ""))
    host = os.getenv("DB_HOST", "localhost")
    porta = os.getenv("DB_PORT", "3306")
    banco = quote_plus(os.getenv("DB_NAME", "capex"))
    return f"mysql+pymysql://{usuario}:{senha}@{host}:{porta}/{banco}?charset=utf8mb4"
