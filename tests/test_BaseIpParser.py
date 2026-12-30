from pathlib import Path
from typing import Any
import pytest
from src.parsers.BaseIpParser import CAMPOS_API_DEFECTO, BaseIpParser

class _ParserDummy(BaseIpParser):
    def parsear(self, fuente: Path) -> list[dict[str, Any]]:
        return self._deduplicar([])

def test_base_ip_parser_es_abstracta_y_no_se_puede_instanciar() -> None:
    clase_abstracta: Any = BaseIpParser
    with pytest.raises(TypeError) as exc_info:
        clase_abstracta()  # noinspection PyAbstractClass
    assert "abstract" in str(exc_info.value).lower()

@pytest.mark.parametrize("campos_invalidos", [(), []])
def test_init_campos_vacios_lanza_value_error(campos_invalidos: Any) -> None:
    # Arrange & Act & Assert
    with pytest.raises(ValueError) as exc_info:
        _ParserDummy(campos=campos_invalidos)

    assert "campo" in str(exc_info.value).lower()

@pytest.mark.parametrize("encoding_invalido", ["", "   ", "\t\n"])
def test_init_encoding_vacio_lanza_value_error(encoding_invalido: str) -> None:
    with pytest.raises(ValueError) as exc_info:
        _ParserDummy(encoding=encoding_invalido)
    assert "encoding" in str(exc_info.value).lower()

def test_deduplicar_conserva_fallos_y_elimina_duplicados() -> None:
    # Arrange
    parser = _ParserDummy(encoding=" utf-8 ")
    registros = [
        {
            "query": " 8.8.8.8 ",
            "status": "SUCCESS",
            "codigo_estado": 200,
            "country": "US",
            "regionName": "California",
            "city": "Mountain View",
            "lat": 37.386,
            "lon": -122.0838,
            "isp": "Google LLC",
            "extra_no_deseado": "ignorar",
        },
        {
            "query": "8.8.8.8",
            "status": "success",
            "codigo_estado": 200,
            "country": "US",
            "regionName": "California",
            "city": "Mountain View",
            "lat": 37.386,
            "lon": -122.0838,
            "isp": "Google LLC",
        },
        {
            "query": "1.1.1.1",
            "status": "FAIL",
            "codigo_estado": 500,
            "country": "AU",
            "region": "Queensland",
            "city": "Brisbane",
            "lat": -27.47,
            "lon": 153.02,
            "isp": "Cloudflare",
        },
        {"query": "   ", "status": "fail", "codigo_estado": 400},
    ]
    resultado = parser._deduplicar(registros)

    assert parser.campos == CAMPOS_API_DEFECTO
    assert parser.encoding == "utf-8"
    assert len(resultado) == 2
    assert resultado[0]["query"] == "8.8.8.8"
    assert resultado[0]["status"] == "success"
    assert "extra_no_deseado" not in resultado[0]
    assert resultado[1]["codigo_estado"] == 500
    assert resultado[1]["regionName"] == "Queensland"

def test_deduplicar_ignora_entradas_no_dict_y_proyecta_campos_personalizados() -> None:
    parser = _ParserDummy(campos=("query", "status", "codigo_estado"))
    registros: list[Any] = [
        "no_es_dict",
        None,
        {"query": "9.9.9.9", "status": "fail", "codigo_estado": 400, "isp": "Quad9"},
    ]
    resultado = parser._deduplicar(registros)
    assert resultado == [{"query": "9.9.9.9", "status": "fail", "codigo_estado": 400}]
