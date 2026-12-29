import csv
import io
import zipfile


def test_fixtures_abrem(zip_dfp):
    caminho_zip = zip_dfp(2025)

    with zipfile.ZipFile(caminho_zip) as arquivo_zip:
        arquivos_csv = [nome for nome in arquivo_zip.namelist() if nome.endswith(".csv")]

        assert set(arquivos_csv) == {
            "dfp_cia_aberta_DFC_MI_con_2025.csv",
            "dfp_cia_aberta_DFC_MI_ind_2025.csv",
            "dfp_cia_aberta_DRE_con_2025.csv",
            "dfp_cia_aberta_DRE_ind_2025.csv",
        }
        for nome in arquivos_csv:
            with arquivo_zip.open(nome) as arquivo:
                leitor = csv.reader(
                    io.TextIOWrapper(arquivo, encoding="latin-1", newline=""),
                    delimiter=";",
                )
                cabecalho = next(leitor)
                assert cabecalho

