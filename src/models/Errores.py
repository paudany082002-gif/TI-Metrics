from abc import ABC, abstractmethod
from src.services.IpService import IpService

class ErrorHttp(ABC):

    def __init__(self, codigo: int, mensaje: str, ip_servicio: IpService | None = None):
        if isinstance(codigo, bool) or not isinstance(codigo, int):
            raise ValueError("El código HTTP debe ser un entero válido.")
        if not isinstance(mensaje, str) or not mensaje.strip():
            raise ValueError("El mensaje de error no puede estar vacío.")
        self.codigo = codigo
        self.mensaje = mensaje.strip()
        self.ip_servicio = ip_servicio

    def mostrar_error(self) -> str:
        return f"HTTP {self.codigo}: {self.mensaje}"

    @abstractmethod
    def detalle_error(self) -> dict:
        raise NotImplementedError

class Error400(ErrorHttp):

    def __init__(self, mensaje: str = "Solicitud o IP inválida del cliente", ip_servicio: IpService | None = None):
        super().__init__(400, mensaje, ip_servicio)

    def detalle_error(self) -> dict:
        return {
            "codigo": self.codigo,
            "categoria": "cliente",
            "mensaje": self.mensaje,
            "accion": "revisar parámetros o IP enviada",
        }


class Error500(ErrorHttp):
    def __init__(self, mensaje: str = "Error interno del servidor", ip_servicio: IpService | None = None):
        super().__init__(500, mensaje, ip_servicio)

    def detalle_error(self) -> dict:
        return {
            "codigo": self.codigo,
            "categoria": "servidor",
            "mensaje": self.mensaje,
            "accion": "reintentar más tarde o verificar disponibilidad",
            "formato_origen": "no_json_o_interno",
        }
