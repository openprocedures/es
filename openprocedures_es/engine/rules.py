"""Carga de reglas versionadas. Los números no viven en el código."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


class RulesCatalog:
    """Lee rules/2026-2027 y expone parámetros citados."""

    @staticmethod
    def root(repo_root: Path) -> Path:
        candidate = Path(repo_root) / "rules" / "2026-2027"
        if candidate.is_dir():
            return candidate
        cwd = Path.cwd() / "rules" / "2026-2027"
        if cwd.is_dir():
            return cwd
        return candidate

    @staticmethod
    def load_file(repo_root: Path, name: str) -> dict[str, Any]:
        path = RulesCatalog.root(repo_root) / name
        with path.open(encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
        if not isinstance(data, dict):
            raise ValueError(f"{name} debe contener un mapa")
        return data

    @staticmethod
    def version(repo_root: Path) -> str:
        return str(RulesCatalog.load_file(repo_root, "manifest.yaml")["rules_version"])

    @staticmethod
    def _collect_citations(node: Any, found: list[str]) -> None:
        if isinstance(node, dict):
            for item in node.get("citations") or []:
                if isinstance(item, dict) and item.get("source"):
                    found.append(str(item["source"]))
            for value in node.values():
                RulesCatalog._collect_citations(value, found)
        elif isinstance(node, list):
            for value in node:
                RulesCatalog._collect_citations(value, found)

    @staticmethod
    def citations(repo_root: Path) -> list[str]:
        found: list[str] = []
        for path in sorted(RulesCatalog.root(repo_root).glob("*.yaml")):
            RulesCatalog._collect_citations(RulesCatalog.load_file(repo_root, path.name), found)
        unique: list[str] = []
        for item in found:
            if item not in unique:
                unique.append(item)
        return unique
