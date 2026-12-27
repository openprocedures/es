"""Importes Decimal con redondeo explícito. Prohibido usar float."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Any

TWOPLACES = Decimal("0.01")


class Money:
    """Convierte y redondea importes monetarios."""

    @staticmethod
    def parse(value: Any) -> Decimal:
        if isinstance(value, float):
            raise TypeError("no se admite float para importes; usa str o Decimal")
        if isinstance(value, Decimal):
            amount = value
        elif value is None or value == "":
            amount = Decimal("0")
        else:
            try:
                amount = Decimal(str(value).replace(",", ".").strip())
            except (InvalidOperation, ValueError) as exc:
                raise ValueError(f"importe no válido: {value}") from exc
        return amount

    @staticmethod
    def round(value: Any) -> Decimal:
        return Money.parse(value).quantize(TWOPLACES, rounding=ROUND_HALF_UP)

    @staticmethod
    def format(value: Any) -> str:
        return f"{Money.round(value):.2f}"

    @staticmethod
    def mul(left: Any, right: Any) -> Decimal:
        return Money.round(Money.parse(left) * Money.parse(right))

    @staticmethod
    def add(*values: Any) -> Decimal:
        total = Decimal("0")
        for value in values:
            total += Money.parse(value)
        return Money.round(total)
