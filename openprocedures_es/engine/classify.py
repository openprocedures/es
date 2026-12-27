"""Clasificación determinista de gastos. Las zonas grises quedan en yellow."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from openprocedures_es.engine.rules import RulesCatalog


class ExpenseClassifier:
    """Marca gastos green, red o yellow sin adivinar porcentajes."""

    @staticmethod
    def classify(record: dict[str, Any], repo_root: Path) -> dict[str, Any]:
        rules = RulesCatalog.load_file(repo_root, "expenses.yaml")
        category = str(record.get("categoria") or "").strip().lower()
        if category in set(rules.get("green_if_category") or []):
            level = "green"
            deductible = True
        elif category in set(rules.get("red_if_category") or []):
            level = "red"
            deductible = False
        elif category in set(rules.get("yellow_if_category") or []):
            level = "yellow"
            deductible = False
        else:
            level = "yellow"
            deductible = False
        return {
            "categoria": category,
            "risk_level": level,
            "auto_deductible": deductible,
            "requires_human_review": level != "green",
            "verification_status": rules.get("verification_status", "unverified"),
        }
