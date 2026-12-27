"""Audit trail builder and per-client JSONL writer."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from airlock.workspace import ClientWorkspace


class AuditTrail:
    """Build traceability blocks and append client audit events."""

    REQUIRED_FIELDS = (
        "input_hash",
        "rules_version",
        "output_hash",
        "verification_timestamp",
        "human_review_checklist",
    )

    @staticmethod
    def canonical_dumps(payload: Any) -> str:
        return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

    @staticmethod
    def sha256_hex(payload: Any) -> str:
        if isinstance(payload, (bytes, bytearray)):
            material = bytes(payload)
        elif isinstance(payload, str):
            material = payload.encode("utf-8")
        else:
            material = AuditTrail.canonical_dumps(payload).encode("utf-8")
        return hashlib.sha256(material).hexdigest()

    @staticmethod
    def utc_timestamp() -> str:
        return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

    @staticmethod
    def build_block(
        anonymized_input: Any,
        draft_without_audit: Any,
        rules_version: str,
        human_review_checklist: list[str],
        verification_timestamp: str | None = None,
    ) -> dict[str, Any]:
        if not 3 <= len(human_review_checklist) <= 5:
            raise ValueError("human_review_checklist must contain 3 to 5 points")
        block = {
            "input_hash": AuditTrail.sha256_hex(anonymized_input),
            "rules_version": rules_version,
            "output_hash": AuditTrail.sha256_hex(draft_without_audit),
            "verification_timestamp": verification_timestamp or AuditTrail.utc_timestamp(),
            "human_review_checklist": list(human_review_checklist),
        }
        AuditTrail.validate_block(block)
        return block

    @staticmethod
    def validate_block(block: dict[str, Any]) -> None:
        missing = [field for field in AuditTrail.REQUIRED_FIELDS if field not in block]
        if missing:
            raise ValueError(f"audit block missing fields: {', '.join(missing)}")
        checklist = block["human_review_checklist"]
        if not isinstance(checklist, list) or not 3 <= len(checklist) <= 5:
            raise ValueError("human_review_checklist must contain 3 to 5 points")
        if any(not isinstance(item, str) or not item.strip() for item in checklist):
            raise ValueError("human_review_checklist items must be non-empty strings")

    @staticmethod
    def append_event(
        client_directory: Path,
        event: dict[str, Any],
        salt: str | None = None,
    ) -> Path:
        serialized = AuditTrail.canonical_dumps(event)
        if salt and salt in serialized:
            raise ValueError("refusing to write the local salt into the audit log")
        log_path = ClientWorkspace.confine(client_directory, "audit_log.jsonl")
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8") as handle:
            handle.write(serialized + "\n")
        return log_path
