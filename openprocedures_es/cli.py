"""CLI de la Fase 1: demo, alias --client y rechazo de identificadores fiscales."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from airlock.client_alias import ClientAlias
from airlock.pipeline import DraftPipeline
from airlock.salt import SaltStore
from airlock.workspace import ClientWorkspace

from openprocedures_es.engine.bank import BankReconciler
from openprocedures_es.engine.demo import Phase1Demo
from openprocedures_es.engine.ingest import InvoiceIngest
from openprocedures_es.engine.onboarding import Phase1Onboarding
from openprocedures_es.engine.pipeline import Phase1Pipeline
from openprocedures_es.engine.verifactu import StructuralInvoiceValidator


class Phase1Cli:
    """Punto de entrada con acciones estáticas."""

    @staticmethod
    def default_repo_root() -> Path:
        env = os.environ.get("OPENPROCEDURES_ES_ROOT", "").strip()
        if env:
            return Path(env)
        cwd = Path.cwd()
        if (cwd / "manifest.json").is_file() and (cwd / "data" / "synthetic").is_dir():
            return cwd
        return Path(__file__).resolve().parents[1]

    @staticmethod
    def build_parser() -> argparse.ArgumentParser:
        parser = argparse.ArgumentParser(
            description="OpenProcedures España, Fase 1 Draft-Only para autónomos de servicios."
        )
        parser.add_argument(
            "command",
            nargs="?",
            default="",
            help="demo, prepare, onboard o validate-invoice",
        )
        parser.add_argument("--client", help="Alias opaco, por ejemplo client_001")
        parser.add_argument("--identifier", help="Compatibilidad: se rechaza si parece NIF, NIE o CIF")
        parser.add_argument("--procedure", help="Identificador legado del andamiaje")
        parser.add_argument("--input", help="JSON de entrada legado o de factura")
        parser.add_argument("--context", help="Ruta a business_context.json")
        parser.add_argument("--issued", help="CSV o XLSX de facturas emitidas")
        parser.add_argument("--received", help="CSV o XLSX de facturas recibidas")
        parser.add_argument("--bank", help="CSV o XLSX bancario opcional para conciliación local")
        parser.add_argument("--answers", help="JSON de respuestas cerradas para el alta")
        parser.add_argument(
            "--repo-root",
            default=str(Phase1Cli.default_repo_root()),
            help="Raíz del repositorio",
        )
        parser.add_argument("--demo", action="store_true", help="Ejecuta la demostración sintética")
        return parser

    @staticmethod
    def _reject_cli_tax_id(value: str | None, field: str) -> None:
        if value and ClientAlias.looks_like_tax_id(value):
            raise SystemExit(
                json.dumps(
                    {
                        "ok": False,
                        "code": "CLIENT_ALIAS_REJECTED_TAX_ID",
                        "field": field,
                        "message": "Se rechazó un NIF, NIE o CIF en un argumento de la CLI.",
                        "hint": "Usa --client client_001. No pases identificadores fiscales.",
                        "draft_only": True,
                    },
                    ensure_ascii=False,
                )
            )

    @staticmethod
    def main(argv: list[str] | None = None) -> int:
        args = Phase1Cli.build_parser().parse_args(argv)
        repo_root = Path(args.repo_root)
        Phase1Cli._reject_cli_tax_id(args.client, "client")
        Phase1Cli._reject_cli_tax_id(args.identifier, "identifier")

        if args.demo or args.command == "demo":
            result = Phase1Demo.run(repo_root)
            json.dump(result, sys.stdout, indent=2, ensure_ascii=False)
            sys.stdout.write("\n")
            return 0 if result.get("ok") else 2

        if args.command == "validate-invoice":
            if not args.input:
                raise SystemExit("hace falta --input")
            source = Path(args.input)
            if source.suffix.lower() == ".xml":
                payload = {"xml": source.read_text(encoding="utf-8")}
            else:
                payload = json.loads(source.read_text(encoding="utf-8"))
            result = StructuralInvoiceValidator.validate_payload(payload)
            json.dump(result, sys.stdout, indent=2, ensure_ascii=False)
            sys.stdout.write("\n")
            return 0 if result.get("ok") else 2

        if args.command == "onboard":
            answers = json.loads(Path(args.answers).read_text(encoding="utf-8"))
            result = Phase1Onboarding.run(answers, repo_root)
            json.dump(result, sys.stdout, indent=2, ensure_ascii=False)
            sys.stdout.write("\n")
            if result.get("code") == "OUT_OF_SCOPE":
                return 3
            return 0 if result.get("ok") else 2

        if args.client or args.command == "prepare":
            alias = ClientAlias.validate(args.client or "")
            context = json.loads(Path(args.context).read_text(encoding="utf-8"))
            issued = InvoiceIngest.read_table(Path(args.issued))
            received = InvoiceIngest.read_table(Path(args.received))
            salt = SaltStore.load_or_create(demo=False, repo_root=repo_root)
            bank_rows = BankReconciler.read_table(Path(args.bank)) if args.bank else None
            result = Phase1Pipeline.run(
                repo_root=repo_root,
                client_alias=alias,
                context=context,
                issued_rows=issued,
                received_rows=received,
                salt=salt,
                bank_rows=bank_rows,
            )
            json.dump(result, sys.stdout, indent=2, ensure_ascii=False)
            sys.stdout.write("\n")
            if result.get("code") == "OUT_OF_SCOPE":
                return 3
            return 0 if result.get("ok") else 2

        if args.procedure and args.identifier and args.input:
            raw_input = json.loads(Path(args.input).read_text(encoding="utf-8"))
            salt = ClientWorkspace.load_salt(repo_root)
            result = DraftPipeline.run(
                repo_root=repo_root,
                procedure_id=args.procedure,
                identifier=args.identifier,
                raw_input=raw_input,
                salt=salt,
            )
            json.dump(result, sys.stdout, indent=2, ensure_ascii=False)
            sys.stdout.write("\n")
            return 0 if result.get("ok") else 2

        Phase1Cli.build_parser().print_help()
        return 1
