import pytest
import requests

from src.services.IpService import IpService  # Ajusta a src.ip_service si usas snake_case


class _RespuestaFalsa:
    def __init__(self, status_code: int, payload: dict) -> None:
        self.status_code = status_code
        self._payload = payload
    def json(self) -> dict:
        return self._payload

@pytest.fixture
def servicio_ip() -> IpService:
    # Arrange: instancia base reutilizable
    url_base = "http://" + "ip-api.com/json/"
    return IpService(base_url=url_base, timeout=5.0)

@pytest.mark.parametrize("timeout_invalido", [0, -1, -0.5])
def test_timeout_invalido_lanza_value_error(timeout_invalido: float) -> None:
    # Arrange / Act / Assert: frontera de constructor
    with pytest.raises(ValueError, match="mayor que 0"):
        IpService(timeout=timeout_invalido)

def test_consultar_ip_exitosa_sin_doble_barra(monkeypatch, servicio_ip: IpService) -> None:
    # Arrange
    llamadas: list[str] = []
    url_esperada = "http://" + "ip-api.com/json/8.8.8.8"

    def fake_get(url: str, timeout: float) -> _RespuestaFalsa:
        llamadas.append(url)
        assert timeout == 5.0
        return _RespuestaFalsa(200, {"query": "8.8.8.8", "status": "success"})

    monkeypatch.setattr(requests, "get", fake_get)
    # Act
    resultado = servicio_ip.consultar_ip("  8.8.8.8 ")
    assert llamadas == [url_esperada]
    assert servicio_ip.estado == 200
    assert resultado["query"] == "8.8.8.8"

@pytest.mark.parametrize("ip_entrada", ["", "   ", "\t"])
def test_consultar_ip_vacia_o_espacios_frontera(servicio_ip: IpService, ip_entrada: str) -> None:
    # Act
    resultado = servicio_ip.consultar_ip(ip_entrada)
    assert servicio_ip.estado == 400
    assert resultado == {"query": ip_entrada.strip(), "status": "fail", "codigo_estado": 400}

def test_consultar_ip_timeout_retorna_504(monkeypatch, servicio_ip: IpService) -> None:
    # Arrange
    def fake_get(*_args, **_kwargs):
        raise requests.exceptions.Timeout()
    monkeypatch.setattr(requests, "get", fake_get)
    # Act
    resultado = servicio_ip.consultar_ip("1.1.1.1")
    # Assert
    assert servicio_ip.estado == 504
    assert resultado["codigo_estado"] == 504

def test_consultar_ip_error_red_retorna_500(monkeypatch, servicio_ip: IpService) -> None:
    # Arrange
    def fake_get(*_args, **_kwargs):
        raise requests.exceptions.RequestException("fallo de red")
    monkeypatch.setattr(requests, "get", fake_get)
    # Act
    resultado = servicio_ip.consultar_ip("1.1.1.1")
    # Assert
    assert servicio_ip.estado == 500
    assert resultado["codigo_estado"] == 500

def test_validar_respuesta_casos_limite() -> None:
    # Arrange / Act / Assert
    assert IpService._validar_respuesta({"query": "8.8.8.8", "status": "success"}) is True
    assert IpService._validar_respuesta({"query": "", "status": "success"}) is False
    assert IpService._validar_respuesta({"query": "8.8.8.8", "status": "fail"}) is False
    assert IpService._validar_respuesta(None) is False
