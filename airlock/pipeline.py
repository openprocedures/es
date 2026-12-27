"""Flujo central Draft-Only: airlock, aislamiento, validación de esquemas y auditoría."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft7Validator

from airlock.audit import AuditTrail
from airlock.normative import NormativeGuard
from airlock.sanitizer import AirlockSanitizer
from airlock.workspace import ClientWorkspace


class DraftPipeline:
    """Monta un borrador local no verificado. Nunca presenta trámites."""

    PLACEHOLDER_IDS = {
        "es.foral.ticketbai",
        "es.tgss.siltra",
        "es.mercantil.200",
        "es.finques.lph-cccat",
    }

    @staticmethod
    def load_json(path: Path) -> Any:
        with path.open(encoding="utf-8") as handle:
            return json.load(handle)

    @staticmethod
    def load_rules(procedure_dir: Path) -> dict[str, Any]:
        rules_path = procedure_dir / "rules.yaml"
        with rules_path.open(encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
        if not isinstance(data, dict):
            raise ValueError("rules.yaml debe contener un mapa")
        return data

    @staticmethod
    def procedure_dir(repo_root: Path, procedure_id: str) -> Path:
        manifest = NormativeGuard.load_manifest(repo_root)
        for entry in manifest.get("capabilities", {}).get("local_oss_procedures", []):
            if entry.get("id") == procedure_id:
                return Path(repo_root) / entry["path"]
        for entry in manifest.get("capabilities", {}).get("placeholder_procedures", []):
            if entry.get("id") == procedure_id:
                return Path(repo_root) / entry["path"]
        raise FileNotFoundError(f"identificador de procedimiento desconocido: {procedure_id}")

    @staticmethod
    def validate_schema(instance: Any, schema: dict[str, Any]) -> None:
        validator = Draft7Validator(schema)
        errors = sorted(validator.iter_errors(instance), key=lambda err: list(err.path))
        if errors:
            messages = "; ".join(error.message for error in errors)
            raise ValueError(f"falló la validación del esquema: {messages}")

    @staticmethod
    def refuse_submission(action: str) -> dict[str, Any]:
        return {
            "ok": False,
            "code": "DRAFT_ONLY",
            "action": action,
            "message": (
                "Este repositorio no puede presentar trámites ni realizar acciones "
                "irreversibles ante ninguna administración pública."
            ),
        }

    @staticmethod
    def run(
        repo_root: Path,
        procedure_id: str,
        identifier: str,
        raw_input: dict[str, Any],
        salt: str | None = None,
    ) -> dict[str, Any]:
        repo_root = Path(repo_root)
        manifest = NormativeGuard.load_manifest(repo_root)
        if manifest.get("repository", {}).get("execution_mode") != "DRAFT_ONLY":
            raise RuntimeError("execution_mode del manifiesto debe ser DRAFT_ONLY")

        local_salt = salt if salt is not None else ClientWorkspace.load_salt(repo_root)
        procedure_path = DraftPipeline.procedure_dir(repo_root, procedure_id)
        rules = DraftPipeline.load_rules(procedure_path)
        status = str(rules.get("status", "scaffold"))

        if procedure_id in DraftPipeline.PLACEHOLDER_IDS or status == "placeholder":
            return {
                "ok": False,
                "code": "PLACEHOLDER_NOT_IMPLEMENTED",
                "procedure_id": procedure_id,
                "status": "placeholder",
                "message": "Este procedimiento es un marcador de fase posterior y no está implementado.",
            }

        freshness = NormativeGuard.check(manifest, procedure_status=status)
        sanitized_input = AirlockSanitizer.sanitize_json(raw_input, local_salt)
        if AirlockSanitizer.contains_raw_pattern(AuditTrail.canonical_dumps(sanitized_input)):
            raise RuntimeError("el airlock no eliminó los patrones configurados de datos personales")

        client_directory = ClientWorkspace.client_dir(
            identifier, local_salt, repo_root=repo_root, create=True
        )
        ClientWorkspace.write_text(
            client_directory,
            "business_context.json",
            json.dumps(
                {
                    "client_workspace": client_directory.name,
                    "procedure_id": procedure_id,
                    "anonymized": True,
                },
                indent=2,
                ensure_ascii=False,
            )
            + "\n",
        )

        input_schema = DraftPipeline.load_json(procedure_path / "input.schema.json")
        output_schema = DraftPipeline.load_json(procedure_path / "output.schema.json")
        DraftPipeline.validate_schema(sanitized_input, input_schema)

        checklist = list(rules.get("human_review_checklist") or [])
        draft_body = {
            "procedure_id": procedure_id,
            "status": "scaffold",
            "execution_mode": "DRAFT_ONLY",
            "calculation_performed": False,
            "normative_verified": False,
            "liability_backed": False,
            "warning": freshness,
            "draft": {
                "kind": "scaffold_assembly",
                "anonymized_input": sanitized_input,
                "notes": (
                    "Solo borrador de andamiaje. No se realizó ningún cálculo fiscal, "
                    "laboral, societario ni de comunidades. Un profesional debe revisar "
                    "este fichero antes de cualquier uso oficial."
                ),
            },
        }
        audit = AuditTrail.build_block(
            anonymized_input=sanitized_input,
            draft_without_audit=draft_body,
            rules_version=str(rules.get("rules_version", "scaffold-unverified")),
            human_review_checklist=checklist,
        )
        output = dict(draft_body)
        output["audit"] = audit
        DraftPipeline.validate_schema(output, output_schema)

        draft_name = f"drafts/{procedure_id.replace('.', '_')}.json"
        ClientWorkspace.write_text(
            client_directory,
            draft_name,
            json.dumps(output, indent=2, ensure_ascii=False) + "\n",
        )
        AuditTrail.append_event(
            client_directory,
            {
                "event": "draft_assembled",
                "procedure_id": procedure_id,
                "client_workspace": client_directory.name,
                "input_hash": audit["input_hash"],
                "output_hash": audit["output_hash"],
                "rules_version": audit["rules_version"],
                "verification_timestamp": audit["verification_timestamp"],
                "execution_mode": "DRAFT_ONLY",
            },
            salt=local_salt,
        )
        return {
            "ok": True,
            "client_directory": str(client_directory),
            "draft_path": str(ClientWorkspace.confine(client_directory, draft_name)),
            "output": output,
            "normative": freshness,
        }
