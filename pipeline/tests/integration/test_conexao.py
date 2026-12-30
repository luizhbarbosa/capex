from sqlalchemy import text

from capex.carga.banco import setores_ativos


def test_setores_ativos(conn):
    setores = setores_ativos(conn)

    assert len(setores) == 3
    assert {nome for _, nome in setores} == {
        "Comunicação e Informática",
        "Telecomunicações",
        "Energia Elétrica",
    }


def test_area_inativa(conn):
    conn.execute(
        text("UPDATE area SET ativa = FALSE WHERE nome = :nome"),
        {"nome": "Computação"},
    )

    nomes = {nome for _, nome in setores_ativos(conn)}

    assert "Comunicação e Informática" not in nomes
    assert "Telecomunicações" in nomes

