from pathlib import Path

from airlock.sanitizer import AirlockSanitizer

SALT = "test-salt-value-16"
PATTERNS = Path(__file__).resolve().parents[1] / "airlock" / "patterns_es.yaml"


class TestAirlockSanitizer:
    def test_replaces_configured_patterns(self) -> None:
        text = (
            "NIF 12345678Z NIE X1234567L CIF A12345674 "
            "IBAN ES00 0000 0000 0000 0000 0000 "
            "mail ana.sintetica@example.com phone +34 612 345 678 "
            "addr Calle Mayor 12"
        )
        result = AirlockSanitizer.sanitize_text(text, SALT, PATTERNS)
        sanitized = result["sanitized_text"]
        assert "12345678Z" not in sanitized
        assert "X1234567L" not in sanitized
        assert "A12345674" not in sanitized
        assert "ES00 0000 0000 0000 0000 0000" not in sanitized
        assert "ana.sintetica@example.com" not in sanitized
        assert "612 345 678" not in sanitized
        assert "Calle Mayor 12" not in sanitized
        assert result["replacement_count"] >= 7
        assert AirlockSanitizer.contains_raw_pattern(sanitized, PATTERNS) is False

    def test_tokens_are_deterministic_for_same_salt(self) -> None:
        first = AirlockSanitizer.sanitize_text("NIF 12345678Z", SALT, PATTERNS)
        second = AirlockSanitizer.sanitize_text("NIF 12345678Z", SALT, PATTERNS)
        other = AirlockSanitizer.sanitize_text("NIF 12345678Z", "another-salt-value", PATTERNS)
        assert first["sanitized_text"] == second["sanitized_text"]
        assert first["sanitized_text"] != other["sanitized_text"]

    def test_sanitize_json_walks_nested_values(self) -> None:
        payload = {"notes": "NIF 12345678Z", "records": [{"detail": "ES0000000000000000000000"}]}
        sanitized = AirlockSanitizer.sanitize_json(payload, SALT, PATTERNS)
        dumped = str(sanitized)
        assert "12345678Z" not in dumped
        assert "ES0000000000000000000000" not in dumped
