"""Sanitizador local y determinista del airlock para patrones de datos personales de España."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

import yaml


class AirlockSanitizer:
    """Sustituye los patrones configurados de datos personales por tokens referenciales."""

    DEFAULT_PATTERNS_PATH = Path(__file__).resolve().parent / "patterns_es.yaml"

    @staticmethod
    def load_patterns(patterns_path: Path | None = None) -> dict[str, Any]:
        path = Path(patterns_path) if patterns_path else AirlockSanitizer.DEFAULT_PATTERNS_PATH
        with path.open(encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
        if not isinstance(data, dict) or "patterns" not in data:
            raise ValueError("el fichero de patrones debe contener una lista patterns")
        return data

    @staticmethod
    def normalize_identifier(value: str) -> str:
        return re.sub(r"[\s-]", "", value).upper()

    @staticmethod
    def token_for(kind: str, value: str, salt: str) -> str:
        if not salt:
            raise ValueError("hace falta la sal local para generar tokens deterministas")
        material = f"{salt}:{kind}:{AirlockSanitizer.normalize_identifier(value)}"
        digest = hashlib.sha256(material.encode("utf-8")).hexdigest()[:16]
        return f"[{kind}:{digest}]"

    @staticmethod
    def sanitize_text(
        text: str,
        salt: str,
        patterns_path: Path | None = None,
    ) -> dict[str, Any]:
        if text is None:
            raise ValueError("hace falta el texto")
        catalog = AirlockSanitizer.load_patterns(patterns_path)
        sanitized = text
        replacements: list[dict[str, str]] = []
        seen: dict[tuple[str, str], str] = {}

        for entry in catalog["patterns"]:
            kind = str(entry["kind"])
            regex = re.compile(str(entry["regex"]))

            def _replace(match: re.Match[str], kind: str = kind) -> str:
                raw = match.group(0)
                key = (kind, AirlockSanitizer.normalize_identifier(raw))
                token = seen.get(key)
                if token is None:
                    token = AirlockSanitizer.token_for(kind, raw, salt)
                    seen[key] = token
                    replacements.append(
                        {
                            "kind": kind,
                            "token": token,
                        }
                    )
                return token

            sanitized = regex.sub(_replace, sanitized)

        return {
            "sanitized_text": sanitized,
            "replacements": replacements,
            "replacement_count": len(replacements),
        }

    @staticmethod
    def sanitize_json(
        payload: Any,
        salt: str,
        patterns_path: Path | None = None,
    ) -> Any:
        if isinstance(payload, str):
            return AirlockSanitizer.sanitize_text(payload, salt, patterns_path)["sanitized_text"]
        if isinstance(payload, list):
            return [AirlockSanitizer.sanitize_json(item, salt, patterns_path) for item in payload]
        if isinstance(payload, dict):
            return {
                key: AirlockSanitizer.sanitize_json(value, salt, patterns_path)
                for key, value in payload.items()
            }
        return payload

    @staticmethod
    def contains_raw_pattern(text: str, patterns_path: Path | None = None) -> bool:
        catalog = AirlockSanitizer.load_patterns(patterns_path)
        for entry in catalog["patterns"]:
            if re.search(str(entry["regex"]), text):
                return True
        return False
