import json
from pathlib import Path
from typing import Any
from src.parsers.BaseIpParser import CAMPOS_API_DEFECTO, BaseIpParser

class JsonParser(BaseIpParser):
    def __init__(self,campos: tuple[str, ...] = CAMPOS_API_DEFECTO,encoding: str = "utf-8") -> None:
        super().__init__(campos = campos, encoding = encoding)

    def parsear(self, fuente: Path) -> list[dict[str, Any]]:
        ruta = Path(fuente)
        if not ruta.exists() or not ruta.is_file():
            raise FileNotFoundError(f"No se encontró el archivo JSON: {ruta}")
        with ruta.open("r", encoding = self.encoding) as archivo:
            contenido = json.load(archivo)

        if isinstance(contenido, dict):
            registros = [contenido]
        elif isinstance(contenido, list):
            registros = [item for item in contenido if isinstance(item, dict)]
        else:
            raise ValueError("El JSON debe contener un objeto o una lista de objetos.")
        return self._deduplicar(registros)
