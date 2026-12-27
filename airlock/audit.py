"""Constructor del rastro de auditoría y escritor JSONL por cliente."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from airlock.workspace import ClientWorkspace


class AuditTrail:
    """Construye bloques de trazabilidad y añade eventos de auditoría del cliente."""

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
            raise ValueError("human_review_checklist debe contener de 3 a 5 puntos")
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
            raise ValueError(f"faltan campos en el bloque de auditoría: {', '.join(missing)}")
        checklist = block["human_review_checklist"]
        if not isinstance(checklist, list) or not 3 <= len(checklist) <= 5:
            raise ValueError("human_review_checklist debe contener de 3 a 5 puntos")
        if any(not isinstance(item, str) or not item.strip() for item in checklist):
            raise ValueError("los elementos de human_review_checklist deben ser cadenas no vacías")

    @staticmethod
    def append_event(
        client_directory: Path,
        event: dict[str, Any],
        salt: str | None = None,
    ) -> Path:
        serialized = AuditTrail.canonical_dumps(event)
        if salt and salt in serialized:
            raise ValueError("se rechaza escribir la sal local en el registro de auditoría")
        log_path = ClientWorkspace.confine(client_directory, "audit_log.jsonl")
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8") as handle:
            handle.write(serialized + "\n")
        return log_path
