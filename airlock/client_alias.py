"""Alias opaco de cliente y rechazo de identificadores fiscales en la CLI."""

from __future__ import annotations

import re

from airlock.errors import ErrorEnvelope
from airlock.workspace import ClientWorkspace


class ClientAlias:
    """Valida alias internos y rechaza NIF, NIE o CIF en argumentos."""

    ALIAS_RE = re.compile(r"^[a-z][a-z0-9_]{2,31}$")

    @staticmethod
    def looks_like_tax_id(value: str) -> bool:
        normalized = ClientWorkspace.normalize_identifier(value)
        return bool(ClientWorkspace.IDENTIFIER_RE.match(normalized))

    @staticmethod
    def validate(alias: str) -> str:
        raw = (alias or "").strip()
        if ClientAlias.looks_like_tax_id(raw):
            raise ValueError(
                ErrorEnvelope.build(
                    code="CLIENT_ALIAS_REJECTED_TAX_ID",
                    field="client",
                    message="Se rechazó un NIF, NIE o CIF pasado como alias de cliente.",
                    hint="Usa un alias opaco como client_001. No pases identificadores fiscales en la CLI.",
                )["message"]
            )
        if not ClientAlias.ALIAS_RE.match(raw):
            raise ValueError(
                "el alias de cliente debe cumplir ^[a-z][a-z0-9_]{2,31}$, por ejemplo client_001"
            )
        return raw
