"""Aislamiento del espacio de trabajo del cliente mediante hashes de identificador con sal."""

from __future__ import annotations

import hashlib
import os
import re
from pathlib import Path


class ClientWorkspace:
    """Deriva y confina los directorios de cada cliente."""

    IDENTIFIER_RE = re.compile(
        r"^(?:"
        r"[XYZ]\d{7}[A-Z]|"
        r"\d{8}[A-Z]|"
        r"[ABCDEFGHJNPQRSUVW]\d{7}[0-9A-J]"
        r")$"
    )

    @staticmethod
    def repo_root() -> Path:
        return Path(__file__).resolve().parents[1]

    @staticmethod
    def clients_root(repo_root: Path | None = None) -> Path:
        root = Path(repo_root) if repo_root else ClientWorkspace.repo_root()
        return (root / "workspace" / "clients").resolve()

    @staticmethod
    def normalize_identifier(identifier: str) -> str:
        return re.sub(r"[\s-]", "", identifier).upper()

    @staticmethod
    def load_salt(
        repo_root: Path | None = None,
        environ: dict[str, str] | None = None,
    ) -> str:
        env = environ if environ is not None else os.environ
        salt = env.get("OPENPROCEDURES_LOCAL_SALT", "").strip()
        if not salt:
            root = Path(repo_root) if repo_root else ClientWorkspace.repo_root()
            salt_path = root / "workspace" / ".local_salt"
            if salt_path.is_file():
                salt = salt_path.read_text(encoding="utf-8").strip()
        if len(salt) < 16:
            raise ValueError(
                "falta la sal local o tiene menos de 16 caracteres; "
                "define OPENPROCEDURES_LOCAL_SALT o workspace/.local_salt"
            )
        return salt

    @staticmethod
    def client_hash(identifier: str, salt: str) -> str:
        normalized = ClientWorkspace.normalize_identifier(identifier)
        if not ClientWorkspace.IDENTIFIER_RE.match(normalized):
            raise ValueError("el identificador debe tener formato NIF, NIE o CIF sintético o real")
        if not salt:
            raise ValueError("hace falta la sal local")
        material = f"{normalized}{salt}".encode("utf-8")
        return hashlib.sha256(material).hexdigest()

    @staticmethod
    def client_dir(
        identifier: str,
        salt: str,
        repo_root: Path | None = None,
        create: bool = False,
    ) -> Path:
        digest = ClientWorkspace.client_hash(identifier, salt)
        path = ClientWorkspace.clients_root(repo_root) / digest
        if create:
            (path / "drafts").mkdir(parents=True, exist_ok=True)
        return path

    @staticmethod
    def confine(client_directory: Path, candidate: Path | str) -> Path:
        base = Path(client_directory).resolve()
        raw = Path(candidate)
        joined = raw if raw.is_absolute() else (base / raw)
        resolved = joined.resolve()
        try:
            resolved.relative_to(base)
        except ValueError as exc:
            raise PermissionError(
                f"la ruta escapa del directorio del cliente activo: {candidate}"
            ) from exc
        return resolved

    @staticmethod
    def write_text(client_directory: Path, relative_path: str, content: str) -> Path:
        target = ClientWorkspace.confine(client_directory, relative_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return target

    @staticmethod
    def read_text(client_directory: Path, relative_path: str) -> str:
        target = ClientWorkspace.confine(client_directory, relative_path)
        return target.read_text(encoding="utf-8")
