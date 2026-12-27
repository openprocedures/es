"""Importación tolerante CSV/XLSX y deduplicación por clave compuesta."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from airlock.counterparty import CounterpartyHasher
from airlock.sanitizer import AirlockSanitizer

from openprocedures_es.engine.money import Money
from openprocedures_es.engine.xlsx_io import XlsxIo

HEADER_ALIASES = {
    "fecha": "fecha",
    "date": "fecha",
    "serie": "serie",
    "series": "serie",
    "numero": "numero",
    "número": "numero",
    "number": "numero",
    "nif": "nif_contraparte",
    "nif_contraparte": "nif_contraparte",
    "contraparte": "nif_contraparte",
    "base": "base",
    "base_imponible": "base",
    "tipo_iva": "tipo_iva",
    "iva": "tipo_iva",
    "cuota": "cuota",
    "cuota_iva": "cuota",
    "retencion": "retencion",
    "retención": "retencion",
    "tipo_retencion": "tipo_retencion",
    "moneda": "moneda",
    "currency": "moneda",
    "tipo_cambio": "tipo_cambio",
    "fx": "tipo_cambio",
    "suplido": "suplido",
    "clave_349": "clave_349",
    "categoria": "categoria",
    "categoría": "categoria",
    "inversion": "inversion",
    "inversión": "inversion",
    "libro": "libro",
    "rectificativa": "rectificativa",
    "descripcion": "descripcion",
}


class InvoiceIngest:
    """Normaliza facturas y bloquea duplicados exactos."""

    @staticmethod
    def read_table(path: Path) -> list[dict[str, str]]:
        path = Path(path)
        if path.suffix.lower() == ".xlsx":
            rows = XlsxIo.read(path)
        else:
            with path.open(encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))
        return [InvoiceIngest.normalize_headers(row) for row in rows]

    @staticmethod
    def normalize_headers(row: dict[str, Any]) -> dict[str, str]:
        normalized: dict[str, str] = {}
        for key, value in row.items():
            alias = HEADER_ALIASES.get(str(key).strip().lower(), str(key).strip().lower())
            normalized[alias] = "" if value is None else str(value).strip()
        return normalized

    @staticmethod
    def composite_key(record: dict[str, Any]) -> str:
        return "|".join(
            [
                str(record.get("libro", "")),
                str(record.get("serie", "")),
                str(record.get("numero", "")),
                str(record.get("fecha", "")),
                str(record.get("counterparty_hash", "")),
                str(record.get("total_eur", "")),
            ]
        )

    @staticmethod
    def prepare(
        rows: list[dict[str, Any]],
        salt: str,
        default_book: str,
    ) -> dict[str, Any]:
        prepared: list[dict[str, Any]] = []
        seen: dict[str, dict[str, Any]] = {}
        duplicates: list[dict[str, Any]] = []
        for raw in rows:
            row = InvoiceIngest.normalize_headers(raw)
            book = row.get("libro") or default_book
            currency = (row.get("moneda") or "EUR").upper()
            fx = row.get("tipo_cambio") or ("1" if currency == "EUR" else "")
            if currency != "EUR" and not fx:
                raise ValueError("una factura en moneda extranjera exige tipo_cambio explícito")
            base = Money.round(Money.parse(row.get("base") or "0") * Money.parse(fx or "1"))
            rate = Money.parse(row.get("tipo_iva") or "0")
            if rate > 1:
                rate = rate / Money.parse("100")
            cuota = Money.round(row.get("cuota") or Money.mul(base, rate))
            if currency != "EUR" and row.get("cuota"):
                cuota = Money.round(Money.parse(row.get("cuota")) * Money.parse(fx))
            suplido = Money.round(Money.parse(row.get("suplido") or "0") * Money.parse(fx or "1"))
            retencion = Money.round(Money.parse(row.get("retencion") or "0") * Money.parse(fx or "1"))
            nif = row.get("nif_contraparte") or ""
            counterparty_hash = CounterpartyHasher.digest(nif, salt) if nif else ""
            total = Money.add(base, cuota, suplido)
            record = {
                "libro": book,
                "fecha": row.get("fecha", ""),
                "serie": row.get("serie", ""),
                "numero": row.get("numero", ""),
                "counterparty_hash": counterparty_hash,
                "base_eur": Money.format(base),
                "tipo_iva": f"{rate:.2f}",
                "cuota_eur": Money.format(cuota),
                "suplido_eur": Money.format(suplido),
                "retencion_eur": Money.format(retencion),
                "tipo_retencion": row.get("tipo_retencion", ""),
                "moneda": currency,
                "tipo_cambio": fx or "1",
                "clave_349": row.get("clave_349", ""),
                "categoria": row.get("categoria", ""),
                "inversion": row.get("inversion", "").lower() in {"1", "true", "si", "sí", "yes"},
                "rectificativa": row.get("rectificativa", "").lower() in {"1", "true", "si", "sí", "yes"}
                or Money.parse(base) < 0,
                "descripcion": row.get("descripcion", ""),
                "total_eur": Money.format(total),
            }
            key = InvoiceIngest.composite_key(record)
            record["composite_key"] = key
            if key in seen:
                duplicates.append(record)
                continue
            seen[key] = record
            prepared.append(record)
        sanitized = AirlockSanitizer.sanitize_json(prepared, salt)
        return {
            "records": sanitized,
            "duplicates": AirlockSanitizer.sanitize_json(duplicates, salt),
            "duplicate_blocked": bool(duplicates),
        }
