"""Registro de auditoría de la Fase 1."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

from airlock.audit import AuditTrail


class Phase1Audit:
    """Construye audit_record.json sin PII ni sal."""

    BANNER = "DRAFT — PENDING HUMAN REVIEW"

    @staticmethod
    def git_commit(repo_root: Path) -> str:
        try:
            result = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=str(repo_root),
                check=False,
                capture_output=True,
                text=True,
            )
        except OSError:
            return "unknown"
        value = (result.stdout or "").strip()
        return value or "unknown"

    @staticmethod
    def build(
        repo_root: Path,
        client_alias: str,
        procedure: str,
        anonymized_input: Any,
        output_without_audit: Any,
        rules_version: str,
        verification_status: str,
        citations: list[str],
        risk_level: str,
        checklist: list[str],
    ) -> dict[str, Any]:
        return {
            "rules_version": rules_version,
            "git_commit": Phase1Audit.git_commit(repo_root),
            "timestamp_utc": AuditTrail.utc_timestamp(),
            "client_alias": client_alias,
            "procedure": procedure,
            "verification_status": verification_status,
            "input_hash": AuditTrail.sha256_hex(anonymized_input),
            "output_hash": AuditTrail.sha256_hex(output_without_audit),
            "rule_citations": citations,
            "risk_level": risk_level,
            "review_checklist": checklist,
            "human_reviewer_signoff": {
                "reviewer_alias": None,
                "signed_at_utc": None,
                "decision": None,
                "notes": None,
            },
            "draft_only": True,
            "banner": Phase1Audit.BANNER,
        }
