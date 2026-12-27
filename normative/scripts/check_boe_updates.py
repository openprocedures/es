"""Non-networking stub for official-source freshness checks.

This class does not contact the BOE, DOGC, AEAT, or any other remote service.
It reports that official checking is not implemented.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class BoeUpdateChecker:
    """Local stub that refuses to claim a live normative verification."""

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
                "Official BOE/DOGC checking is not implemented. "
                "This stub performs no network access and does not verify sources."
            ),
        }


if __name__ == "__main__":
    print(json.dumps(BoeUpdateChecker.check(), indent=2, ensure_ascii=False))
