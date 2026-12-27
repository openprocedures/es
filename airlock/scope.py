"""Control de alcance fail-closed, ejecutado antes de cualquier cálculo."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from airlock.errors import ErrorEnvelope


class ScopeGuard:
    """Rechaza contextos fuera de la Fase 1 sin emitir cifras fiscales."""

    @staticmethod
    def default_path(repo_root: Path | None = None) -> Path:
        if repo_root is not None:
            return Path(repo_root) / "scope-guardrails.yaml"
        cwd = Path.cwd() / "scope-guardrails.yaml"
        if cwd.is_file():
            return cwd
        return Path(__file__).resolve().parents[1] / "scope-guardrails.yaml"

    @staticmethod
    def load(path: Path | None = None, repo_root: Path | None = None) -> dict[str, Any]:
        target = Path(path) if path else ScopeGuard.default_path(repo_root)
        with target.open(encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
        if not isinstance(data, dict):
            raise ValueError("scope-guardrails.yaml debe contener un mapa")
        return data

    @staticmethod
    def evaluate(
        context: dict[str, Any],
        path: Path | None = None,
        repo_root: Path | None = None,
    ) -> dict[str, Any] | None:
        rules = ScopeGuard.load(path, repo_root=repo_root)
        for rule in rules.get("out_of_scope", []):
            expected = rule.get("when") or {}
            if expected and all(context.get(key) == value for key, value in expected.items()):
                return ErrorEnvelope.out_of_scope(str(rule.get("id")), str(rule.get("message")))
        in_scope = rules.get("in_scope") or {}
        mismatches = []
        for key, value in in_scope.items():
            if key in context and context.get(key) != value:
                mismatches.append(key)
        if mismatches:
            return ErrorEnvelope.out_of_scope(
                "phase1_scope",
                "El contexto no coincide con el alcance de la Fase 1: " + ", ".join(mismatches),
            )
        return None
