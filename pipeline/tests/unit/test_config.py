from capex import config


def test_config_palavras():
    assert len(config.PALAVRAS_CAPEX) == 4
    assert all(palavra == palavra.lower() for palavra in config.PALAVRAS_CAPEX)
    assert all(palavra.isascii() for palavra in config.PALAVRAS_CAPEX)
