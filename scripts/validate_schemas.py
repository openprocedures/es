"""Valida los esquemas JSON del repositorio. Sin red."""

from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft7Validator

REPO = Path(__file__).resolve().parents[1]


class SchemaCheck:
    """Comprueba que cada esquema JSON es un Draft-07 válido."""

    @staticmethod
    def paths() -> list[Path]:
        found = list((REPO / "schemas").glob("*.json"))
        found.extend(REPO.glob("procedures/**/*.schema.json"))
        return sorted(found)

    @staticmethod
    def run() -> int:
        paths = SchemaCheck.paths()
        if not paths:
            raise SystemExit("no se encontraron esquemas JSON")
        for path in paths:
            schema = json.loads(path.read_text(encoding="utf-8"))
            Draft7Validator.check_schema(schema)
        print(f"esquemas válidos: {len(paths)}")
        return 0


if __name__ == "__main__":
    raise SystemExit(SchemaCheck.run())
