"""Comprobaciones de frescura normativa. Los metadatos no verificados detienen siempre los cálculos."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class NormativeGuard:
    """Lee el estado normativo del manifiesto y emite avisos estructurados de parada."""

    UNVERIFIED_MARKERS = {None, "", "unverified", "UNVERIFIED"}

    @staticmethod
    def load_manifest(repo_root: Path) -> dict[str, Any]:
        path = Path(repo_root) / "manifest.json"
        with path.open(encoding="utf-8") as handle:
            return json.load(handle)

    @staticmethod
    def field_unverified(value: Any) -> bool:
        if value in NormativeGuard.UNVERIFIED_MARKERS:
            return True
        if isinstance(value, str) and value.strip().lower() == "unverified":
            return True
        return False

    @staticmethod
    def check(manifest: dict[str, Any], procedure_status: str | None = None) -> dict[str, Any]:
        status = manifest.get("normative_status") or {}
        reasons: list[str] = []
        for field in (
            "last_verified_boe_id",
            "normative_version",
            "effective_from",
            "effective_to",
            "last_verified_date",
        ):
            if NormativeGuard.field_unverified(status.get(field)):
                reasons.append(f"{field} no está verificado")
        if status.get("liability_backed") is not False:
            reasons.append("liability_backed debe permanecer en false hasta que exista un oráculo asegurado verificado")
        if procedure_status in {"scaffold", "placeholder"}:
            reasons.append(f"el estado del procedimiento es {procedure_status}")
        halted = bool(reasons)
        return {
            "ok": not halted,
            "halted": halted,
            "code": "NORMATIVE_UNVERIFIED" if halted else "NORMATIVE_OK",
            "reasons": reasons,
            "liability_backed": False,
            "message": (
                "Los metadatos normativos no están verificados o el procedimiento es solo andamiaje. "
                "Los cálculos se detienen. Solo puede montarse un borrador local explícitamente no verificado."
                if halted
                else "Los metadatos normativos están dentro de una ventana verificada."
            ),
        }
