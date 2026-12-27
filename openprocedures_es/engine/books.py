"""Exportación de libros registro en CSV y XLSX."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from openprocedures_es.engine.xlsx_io import XlsxIo

HEADERS = [
    "libro",
    "fecha",
    "serie",
    "numero",
    "counterparty_hash",
    "base_eur",
    "tipo_iva",
    "cuota_eur",
    "suplido_eur",
    "retencion_eur",
    "total_eur",
    "clave_349",
    "categoria",
]


class LedgerBooks:
    """Escribe libros registro sin identificadores en claro."""

    @staticmethod
    def rows(records: list[dict[str, Any]]) -> list[list[str]]:
        table = []
        for record in records:
            table.append([str(record.get(header, "")) for header in HEADERS])
        return table

    @staticmethod
    def write_csv(path: Path, records: list[dict[str, Any]]) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(HEADERS)
            writer.writerows(LedgerBooks.rows(records))
        return path

    @staticmethod
    def write_xlsx(path: Path, records: list[dict[str, Any]]) -> Path:
        return XlsxIo.write(path, HEADERS, LedgerBooks.rows(records))
