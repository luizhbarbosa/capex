import pandas as pd

from capex.limpeza.setores import classificar


COLUNAS_CADASTRO = ["CNPJ_CIA", "DENOM_SOCIAL", "UF", "SETOR_ATIV", "SIT"]


def _cadastro_base():
    return pd.DataFrame(
        [
            [
                "00.000.000/0001-03",
                "Gama Transmissão",
                "MG",
                "Emp. Adm. Part. - Energia Elétrica",
                "ATIVO",
            ],
            [
                "00.000.000/0001-06",
                "Zeta Alimentos",
                "SP",
                "Alimentos",
                "ATIVO",
            ],
        ],
        columns=COLUNAS_CADASTRO,
    )


def test_holding_cai_no_setor_sem_prefixo():
    setores = ["Energia Elétrica", "Telecomunicações"]

    resultado = classificar(_cadastro_base(), setores)

    assert resultado.to_dict("records") == [
        {
            "cnpj": "00.000.000/0001-03",
            "nome": "Gama Transmissão",
            "uf_sede": "MG",
            "setor": "Energia Elétrica",
        }
    ]


def test_fora_da_lista_nao_aparece():
    resultado = classificar(_cadastro_base(), ["Energia Elétrica", "Telecomunicações"])

    assert "00.000.000/0001-06" not in resultado["cnpj"].tolist()


def test_cnpj_repetido_prefere_ativo():
    cnpj = "00.000.000/0001-99"
    cadastro = pd.DataFrame(
        [
            [cnpj, "Empresa Teste", "SP", "Telecomunicações", "CANCELADO"],
            [
                cnpj,
                "Empresa Teste",
                "BA",
                "Emp. Adm. Part. - Energia Elétrica",
                "ATIVO",
            ],
        ],
        columns=COLUNAS_CADASTRO,
    )

    resultado = classificar(cadastro, ["Energia Elétrica", "Telecomunicações"])

    assert len(resultado) == 1
    assert resultado.iloc[0]["setor"] == "Energia Elétrica"
    assert resultado.iloc[0]["uf_sede"] == "BA"


def test_lista_vazia_retorna_dataframe_vazio():
    resultado = classificar(_cadastro_base(), [])

    assert resultado.empty
    assert list(resultado.columns) == ["cnpj", "nome", "uf_sede", "setor"]

