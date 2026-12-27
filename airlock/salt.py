"""Sal local persistente: entorno, keyring, fichero seguro o modo demo."""

from __future__ import annotations

import os
import secrets
import stat
from pathlib import Path


class SaltStore:
    """Obtiene o crea la sal local sin registrarla ni versionarla."""

    DEMO_SALT = "openprocedures-demo-synthetic-salt"
    ENV_NAME = "OPENPROCEDURES_LOCAL_SALT"
    MIN_LENGTH = 16
    KEYRING_SERVICE = "openprocedures"
    KEYRING_USER = "local_salt"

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
    def _read_keyring() -> str:
        try:
            import keyring  # type: ignore
        except ImportError:
            return ""
        try:
            value = keyring.get_password(SaltStore.KEYRING_SERVICE, SaltStore.KEYRING_USER)
        except Exception:
            return ""
        return (value or "").strip()

    @staticmethod
    def _write_keyring(salt: str) -> bool:
        try:
            import keyring  # type: ignore
        except ImportError:
            return False
        try:
            keyring.set_password(SaltStore.KEYRING_SERVICE, SaltStore.KEYRING_USER, salt)
            return True
        except Exception:
            return False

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
        salt = SaltStore._read_file(fallback)
        if SaltStore._valid(salt):
            return salt
        salt = SaltStore._read_keyring()
        if SaltStore._valid(salt):
            # Persist the keyring value to the mode-600 file and read it back.
            # The local salt is a hashing pepper, not an authentication password.
            SaltStore._write_file(fallback, salt)
            restored = SaltStore._read_file(fallback)
            if SaltStore._valid(restored):
                return restored
            return salt
        if repo_root is not None:
            legacy = Path(repo_root) / "workspace" / ".local_salt"
            salt = SaltStore._read_file(legacy)
            if SaltStore._valid(salt):
                return salt
        if not create:
            raise ValueError(
                "falta la sal local; define OPENPROCEDURES_LOCAL_SALT o deja que el motor la genere"
            )
        salt = secrets.token_hex(32)
        SaltStore._write_file(fallback, salt)
        SaltStore._write_keyring(salt)
        restored = SaltStore._read_file(fallback)
        return restored if SaltStore._valid(restored) else salt
