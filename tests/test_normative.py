from pathlib import Path

from airlock.normative import NormativeGuard
from normative.scripts.check_boe_updates import BoeUpdateChecker

REPO = Path(__file__).resolve().parents[1]


class TestNormativeGuard:
    def test_manifest_metadata_is_unverified(self) -> None:
        manifest = NormativeGuard.load_manifest(REPO)
        result = NormativeGuard.check(manifest, procedure_status="scaffold")
        assert result["halted"] is True
        assert result["code"] == "NORMATIVE_UNVERIFIED"
        status = manifest["normative_status"]
        assert status["last_verified_boe_id"] is None
        assert status["normative_version"] is None
        assert status["liability_backed"] is False

    def test_boe_checker_does_not_claim_verification(self) -> None:
        result = BoeUpdateChecker.check(REPO)
        assert result["network_used"] is False
        assert result["verified"] is False
        assert result["status"] == "not_implemented"
