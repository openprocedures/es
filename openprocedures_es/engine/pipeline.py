"""Orquestación Draft-Only de la Fase 1."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from airlock.sanitizer import AirlockSanitizer
from airlock.scope import ScopeGuard
from airlock.workspace import ClientWorkspace
from jsonschema import Draft7Validator

from openprocedures_es.engine.audit_record import Phase1Audit
from openprocedures_es.engine.bank import BankReconciler
from openprocedures_es.engine.books import LedgerBooks
from openprocedures_es.engine.classify import ExpenseClassifier
from openprocedures_es.engine.consistency import ConsistencyChecks
from openprocedures_es.engine.ingest import InvoiceIngest
from openprocedures_es.engine.models import Phase1Models
from openprocedures_es.engine.money import Money
from openprocedures_es.engine.reta import AutonomoSlSimulator, RetaProjector
from openprocedures_es.engine.rules import RulesCatalog
from openprocedures_es.engine.verifactu import StructuralInvoiceValidator
from openprocedures_es.engine.workspace_alias import AliasWorkspace

REVIEW_CHECKLIST = [
    "Confirmar que el alias de cliente y el periodo son los correctos.",
    "Revisar gastos yellow (vehículo, vivienda, comidas, atenciones) antes de deducirlos.",
    "Comprobar que no quedan NIF, IBAN, correos ni teléfonos en los borradores.",
    "No presentar ningún modelo desde esta herramienta; la Sede Electrónica queda fuera.",
    "Contrastar casillas con las instrucciones vigentes de la AEAT antes de transcribir.",
]


class Phase1Pipeline:
    """Ejecuta alcance, ingestión, cálculo y auditoría. Nunca presenta trámites."""

    @staticmethod
    def validate_context(repo_root: Path, context: dict[str, Any]) -> None:
        schema = json.loads((Path(repo_root) / "schemas" / "business_context.schema.json").read_text(encoding="utf-8"))
        validator = Draft7Validator(schema)
        errors = sorted(validator.iter_errors(context), key=lambda err: list(err.path))
        if errors:
            raise ValueError(errors[0].message)

    @staticmethod
    def run(
        repo_root: Path,
        client_alias: str,
        context: dict[str, Any],
        issued_rows: list[dict[str, Any]],
        received_rows: list[dict[str, Any]],
        salt: str,
        output_dir: Path | None = None,
        bank_rows: list[dict[str, str]] | None = None,
    ) -> dict[str, Any]:
        repo_root = Path(repo_root)
        Phase1Pipeline.validate_context(repo_root, context)
        rejection = ScopeGuard.evaluate(context, repo_root=repo_root)
        if rejection:
            return rejection

        issued_pack = InvoiceIngest.prepare(issued_rows, salt, "emitidas")
        received_pack = InvoiceIngest.prepare(received_rows, salt, "recibidas")
        if issued_pack["duplicate_blocked"] or received_pack["duplicate_blocked"]:
            return {
                "ok": False,
                "code": "DUPLICATE_INVOICE",
                "status": "REJECTED",
                "draft_only": True,
                "message": "Se detectó una factura duplicada exacta. La deduplicación bloquea el cálculo.",
                "duplicates": issued_pack["duplicates"] + received_pack["duplicates"],
                "hint": "Elimina el duplicado del libro antes de volver a calcular.",
            }

        issued = issued_pack["records"]
        received = received_pack["records"]
        year = int(context.get("fiscal_year") or 2026)
        period = str(context.get("period") or "1T")
        classified = [
            ExpenseClassifier.classify(record, repo_root) | {"composite_key": record.get("composite_key")}
            for record in received
        ]
        modelo_303 = Phase1Models.modelo_303(issued, received, year, period, repo_root)
        modelo_130 = Phase1Models.modelo_130(issued, received, context, year, period, repo_root)
        modelo_111 = Phase1Models.modelo_111(received, year, period, repo_root)
        modelo_115 = Phase1Models.modelo_115(received, year, period, repo_root)
        modelo_347 = Phase1Models.modelo_347(issued, received, year, repo_root)
        modelo_349 = Phase1Models.modelo_349(issued, received, context, year, period, repo_root)
        modelo_036 = Phase1Models.modelo_036(context, repo_root)
        verifactu = StructuralInvoiceValidator.validate_payload({"records": issued})
        bundle: dict[str, Any] = {
            "modelo_303": modelo_303,
            "modelo_130": modelo_130,
            "modelo_111": modelo_111,
            "modelo_115": modelo_115,
            "modelo_347": modelo_347,
            "modelo_349": modelo_349,
        }
        issued_quarter = Money.parse("0")
        for record in issued:
            fecha = str(record.get("fecha") or "")
            if Phase1Models._in_period(fecha, year, period):
                issued_quarter += Money.parse(record.get("base_eur"))
        bundle["issued_quarter_bases"] = str(issued_quarter)
        findings = ConsistencyChecks.run(bundle)
        risk = "green"
        if modelo_349.get("alerts") or modelo_130.get("yellow_expenses") or any(
            item["risk_level"] == "yellow" for item in classified
        ):
            risk = "yellow"
        if modelo_349.get("status") == "blocked":
            risk = "red"

        citations = RulesCatalog.citations(repo_root)
        rules_version = RulesCatalog.version(repo_root)
        output = {
            "ok": True,
            "draft_only": True,
            "banner": Phase1Audit.BANNER,
            "client_alias": client_alias,
            "period": period,
            "fiscal_year": year,
            "verification_status": "unverified",
            "rules_version": rules_version,
            "modelo_036": modelo_036,
            "modelo_303": modelo_303,
            "modelo_130": modelo_130,
            "modelo_111": modelo_111,
            "modelo_115": modelo_115,
            "modelo_347": modelo_347,
            "modelo_349": modelo_349,
            "expense_classification": classified,
            "verifactu_structural": verifactu,
            "consistency": findings,
            "duplicates_detected": [],
            "review_checklist": REVIEW_CHECKLIST,
            "reta_projection": RetaProjector.project(
                (context.get("ytd_aggregates") or {}).get("monthly_net_eur") or "1500.00",
                repo_root,
                year if year == 2026 else 2026,
            ),
            "autonomo_vs_sl": AutonomoSlSimulator.compare(
                (context.get("ytd_aggregates") or {}).get("income_eur") or "0",
                repo_root,
            ),
            "bank_reconciliation": (
                BankReconciler.reconcile(bank_rows, issued + received, salt) if bank_rows else None
            ),
        }
        sanitized_output = AirlockSanitizer.sanitize_json(output, salt)
        if AirlockSanitizer.contains_raw_pattern(json.dumps(sanitized_output, ensure_ascii=False)):
            raise RuntimeError("el airlock no eliminó patrones de datos personales de la salida")

        audit = Phase1Audit.build(
            repo_root=repo_root,
            client_alias=client_alias,
            procedure="phase1_bundle",
            anonymized_input={"context": context, "issued": issued, "received": received},
            output_without_audit=sanitized_output,
            rules_version=rules_version,
            verification_status="unverified",
            citations=citations,
            risk_level=risk,
            checklist=REVIEW_CHECKLIST,
        )
        schema = json.loads((repo_root / "schemas" / "audit_record.schema.json").read_text(encoding="utf-8"))
        Draft7Validator(schema).validate(audit)

        target = Path(output_dir) if output_dir else AliasWorkspace.client_dir(repo_root, client_alias, create=True)
        target.mkdir(parents=True, exist_ok=True)
        AliasWorkspace.refuse_cross_client(client_alias, target, repo_root)
        books_dir = target / "libros"
        LedgerBooks.write_csv(books_dir / "emitidas.csv", issued)
        LedgerBooks.write_csv(books_dir / "recibidas.csv", received)
        LedgerBooks.write_xlsx(books_dir / "emitidas.xlsx", issued)
        LedgerBooks.write_xlsx(books_dir / "recibidas.xlsx", received)
        ClientWorkspace.write_text(
            target,
            "drafts/phase1_bundle.json",
            json.dumps(sanitized_output, indent=2, ensure_ascii=False) + "\n",
        )
        ClientWorkspace.write_text(
            target,
            "audit_record.json",
            json.dumps(audit, indent=2, ensure_ascii=False) + "\n",
        )
        ClientWorkspace.write_text(
            target,
            "resumen_casillas.md",
            Phase1Pipeline.render_markdown(sanitized_output, audit),
        )
        return {
            "ok": True,
            "draft_only": True,
            "banner": Phase1Audit.BANNER,
            "client_directory": str(target),
            "audit_record": audit,
            "output": sanitized_output,
        }

    @staticmethod
    def render_markdown(output: dict[str, Any], audit: dict[str, Any]) -> str:
        lines = [
            "# DRAFT — PENDING HUMAN REVIEW",
            "",
            "draft_only: true",
            f"rules_version: {audit['rules_version']}",
            f"verification_status: {audit['verification_status']}",
            "",
            "## Modelo 303",
        ]
        for box, value in ((output.get("modelo_303") or {}).get("boxes") or {}).items():
            lines.append(f"- Casilla {box}: {value}")
        lines.append("")
        lines.append("## Modelo 130")
        for box, value in ((output.get("modelo_130") or {}).get("boxes") or {}).items():
            lines.append(f"- Casilla {box}: {value}")
        lines.append("")
        lines.append("## Modelo 111")
        for box, value in ((output.get("modelo_111") or {}).get("boxes") or {}).items():
            lines.append(f"- Casilla {box}: {value}")
        lines.append("")
        lines.append("## Modelo 115")
        for box, value in ((output.get("modelo_115") or {}).get("boxes") or {}).items():
            lines.append(f"- Casilla {box}: {value}")
        lines.append("")
        lines.append("## Modelo 347")
        modelo_347 = output.get("modelo_347") or {}
        lines.append(f"- Umbral: {modelo_347.get('threshold_eur', '')}")
        for item in modelo_347.get("counterparties") or []:
            lines.append(
                f"- Contraparte {item.get('counterparty_hash')}: {item.get('importe_eur')}"
            )
        lines.append("")
        lines.append("## Modelo 349")
        modelo_349 = output.get("modelo_349") or {}
        lines.append(f"- Estado: {modelo_349.get('status', '')}")
        for item in modelo_349.get("lines") or []:
            lines.append(
                f"- Clave {item.get('clave')} / {item.get('counterparty_hash')}: {item.get('base_eur')}"
            )
        lines.append("")
        lines.append("## Modelo 036")
        modelo_036 = output.get("modelo_036") or {}
        lines.append(f"- verification_status: {modelo_036.get('verification_status', 'unverified')}")
        for item in modelo_036.get("obligations") or []:
            lines.append(f"- Obligación: {item}")
        lines.append("")
        lines.append("## Lista de revisión humana")
        for item in output.get("review_checklist") or []:
            lines.append(f"- {item}")
        lines.append("")
        return "\n".join(lines) + "\n"
