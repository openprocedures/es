"""Alta rápida de Fase 1 a partir de preguntas cerradas, sin datos personales."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from airlock.client_alias import ClientAlias
from airlock.errors import ErrorEnvelope
from airlock.scope import ScopeGuard
from jsonschema import Draft7Validator

from openprocedures_es.engine.models import Phase1Models
from openprocedures_es.engine.rules import RulesCatalog


class Phase1Onboarding:
    """Convierte ocho respuestas cerradas en un business_context de Fase 1."""

    REQUIRED_ANSWERS = (
        "jurisdiction_common",
        "entity_autonomo",
        "vat_general",
        "estimation_simplified",
        "no_employees",
        "roi_intracommunity",
        "pays_urban_rent_withholding",
        "pays_professional_withholding",
    )

    @staticmethod
    def questions(repo_root: Path) -> list[dict[str, Any]]:
        rules = RulesCatalog.load_file(repo_root, "modelo_036.yaml")
        return list(rules.get("onboarding_questions") or [])

    @staticmethod
    def build_context(answers: dict[str, Any], repo_root: Path) -> dict[str, Any]:
        missing = [key for key in Phase1Onboarding.REQUIRED_ANSWERS if key not in answers]
        if missing:
            raise ValueError("faltan respuestas de alta: " + ", ".join(missing))
        alias = str(answers.get("client_alias") or "client_001")
        ClientAlias.validate(alias)
        context = {
            "schema_version": "1.0.0",
            "client_alias": alias,
            "jurisdiction": "ES-COMMON" if answers.get("jurisdiction_common") else "ES-CANARIAS",
            "entity_type": "autonomo" if answers.get("entity_autonomo") else "sl",
            "vat_regime": "general" if answers.get("vat_general") else "recargo_equivalencia",
            "irpf_estimation": (
                "directa_simplificada" if answers.get("estimation_simplified") else "objetiva"
            ),
            "roi_intracommunity": bool(answers.get("roi_intracommunity")),
            "prorrata": bool(answers.get("prorrata", False)),
            "recargo_equivalencia": not bool(answers.get("vat_general")),
            "has_employees": not bool(answers.get("no_employees")),
            "oss_ioss": bool(answers.get("oss_ioss", False)),
            "iae_cnae": {
                "iae": str(answers.get("iae") or "sin_iae"),
                "cnae": str(answers.get("cnae") or "sin_cnae"),
            },
            "ytd_aggregates": {
                "income_eur": str(answers.get("income_eur") or "0.00"),
                "expense_eur": str(answers.get("expense_eur") or "0.00"),
                "withholding_supported_eur": str(answers.get("withholding_supported_eur") or "0.00"),
                "prior_130_payments_eur": str(answers.get("prior_130_payments_eur") or "0.00"),
                "prior_year_net_eur": str(answers.get("prior_year_net_eur") or "0.00"),
                "monthly_net_eur": str(answers.get("monthly_net_eur") or "0.00"),
            },
            "fiscal_year": int(answers.get("fiscal_year") or 2026),
            "period": str(answers.get("period") or "1T"),
            "pays_professional_withholding": bool(answers.get("pays_professional_withholding")),
            "pays_urban_rent_withholding": bool(answers.get("pays_urban_rent_withholding")),
        }
        schema_path = Path(repo_root) / "schemas" / "business_context.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft7Validator(schema).validate(context)
        return context

    @staticmethod
    def run(answers: dict[str, Any], repo_root: Path) -> dict[str, Any]:
        context = Phase1Onboarding.build_context(answers, repo_root)
        rejection = ScopeGuard.evaluate(context, repo_root=repo_root)
        modelo_036 = Phase1Models.modelo_036(context, repo_root)
        payload = {
            "ok": rejection is None,
            "draft_only": True,
            "banner": "DRAFT — PENDING HUMAN REVIEW",
            "questions": Phase1Onboarding.questions(repo_root),
            "business_context": context,
            "modelo_036": modelo_036,
            "verification_status": "unverified",
            "hint": (
                "Las casillas 510, 701, 721, 702 y 722 del subconjunto de Fase 1 están citadas. "
                "El impreso 036 completo sigue unverified. "
                "El alta censal se presenta fuera de esta herramienta."
            ),
        }
        if rejection is not None:
            payload.update(rejection)
            payload["business_context"] = context
            payload["modelo_036"] = modelo_036
        return payload

    @staticmethod
    def missing_answers_error(missing: list[str]) -> dict[str, Any]:
        return ErrorEnvelope.build(
            code="ONBOARDING_INCOMPLETE",
            field=missing[0] if missing else "answers",
            message="Faltan respuestas cerradas del alta.",
            hint="Completa las ocho preguntas de rules/2026-2027/modelo_036.yaml.",
        )
