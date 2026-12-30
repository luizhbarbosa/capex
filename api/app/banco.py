"""Conexão do banco usada pelas rotas da API."""

import os
from collections.abc import Iterator
from urllib.parse import quote_plus

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import Connection


load_dotenv()


def _url_banco() -> str:
    usuario = quote_plus(os.getenv("DB_USER", "root"))
    senha = quote_plus(os.getenv("DB_PASSWORD", ""))
    host = os.getenv("DB_HOST", "localhost")
    porta = os.getenv("DB_PORT", "3306")
    banco = quote_plus(os.getenv("DB_NAME", "capex"))
    return f"mysql+pymysql://{usuario}:{senha}@{host}:{porta}/{banco}?charset=utf8mb4"


engine = create_engine(_url_banco(), pool_pre_ping=True)


def get_conn() -> Iterator[Connection]:
    """Fornece uma conexão SQLAlchemy e a fecha ao fim da requisição."""
    with engine.connect() as conn:
        yield conn
