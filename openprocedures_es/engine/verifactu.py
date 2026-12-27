"""Validador estructural previo de factura. No es emisión certificada ni RRSIF."""

from __future__ import annotations

from typing import Any
from xml.etree import ElementTree as ET

from openprocedures_es.engine.money import Money


class StructuralInvoiceValidator:
    """Comprueba campos, numeración, desglose de IVA y signos de rectificativas."""

    DISCLAIMER = (
        "Validación previa estructural. No es emisión certificada Veri*Factu "
        "ni presentación RRSIF."
    )

    @staticmethod
    def validate_record(record: dict[str, Any]) -> list[str]:
        errors: list[str] = []
        for field in ("fecha", "serie", "numero", "base_eur", "tipo_iva", "cuota_eur"):
            if not str(record.get(field, "")).strip():
                errors.append(f"falta el campo obligatorio {field}")
        try:
            base = Money.parse(record.get("base_eur"))
            cuota = Money.parse(record.get("cuota_eur"))
            rate = Money.parse(record.get("tipo_iva"))
        except (TypeError, ValueError):
            errors.append("base, tipo o cuota no son importes Decimal válidos")
            return errors
        expected = Money.mul(base, rate)
        if Money.round(cuota) != expected and Money.parse(record.get("suplido_eur") or "0") == 0:
            if abs(Money.parse(cuota) - expected) > Money.parse("0.01"):
                errors.append("el desglose de IVA no cuadra con base y tipo")
        if record.get("rectificativa") and base > 0 and cuota > 0:
            errors.append("una rectificativa debe informar base o cuota con signo negativo")
        return errors

    @staticmethod
    def validate_series(records: list[dict[str, Any]]) -> list[str]:
        errors: list[str] = []
        by_series: dict[str, list[int]] = {}
        for record in records:
            serie = str(record.get("serie") or "")
            numero = str(record.get("numero") or "")
            if not numero.isdigit():
                errors.append(f"numeración no correlativa o no numérica en serie {serie}")
                continue
            by_series.setdefault(serie, []).append(int(numero))
        for serie, numbers in by_series.items():
            ordered = sorted(numbers)
            if ordered != list(range(ordered[0], ordered[0] + len(ordered))):
                errors.append(f"la serie {serie} no tiene numeración correlativa")
        return errors

    @staticmethod
    def _local(tag: str) -> str:
        return tag.rsplit("}", 1)[-1]

    @staticmethod
    def records_from_xml(xml_text: str) -> list[dict[str, Any]]:
        root = ET.fromstring(xml_text)
        records: list[dict[str, Any]] = []
        invoices = [node for node in root.iter() if StructuralInvoiceValidator._local(node.tag) == "Invoice"]
        if not invoices and StructuralInvoiceValidator._local(root.tag) in {"Facturae", "Invoice"}:
            invoices = [root]
        for invoice in invoices:
            values: dict[str, str] = {}
            for node in invoice.iter():
                name = StructuralInvoiceValidator._local(node.tag)
                if node.text and node.text.strip() and name not in values:
                    values[name] = node.text.strip()
            rate_raw = values.get("TaxRate") or values.get("tipo_iva") or "0"
            rate = Money.parse(rate_raw)
            if rate > 1:
                rate = rate / Money.parse("100")
            records.append(
                {
                    "fecha": values.get("IssueDate") or values.get("fecha") or "",
                    "serie": values.get("InvoiceSeriesCode") or values.get("serie") or "",
                    "numero": values.get("InvoiceNumber") or values.get("numero") or "",
                    "base_eur": values.get("TotalAmount")
                    or values.get("TaxableBase")
                    or values.get("base_eur")
                    or "",
                    "tipo_iva": f"{rate:.2f}",
                    "cuota_eur": values.get("TaxAmount") or values.get("cuota_eur") or "",
                    "rectificativa": (values.get("InvoiceClass") or "").upper() in {"OR", "OC"},
                }
            )
        # TaxableBase/TotalAmount and TaxAmount/TotalAmount collide on TotalAmount.
        # Prefer the first TotalAmount under TaxableBase when present.
        refined: list[dict[str, Any]] = []
        for invoice, record in zip(invoices, records, strict=False):
            taxable = None
            tax_amount = None
            for node in invoice.iter():
                name = StructuralInvoiceValidator._local(node.tag)
                if name == "TaxableBase":
                    for child in node.iter():
                        if StructuralInvoiceValidator._local(child.tag) == "TotalAmount" and child.text:
                            taxable = child.text.strip()
                if name == "TaxAmount":
                    for child in node.iter():
                        if StructuralInvoiceValidator._local(child.tag) == "TotalAmount" and child.text:
                            tax_amount = child.text.strip()
            if taxable:
                record["base_eur"] = taxable
            if tax_amount:
                record["cuota_eur"] = tax_amount
            refined.append(record)
        return refined

    @staticmethod
    def validate_payload(payload: dict[str, Any]) -> dict[str, Any]:
        errors: list[str] = []
        if not isinstance(payload, dict):
            return {
                "ok": False,
                "errors": ["la carga debe ser un objeto JSON"],
                "disclaimer": StructuralInvoiceValidator.DISCLAIMER,
            }
        records = payload.get("records")
        xml_text = payload.get("xml")
        if xml_text:
            try:
                records = StructuralInvoiceValidator.records_from_xml(str(xml_text))
            except ET.ParseError:
                errors.append("el XML de factura no es válido")
                records = []
        if not isinstance(records, list) or not records:
            errors.append("faltan records")
        else:
            for record in records:
                errors.extend(StructuralInvoiceValidator.validate_record(record))
            errors.extend(StructuralInvoiceValidator.validate_series(records))
        return {
            "ok": not errors,
            "errors": errors,
            "disclaimer": StructuralInvoiceValidator.DISCLAIMER,
            "certified_issuance": False,
            "rrsif_submission": False,
        }
