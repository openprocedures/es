"""Sal local persistente: entorno, keyring del sistema, fichero de respaldo o demo."""

from __future__ import annotations

import os
import secrets
import stat
from pathlib import Path
from typing import Any


class SaltStore:
    """Obtiene o crea la sal local sin registrarla ni versionarla.

    Orden fuera de demo:
    1. `OPENPROCEDURES_LOCAL_SALT`
    2. Keyring del sistema, si está disponible
    3. Fichero `~/.openprocedures/salt` con modo 600, solo si el keyring no está disponible
    4. Fichero legado `workspace/.local_salt`

    Si el keyring funciona, la sal no se copia a un fichero. La continuidad
    entre trimestres exige reutilizar la misma sal.
    """

    DEMO_SALT = "openprocedures-demo-synthetic-salt"
    ENV_NAME = "OPENPROCEDURES_LOCAL_SALT"
    MIN_LENGTH = 16
    KEYRING_SERVICE = "openprocedures"
    KEYRING_USER = "local_salt"
    keyring_impl: Any = None

    @staticmethod
    def home_dir(home: Path | None = None) -> Path:
        return Path(home) if home is not None else Path.home()

    @staticmethod
    def fallback_path(home: Path | None = None) -> Path:
        return SaltStore.home_dir(home) / ".openprocedures" / "salt"

    @staticmethod
    def _valid(salt: str) -> bool:
        return len(salt.strip()) >= SaltStore.MIN_LENGTH

    @staticmethod
    def _keyring() -> Any:
        if SaltStore.keyring_impl is not None:
            return SaltStore.keyring_impl
        try:
            import keyring  # type: ignore
        except ImportError:
            return None
        return keyring

    @staticmethod
    def keyring_available() -> bool:
        backend = SaltStore._keyring()
        if backend is None:
            return False
        try:
            backend.get_password(SaltStore.KEYRING_SERVICE, SaltStore.KEYRING_USER)
        except Exception:
            return False
        return True

    @staticmethod
    def _read_keyring() -> str:
        backend = SaltStore._keyring()
        if backend is None:
            return ""
        try:
            value = backend.get_password(SaltStore.KEYRING_SERVICE, SaltStore.KEYRING_USER)
        except Exception:
            return ""
        return (value or "").strip()

    @staticmethod
    def _write_keyring(salt: str) -> bool:
        backend = SaltStore._keyring()
        if backend is None:
            return False
        try:
            backend.set_password(SaltStore.KEYRING_SERVICE, SaltStore.KEYRING_USER, salt)
        except Exception:
            return False
        return SaltStore._read_keyring() == salt

    @staticmethod
    def _read_file(path: Path) -> str:
        if not path.is_file():
            return ""
        return path.read_text(encoding="utf-8").strip()

    @staticmethod
    def _write_file(path: Path, salt: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(salt + "\n", encoding="utf-8")
        os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)

    @staticmethod
    def load_or_create(
        demo: bool = False,
        environ: dict[str, str] | None = None,
        home: Path | None = None,
        repo_root: Path | None = None,
        create: bool = True,
    ) -> str:
        if demo:
            return SaltStore.DEMO_SALT
        env = environ if environ is not None else os.environ
        salt = str(env.get(SaltStore.ENV_NAME, "")).strip()
        if SaltStore._valid(salt):
            return salt

        fallback = SaltStore.fallback_path(home)
        if SaltStore.keyring_available():
            salt = SaltStore._read_keyring()
            if SaltStore._valid(salt):
                return salt
            existing = SaltStore._read_file(fallback)
            if SaltStore._valid(existing) and SaltStore._write_keyring(existing):
                return existing
            if repo_root is not None:
                legacy = SaltStore._read_file(Path(repo_root) / "workspace" / ".local_salt")
                if SaltStore._valid(legacy) and SaltStore._write_keyring(legacy):
                    return legacy
            if not create:
                raise ValueError(
                    "falta la sal local; define OPENPROCEDURES_LOCAL_SALT o deja que el motor la genere"
                )
            salt = secrets.token_hex(32)
            if SaltStore._write_keyring(salt):
                return salt

        salt = SaltStore._read_file(fallback)
        if SaltStore._valid(salt):
            return salt
        if repo_root is not None:
            legacy = SaltStore._read_file(Path(repo_root) / "workspace" / ".local_salt")
            if SaltStore._valid(legacy):
                return legacy
        if not create:
            raise ValueError(
                "falta la sal local; define OPENPROCEDURES_LOCAL_SALT o deja que el motor la genere"
            )
        salt = secrets.token_hex(32)
        SaltStore._write_file(fallback, salt)
        return salt
