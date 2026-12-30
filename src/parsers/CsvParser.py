import csv
from pathlib import Path
from typing import Any
from src.parsers.BaseIpParser import CAMPOS_API_DEFECTO, BaseIpParser

class CsvParser(BaseIpParser):
    def __init__(self,campos: tuple[str, ...] = CAMPOS_API_DEFECTO,encoding: str = "utf-8-sig",delimiter: str = ",",) -> None:
        super().__init__(campos=campos, encoding=encoding)
        if not isinstance(delimiter, str) or len(delimiter) != 1:
            raise ValueError("El delimitador CSV debe ser un único carácter.")
        self.delimiter = delimiter

    def parsear(self, fuente: Path) -> list[dict[str, Any]]:
        ruta = Path(fuente)
        if not ruta.exists() or not ruta.is_file():
            raise FileNotFoundError(f"No se encontró el archivo CSV: {ruta}")

        filas: list[dict[str, Any]] = []
        with ruta.open("r", encoding=self.encoding, newline="") as archivo:
            lector = csv.DictReader(archivo, delimiter=self.delimiter)
            for fila in lector:
                if fila and any(valor is not None and str(valor).strip() for valor in fila.values()):
                    filas.append(dict(fila))
        return self._deduplicar(filas)
