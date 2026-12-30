import os

import certifi
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Connection, Engine

from capex.config import url_banco


def criar_engine() -> Engine:
    """Cria o engine SQLAlchemy usando a configuração do ambiente."""
    opcoes = {"pool_pre_ping": True}
    if os.getenv("DB_SSL", "").strip().lower() == "true":
        opcoes["connect_args"] = {"ssl": {"ca": certifi.where()}}
    return create_engine(url_banco(), **opcoes)


def setores_ativos(conn: Connection) -> list[tuple[int, str]]:
    """Retorna setores associados a pelo menos uma área ativa."""
    consulta = text(
        """
        SELECT DISTINCT setor.id, setor.nome
        FROM area
        JOIN area_setor ON area_setor.area_id = area.id
        JOIN setor ON setor.id = area_setor.setor_id
        WHERE area.ativa = TRUE
        ORDER BY setor.id
        """
    )
    return [(int(id_setor), nome) for id_setor, nome in conn.execute(consulta)]
