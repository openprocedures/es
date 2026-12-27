"""Demostración local con datos sintéticos. No requiere variables de entorno."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from airlock.salt import SaltStore

from openprocedures_es.engine.ingest import InvoiceIngest
from openprocedures_es.engine.pipeline import Phase1Pipeline


class Phase1Demo:
    """Ejecuta la demo de 60 segundos sobre el conjunto sintético."""

    @staticmethod
    def run(repo_root: Path) -> dict[str, Any]:
        repo_root = Path(repo_root)
        salt = SaltStore.load_or_create(demo=True)
        context = json.loads((repo_root / "data" / "synthetic" / "business_context.json").read_text(encoding="utf-8"))
        issued = InvoiceIngest.read_table(repo_root / "data" / "synthetic" / "emitidas.csv")
        received_with_dup = InvoiceIngest.read_table(repo_root / "data" / "synthetic" / "recibidas.csv")
        duplicate_probe = Phase1Pipeline.run(
            repo_root=repo_root,
            client_alias="client_demo",
            context=context,
            issued_rows=issued,
            received_rows=received_with_dup,
            salt=salt,
            output_dir=repo_root / "workspace" / "clients" / "client_demo",
        )
        received = InvoiceIngest.read_table(repo_root / "data" / "synthetic" / "recibidas_sin_duplicado.csv")
        result = Phase1Pipeline.run(
            repo_root=repo_root,
            client_alias="client_demo",
            context=context,
            issued_rows=issued,
            received_rows=received,
            salt=salt,
            output_dir=repo_root / "workspace" / "clients" / "client_demo",
        )
        result["duplicate_probe"] = {
            "code": duplicate_probe.get("code"),
            "duplicate_blocked": duplicate_probe.get("code") == "DUPLICATE_INVOICE",
        }
        return result
