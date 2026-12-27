"""Stub sin red para comprobaciones de frescura de fuentes oficiales.

Esta clase no contacta el BOE, el DOGC, la AEAT ni ningún otro servicio remoto.
Informa de que la comprobación oficial no está implementada.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class BoeUpdateChecker:
    """Stub local que se niega a afirmar una verificación normativa en vivo."""

    @staticmethod
    def registry_path(repo_root: Path | None = None) -> Path:
        root = Path(repo_root) if repo_root else Path(__file__).resolve().parents[2]
        return root / "normative" / "boe_registry.json"

    @staticmethod
    def load_registry(repo_root: Path | None = None) -> dict[str, Any]:
        path = BoeUpdateChecker.registry_path(repo_root)
        with path.open(encoding="utf-8") as handle:
            return json.load(handle)

    @staticmethod
    def check(repo_root: Path | None = None) -> dict[str, Any]:
        registry = BoeUpdateChecker.load_registry(repo_root)
        return {
            "ok": False,
            "network_used": False,
            "status": "not_implemented",
            "verified": False,
            "registry_status": registry.get("status", "unverified"),
            "message": (
                "La comprobación oficial BOE/DOGC no está implementada. "
                "Este stub no accede a la red y no verifica fuentes."
            ),
        }


if __name__ == "__main__":
    print(json.dumps(BoeUpdateChecker.check(), indent=2, ensure_ascii=False))
