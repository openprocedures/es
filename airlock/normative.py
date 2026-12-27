"""Normative freshness checks. Unverified metadata always halts calculations."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class NormativeGuard:
    """Read manifest normative status and emit structured halt warnings."""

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
                reasons.append(f"{field} is unverified")
        if status.get("liability_backed") is not False:
            reasons.append("liability_backed must remain false until a verified insured oracle exists")
        if procedure_status in {"scaffold", "placeholder"}:
            reasons.append(f"procedure status is {procedure_status}")
        halted = bool(reasons)
        return {
            "ok": not halted,
            "halted": halted,
            "code": "NORMATIVE_UNVERIFIED" if halted else "NORMATIVE_OK",
            "reasons": reasons,
            "liability_backed": False,
            "message": (
                "Normative metadata is unverified or the procedure is scaffold-only. "
                "Calculations are halted. Only an explicitly unverified local draft may be assembled."
                if halted
                else "Normative metadata is inside a verified window."
            ),
        }
