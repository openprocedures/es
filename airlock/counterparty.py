"""Hash determinista de contrapartes. No expone el identificador original."""

from __future__ import annotations

import hashlib

from airlock.workspace import ClientWorkspace


class CounterpartyHasher:
    """Agrega contrapartes con sha256(salt + NIF normalizado)."""

    HASH_FORMAT = "sha256(salt + normalized_NIF)"
    LEGACY_CLIENT_DIR_FORMAT = "sha256(normalized_identifier + local_salt)"
    LEGACY_TOKEN_FORMAT = "sha256(salt:kind:normalized)[:16]"

    @staticmethod
    def digest(identifier: str, salt: str) -> str:
        if not salt:
            raise ValueError("hace falta la sal local")
        normalized = ClientWorkspace.normalize_identifier(identifier)
        material = f"{salt}{normalized}".encode("utf-8")
        return hashlib.sha256(material).hexdigest()

    @staticmethod
    def migration_note() -> str:
        return (
            "El directorio legado del cliente usaba sha256(identificador_normalizado + sal). "
            "La Fase 1 nombra el espacio de trabajo con el alias opaco --client. "
            "La agregación de contrapartes usa sha256(sal + NIF normalizado). "
            "Conserva la misma sal entre trimestres para que el Modelo 347 anual siga cuadrando."
        )
