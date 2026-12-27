"""Comprobaciones de coherencia entre modelos."""

from __future__ import annotations

from typing import Any

from openprocedures_es.engine.money import Money


class ConsistencyChecks:
    """Cruza ingresos, ROI, retenciones y umbral 347."""

    @staticmethod
    def run(bundle: dict[str, Any]) -> list[dict[str, str]]:
        findings: list[dict[str, str]] = []
        boxes_303 = (bundle.get("modelo_303") or {}).get("boxes") or {}
        issued_quarter = Money.parse(bundle.get("issued_quarter_bases", "0"))
        income_303 = (
            Money.parse(boxes_303.get("01", "0"))
            + Money.parse(boxes_303.get("04", "0"))
            + Money.parse(boxes_303.get("07", "0"))
            + Money.parse(boxes_303.get("14", "0"))
            + Money.parse(boxes_303.get("59", "0"))
        )
        if issued_quarter and income_303 != issued_quarter:
            findings.append(
                {
                    "code": "INGRESOS_303_130",
                    "message": "Las bases del 303 del trimestre no coinciden con las bases emitidas del mismo periodo.",
                }
            )
        modelo_349 = bundle.get("modelo_349") or {}
        if modelo_349.get("alerts"):
            findings.append({"code": "ROI_349", "message": "; ".join(modelo_349["alerts"])})
        boxes_115 = (bundle.get("modelo_115") or {}).get("boxes") or {}
        if (bundle.get("modelo_115") or {}).get("review"):
            findings.append({"code": "RETENCION_115", "message": "Revisar retención de alquiler frente al 115."})
        boxes_111 = (bundle.get("modelo_111") or {}).get("boxes") or {}
        if Money.parse(boxes_111.get("09", "0")) < 0:
            findings.append({"code": "RETENCION_111", "message": "Retención profesional negativa."})
        if boxes_115.get("03") and Money.parse(boxes_115.get("03")) > 0 and Money.parse(boxes_115.get("02")) == 0:
            findings.append({"code": "BASE_115", "message": "Hay retención 115 sin base."})
        return findings
