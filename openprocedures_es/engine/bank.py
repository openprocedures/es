"""Conciliación bancaria local y opcional. No usa PSD2 ni se conecta a bancos."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from airlock.sanitizer import AirlockSanitizer

from openprocedures_es.engine.money import Money
from openprocedures_es.engine.xlsx_io import XlsxIo

BANK_ALIASES = {
    "fecha": "fecha",
    "date": "fecha",
    "importe": "importe",
    "amount": "importe",
    "concepto": "concepto",
    "concept": "concepto",
    "descripcion": "concepto",
}


class BankReconciler:
    """Cruza extractos CSV/XLSX con totales de factura ya convertidos a EUR."""

    @staticmethod
    def read_table(path: Path) -> list[dict[str, str]]:
        path = Path(path)
        if path.suffix.lower() == ".xlsx":
            rows = XlsxIo.read(path)
        else:
            with path.open(encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))
        normalized = []
        for row in rows:
            item: dict[str, str] = {}
            for key, value in row.items():
                alias = BANK_ALIASES.get(str(key).strip().lower(), str(key).strip().lower())
                item[alias] = "" if value is None else str(value).strip()
            normalized.append(item)
        return normalized

    @staticmethod
    def reconcile(
        bank_rows: list[dict[str, str]],
        invoices: list[dict[str, Any]],
        salt: str,
    ) -> dict[str, Any]:
        unused_invoices = list(invoices)
        matched: list[dict[str, str]] = []
        unmatched_bank: list[dict[str, str]] = []
        for raw in bank_rows:
            amount = Money.format(abs(Money.parse(raw.get("importe") or "0")))
            fecha = str(raw.get("fecha") or "")
            found_index = None
            for index, invoice in enumerate(unused_invoices):
                invoice_total = Money.format(abs(Money.parse(invoice.get("total_eur") or "0")))
                if invoice_total == amount and (
                    not fecha or str(invoice.get("fecha") or "") == fecha
                ):
                    found_index = index
                    break
            if found_index is None:
                unmatched_bank.append(
                    {
                        "fecha": fecha,
                        "importe_eur": amount,
                        "concepto": str(raw.get("concepto") or ""),
                    }
                )
                continue
            invoice = unused_invoices.pop(found_index)
            matched.append(
                {
                    "fecha": fecha,
                    "importe_eur": amount,
                    "composite_key": str(invoice.get("composite_key") or ""),
                }
            )
        unmatched_invoices = [
            {
                "fecha": str(item.get("fecha") or ""),
                "total_eur": str(item.get("total_eur") or ""),
                "composite_key": str(item.get("composite_key") or ""),
            }
            for item in unused_invoices
        ]
        payload = {
            "draft_only": True,
            "optional": True,
            "matched": matched,
            "unmatched_bank": unmatched_bank,
            "unmatched_invoices": unmatched_invoices,
            "note": "Conciliación local opcional. No hay conexión bancaria ni PSD2.",
        }
        return AirlockSanitizer.sanitize_json(payload, salt)
