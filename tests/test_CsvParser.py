from pathlib import Path
import pytest

from src.parsers.CsvParser import CsvParser


def test_parsear_csv_deduplica_y_conserva_fallos(tmp_path: Path) -> None:
    archivo = tmp_path / "ips.csv"
    archivo.write_text(
        "query,status,codigo_estado,country,regionName,city,lat,lon,isp\n"
        "8.8.8.8,success,200,US,California,Mountain View,37.386,-122.0838,Google LLC\n"
        "8.8.8.8,success,200,US,California,Mountain View,37.386,-122.0838,Google LLC\n"
        "1.1.1.1,fail,500,AU,Queensland,Brisbane,-27.47,153.02,Cloudflare\n",
        encoding="utf-8",
    )
    parser = CsvParser(encoding="utf-8")
    resultado = parser.parsear(archivo)
    assert len(resultado) == 2
    assert resultado[0]["query"] == "8.8.8.8"
    assert resultado[0]["status"] == "success"
    assert resultado[1]["query"] == "1.1.1.1"
    assert resultado[1]["codigo_estado"] == "500" or resultado[1]["codigo_estado"] == 500


def test_parsear_csv_inexistente_lanza_file_not_found(tmp_path: Path) -> None:
    parser = CsvParser()
    ruta_inexistente = tmp_path / "no_existe.csv"
    with pytest.raises(FileNotFoundError):
        parser.parsear(ruta_inexistente)

@pytest.mark.parametrize("delimiter_invalido", ["", ";;", "\t\t"])
def test_init_delimiter_invalido_lanza_value_error(delimiter_invalido: str) -> None:
    # Arrange & Act & Assert
    with pytest.raises(ValueError) as exc_info:
        CsvParser(delimiter=delimiter_invalido)
    assert "delimitador" in str(exc_info.value).lower()
