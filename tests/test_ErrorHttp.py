from typing import Any
import pytest
from src.models.Errores import Error400, Error500, ErrorHttp

class _ErrorPrueba(ErrorHttp):
    def detalle_error(self) -> dict:
        return {"codigo": self.codigo, "mensaje": self.mensaje}

def test_error_http_es_abstracta_y_no_se_puede_instanciar() -> None:
    clase_abstracta: Any = ErrorHttp
    with pytest.raises(TypeError):
        clase_abstragit add tests/test_ErrorHttp.pycta(400, "fallo")  # noinspection PyAbstractClass

@pytest.mark.parametrize("codigo_invalido", [True, False, "400", 400.0, None])
def test_codigo_no_entero_o_booleano_lanza_value_error(codigo_invalido) -> None:
    with pytest.raises(ValueError):
        _ErrorPrueba(codigo_invalido, "mensaje válido")  # type: ignore[arg-type]


@pytest.mark.parametrize("mensaje_invalido", ["", "   ", "\t\n", None, 123])
def test_mensaje_vacio_o_invalido_lanza_value_error(mensaje_invalido) -> None:
    with pytest.raises(ValueError):
        Error400(mensaje=mensaje_invalido)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [
        ("  IP inválida  ", "IP inválida"),
        ("\tError de red\n", "Error de red"),
    ],
)
def test_mensaje_recorta_espacios_extremos(entrada: str, esperado: str) -> None:
    err = Error400(mensaje=entrada)

    assert err.mensaje == esperado
    assert err.mostrar_error() == f"HTTP 400: {esperado}"

def test_error400_por_defecto_y_detalle() -> None:
    err = Error400()

    assert err.codigo == 400
    assert err.mostrar_error() == "HTTP 400: Solicitud o IP inválida del cliente"
    assert err.detalle_error() == {
        "codigo": 400,
        "categoria": "cliente",
        "mensaje": "Solicitud o IP inválida del cliente",
        "accion": "revisar parámetros o IP enviada",
    }

def test_error500_por_defecto_y_detalle() -> None:
    err = Error500()

    assert err.codigo == 500
    assert err.mostrar_error() == "HTTP 500: Error interno del servidor"
    assert err.detalle_error() == {
        "codigo": 500,
        "categoria": "servidor",
        "mensaje": "Error interno del servidor",
        "accion": "reintentar más tarde o verificar disponibilidad",
        "formato_origen": "no_json_o_interno",
    }

