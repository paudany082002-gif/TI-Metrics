from __future__ import annotations
from typing import Any
import requests

class IpService:
    def __init__(self, base_url: str = "http://ip-api.com/json",timeout: float = 5.0,estado: int | None = None) -> None:
        if timeout <= 0:
            raise ValueError("El timeout debe ser mayor que 0")
        self._base_url = base_url.rstrip("/")
        self._timeout = float(timeout)
        self.estado = estado

    def consultar_ip(self, ip: str) -> dict[str, Any]:
        ip_limpia = (ip or "").strip()
        if not ip_limpia:
            self.estado = 400
            return {"query": ip_limpia, "status": "fail", "codigo_estado": 400}
        try:
            resp = requests.get(f"{self._base_url}/{ip_limpia}", timeout=self._timeout)
            self.estado = resp.status_code
            if resp.status_code != 200:
                return {"query": ip_limpia, "status": "fail", "codigo_estado": self.estado}
            data = resp.json()
        except requests.exceptions.Timeout:
            self.estado = 504
            return {"query": ip_limpia, "status": "fail", "codigo_estado": 504}
        except requests.exceptions.RequestException:
            self.estado = 500
            return {"query": ip_limpia, "status": "fail", "codigo_estado": 500}

        if not self._validar_respuesta(data):
            self.estado = 400
            return {"query": ip_limpia, "status": "fail", "codigo_estado": 400}

        data.setdefault("codigo_estado", self.estado)
        return data

    @staticmethod
    def _validar_respuesta(data: Any) -> bool:
        return (
                isinstance(data, dict)
                and data.get("status") != "fail"
                and bool(str(data.get("query", "")).strip())
        )


