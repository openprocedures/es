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
    def citations(repo_root: Path) -> list[str]:
        found: list[str] = []
        for path in sorted(RulesCatalog.root(repo_root).glob("*.yaml")):
            data = RulesCatalog.load_file(repo_root, path.name)
            for item in data.get("citations") or []:
                source = item.get("source")
                if source:
                    found.append(str(source))
            for nested in data.values():
                if isinstance(nested, dict):
                    for item in nested.get("citations") or []:
                        source = item.get("source")
                        if source:
                            found.append(str(source))
        unique: list[str] = []
        for item in found:
            if item not in unique:
                unique.append(item)
        return unique
