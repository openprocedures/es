"""Validador estructural previo de factura. No es emisión certificada ni RRSIF."""

from __future__ import annotations

from typing import Any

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
    def validate_payload(payload: dict[str, Any]) -> dict[str, Any]:
        errors: list[str] = []
        if not isinstance(payload, dict):
            return {"ok": False, "errors": ["la carga debe ser un objeto JSON"], "disclaimer": StructuralInvoiceValidator.DISCLAIMER}
        records = payload.get("records")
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
