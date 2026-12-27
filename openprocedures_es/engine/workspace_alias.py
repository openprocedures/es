"""Espacios de trabajo aislados por alias opaco de cliente."""

from __future__ import annotations

from pathlib import Path

from airlock.client_alias import ClientAlias
from airlock.workspace import ClientWorkspace


class AliasWorkspace:
    """Confina lecturas y escrituras al directorio del alias activo."""

    @staticmethod
    def client_dir(repo_root: Path, alias: str, create: bool = False) -> Path:
        safe = ClientAlias.validate(alias)
        path = ClientWorkspace.clients_root(repo_root) / safe
        if create:
            (path / "drafts").mkdir(parents=True, exist_ok=True)
        return path

    @staticmethod
    def refuse_cross_client(active_alias: str, candidate: Path, repo_root: Path) -> None:
        active = AliasWorkspace.client_dir(repo_root, active_alias).resolve()
        resolved = Path(candidate).resolve()
        clients_root = ClientWorkspace.clients_root(repo_root)
        try:
            relative = resolved.relative_to(clients_root)
        except ValueError:
            return
        other = relative.parts[0] if relative.parts else ""
        if other and other != ClientAlias.validate(active_alias):
            raise PermissionError("se rechaza leer o escribir el espacio de otro cliente")
        try:
            resolved.relative_to(active)
        except ValueError as exc:
            raise PermissionError("la ruta escapa del directorio del cliente activo") from exc
