from pathlib import Path
from zipfile import ZipFile

import pytest


@pytest.fixture
def zip_dfp(tmp_path):
    pasta_fixtures = Path(__file__).parent / "fixtures"

    def criar_zip(ano):
        pasta_ano = pasta_fixtures / str(ano)
        caminho_zip = tmp_path / f"dfp_cia_aberta_{ano}.zip"
        with ZipFile(caminho_zip, "w") as arquivo_zip:
            for caminho_csv in sorted(pasta_ano.glob("*.csv")):
                arquivo_zip.write(caminho_csv, arcname=caminho_csv.name)
        return caminho_zip

    return criar_zip
