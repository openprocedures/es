"""Servidor MCP stdio ligero. Solo herramientas locales Draft-Only."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from airlock.salt import SaltStore
from airlock.sanitizer import AirlockSanitizer
from openprocedures_es.engine.demo import Phase1Demo
from openprocedures_es.engine.pipeline import Phase1Pipeline
from openprocedures_es.engine.verifactu import StructuralInvoiceValidator

TOOLS = [
    {
        "name": "demo",
        "description": "Ejecuta la demostración sintética local. Sin red.",
    },
    {
        "name": "sanitize_local_payload",
        "description": "Pasa texto o JSON por el airlock local.",
    },
    {
        "name": "prepare_phase1_draft",
        "description": "Calcula borradores de Fase 1 para un alias de cliente.",
    },
    {
        "name": "validate_invoice_structure",
        "description": "Validación estructural previa. No es Veri*Factu certificado.",
    },
]


class McpStdioServer:
    """Bucle JSON-RPC por stdin/stdout. No presenta trámites."""

    @staticmethod
    def reply(message_id: Any, result: Any) -> None:
        sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": message_id, "result": result}, ensure_ascii=False) + "\n")
        sys.stdout.flush()

    @staticmethod
    def error(message_id: Any, message: str) -> None:
        sys.stdout.write(
            json.dumps(
                {"jsonrpc": "2.0", "id": message_id, "error": {"code": -32000, "message": message}},
                ensure_ascii=False,
            )
            + "\n"
        )
        sys.stdout.flush()

    @staticmethod
    def handle(request: dict[str, Any]) -> None:
        method = request.get("method")
        message_id = request.get("id")
        params = request.get("params") or {}
        if method == "initialize":
            McpStdioServer.reply(
                message_id,
                {
                    "protocolVersion": "2024-11-05",
                    "serverInfo": {"name": "openprocedures-es", "version": "0.1.0"},
                    "capabilities": {"tools": {}},
                },
            )
            return
        if method == "tools/list":
            McpStdioServer.reply(message_id, {"tools": TOOLS})
            return
        if method == "tools/call":
            name = params.get("name")
            arguments = params.get("arguments") or {}
            try:
                payload = McpStdioServer.call_tool(str(name), arguments)
            except Exception as exc:  # noqa: BLE001
                McpStdioServer.error(message_id, str(exc))
                return
            McpStdioServer.reply(
                message_id,
                {"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}]},
            )
            return
        if message_id is not None:
            McpStdioServer.error(message_id, f"método no soportado: {method}")

    @staticmethod
    def call_tool(name: str, arguments: dict[str, Any]) -> Any:
        if name == "demo":
            return Phase1Demo.run(REPO)
        if name == "sanitize_local_payload":
            salt = SaltStore.load_or_create(demo=True)
            payload = arguments.get("payload")
            if isinstance(payload, str):
                return AirlockSanitizer.sanitize_text(payload, salt)
            return AirlockSanitizer.sanitize_json(payload, salt)
        if name == "validate_invoice_structure":
            return StructuralInvoiceValidator.validate_payload(arguments.get("payload") or {})
        if name == "prepare_phase1_draft":
            salt = SaltStore.load_or_create(demo=bool(arguments.get("demo")))
            return Phase1Pipeline.run(
                repo_root=REPO,
                client_alias=str(arguments.get("client_alias")),
                context=arguments.get("context") or {},
                issued_rows=arguments.get("issued") or [],
                received_rows=arguments.get("received") or [],
                salt=salt,
            )
        raise ValueError(f"herramienta desconocida: {name}")

    @staticmethod
    def serve() -> None:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            McpStdioServer.handle(json.loads(line))


if __name__ == "__main__":
    McpStdioServer.serve()
