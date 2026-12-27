from pathlib import Path

import pytest

from airlock.audit import AuditTrail


class TestAuditTrail:
    def test_block_contains_required_fields(self) -> None:
        block = AuditTrail.build_block(
            anonymized_input={"notes": "[NIF:abcd]"},
            draft_without_audit={"status": "scaffold"},
            rules_version="scaffold-unverified",
            human_review_checklist=["one", "two", "three"],
            verification_timestamp="2026-12-27T00:00:00Z",
        )
        AuditTrail.validate_block(block)
        assert set(AuditTrail.REQUIRED_FIELDS) <= set(block)
        assert len(block["input_hash"]) == 64
        assert len(block["output_hash"]) == 64

    def test_checklist_length_is_enforced(self) -> None:
        with pytest.raises(ValueError):
            AuditTrail.build_block({}, {}, "v", ["only", "two"])

    def test_append_jsonl_and_reject_salt(self, tmp_path: Path) -> None:
        client = tmp_path / "client"
        client.mkdir()
        path = AuditTrail.append_event(client, {"event": "draft_assembled", "ok": True})
        lines = path.read_text(encoding="utf-8").strip().splitlines()
        assert len(lines) == 1
        AuditTrail.append_event(client, {"event": "second"})
        assert len(path.read_text(encoding="utf-8").strip().splitlines()) == 2
        with pytest.raises(ValueError):
            AuditTrail.append_event(client, {"salt": "test-salt-value-16"}, salt="test-salt-value-16")
