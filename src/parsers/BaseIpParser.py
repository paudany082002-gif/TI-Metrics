from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

CAMPOS_API_DEFECTO: tuple[str, ...] = (
    "query",
    "status",
    "country",
    "regionName",
    "city",
    "lat",
    "lon",
    "isp",
    "codigo_estado")

class BaseIpParser(ABC):
    def __init__( self, campos: tuple[str, ...] = CAMPOS_API_DEFECTO,encoding: str = "utf-8") -> None:
        if not campos:
            raise ValueError("Debe especificar al menos un campo para el parser.")
        if not isinstance(encoding, str) or not encoding.strip():
            raise ValueError("El encoding no puede estar vacío.")
        self.campos = tuple(campos)
        self.encoding = encoding.strip()

    def _proyectar_campos(self, registro: dict[str, Any]) -> dict[str, Any]:
        ip = str(registro.get("query") or "").strip()
        proyectado: dict[str, Any] = {}

        for campo in self.campos:
            if campo == "query":
                proyectado[campo] = ip
            elif campo == "status":
                proyectado[campo] = str(registro.get("status") or "").strip().lower()
            elif campo == "regionName":
                valor = registro.get("regionName")
                if valor is None:
                    valor = registro.get("region")
                proyectado[campo] = valor
            else:
                proyectado[campo] = registro.get(campo)

        return proyectado

    def _clave_deduplicacion(self, registro: dict[str, Any]) -> tuple[Any, ...]:
        return (
            str(registro.get("query") or "").strip(),
            str(registro.get("status") or "").strip().lower(),
            registro.get("codigo_estado"),
            str(registro.get("country") or "").strip(),
            str(registro.get("regionName") or registro.get("region") or "").strip(),
            str(registro.get("city") or "").strip(),
            str(registro.get("isp") or "").strip(),
        )

    def _deduplicar(self, registros: list[dict[str, Any]]) -> list[dict[str, Any]]:
        vistos: set[tuple[Any, ...]] = set()
        limpios: list[dict[str, Any]] = []

        for reg in registros:
            if not isinstance(reg, dict):
                continue
            ip = str(reg.get("query") or "").strip()
            if not ip:
                continue
            clave = self._clave_deduplicacion(reg)
            if clave not in vistos:
                vistos.add(clave)
                limpios.append(self._proyectar_campos(reg))
        return limpios

    @abstractmethod
    def parsear(self, fuente: Path) -> list[dict[str, Any]]:
        raise NotImplementedError
