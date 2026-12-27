"""Proyección orientativa de tramos RETA 2026."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from openprocedures_es.engine.money import Money
from openprocedures_es.engine.rules import RulesCatalog


class RetaProjector:
    """Sitúa un rendimiento neto mensual en la tabla RETA citada."""

    @staticmethod
    def _matches(net: Any, bracket: dict[str, Any]) -> bool:
        value = Money.parse(net)
        minimum = bracket.get("net_min")
        maximum = bracket.get("net_max")
        exclusive_max = bool(bracket.get("exclusive_max"))
        if minimum is None:
            return maximum is not None and value <= Money.parse(maximum)
        min_value = Money.parse(minimum)
        general_first = bracket.get("table") == "general" and int(bracket.get("tramo") or 0) == 1
        if general_first:
            if value < min_value:
                return False
        elif value <= min_value:
            return False
        if maximum is None:
            return True
        max_value = Money.parse(maximum)
        if exclusive_max:
            return value < max_value
        return value <= max_value

    @staticmethod
    def project(monthly_net: Any, repo_root: Path, year: int = 2026) -> dict[str, Any]:
        rules = RulesCatalog.load_file(repo_root, "reta_2026.yaml")
        if year != 2026:
            pending = rules.get("reta_2027") or {}
            return {
                "year": year,
                "verification_status": "unverified",
                "message": "No hay tabla RETA 2027 verificada en este repositorio.",
                "citations": [item.get("source") for item in pending.get("citations") or []],
                "known": pending.get("known") or {},
                "draft_only": True,
            }
        chosen = None
        for bracket in rules.get("brackets") or []:
            if RetaProjector._matches(monthly_net, bracket):
                chosen = bracket
                break
        if chosen is None:
            chosen = (rules.get("brackets") or [])[-1]
        base = Money.parse(chosen["base_min"])
        rates = rules.get("rates") or {}
        rate_sum = (
            Money.parse(rates.get("contingencias_comunes", "0"))
            + Money.parse(rates.get("contingencias_profesionales", "0"))
            + Money.parse(rates.get("mei", "0"))
            + Money.parse(rates.get("cese_actividad", "0"))
            + Money.parse(rates.get("formacion_profesional", "0"))
        )
        cuota = Money.mul(base, rate_sum)
        return {
            "year": 2026,
            "monthly_net_eur": Money.format(monthly_net),
            "table": chosen.get("table"),
            "tramo": chosen.get("tramo"),
            "base_min_eur": chosen.get("base_min"),
            "base_max_eur": chosen.get("base_max"),
            "cuota_min_orientativa_eur": Money.format(cuota),
            "verification_status": rules.get("verification_status"),
            "citations": [item.get("source") for item in rules.get("citations") or []],
            "draft_only": True,
        }


class AutonomoSlSimulator:
    """Comparación orientativa. El impuesto de sociedades está fuera de alcance."""

    @staticmethod
    def compare(annual_net: Any, repo_root: Path) -> dict[str, Any]:
        monthly = Money.parse(annual_net) / Money.parse("12")
        reta = RetaProjector.project(monthly, repo_root, 2026)
        return {
            "draft_only": True,
            "banner": "DRAFT — PENDING HUMAN REVIEW",
            "autonomo": {
                "annual_net_eur": Money.format(annual_net),
                "reta": reta,
                "note": "El IRPF anual (modelo 100) queda fuera de la Fase 1.",
            },
            "sl": {
                "in_scope": False,
                "note": "La SL y el Modelo 200 quedan fuera de la Fase 1. No se calcula impuesto de sociedades.",
            },
            "verification_status": "unverified",
        }
