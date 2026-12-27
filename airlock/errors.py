"""Sobre de errores estructurado, independiente del país."""

from __future__ import annotations

from typing import Any


class ErrorEnvelope:
    """Construye errores JSON con code, field, message y hint."""

    @staticmethod
    def build(
        code: str,
        message: str,
        hint: str,
        field: str | None = None,
        status: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "ok": False,
            "code": code,
            "field": field,
            "message": message,
            "hint": hint,
            "draft_only": True,
        }
        if status is not None:
            payload["status"] = status
        return payload

    @staticmethod
    def out_of_scope(rule_id: str, message: str) -> dict[str, Any]:
        return ErrorEnvelope.build(
            code="OUT_OF_SCOPE",
            field=rule_id,
            message=message,
            hint=(
                "Corrige el contexto de negocio o detén el cálculo. "
                "No emitas cifras fiscales parciales ni supuestas."
            ),
            status="OUT_OF_SCOPE",
        )
