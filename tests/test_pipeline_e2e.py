import json
import shutil
from pathlib import Path

from airlock.pipeline import DraftPipeline
from airlock.sanitizer import AirlockSanitizer
from airlock.workspace import ClientWorkspace

REPO = Path(__file__).resolve().parents[1]
SALT = "e2e-local-salt-16"
IDENTIFIER = "12345678Z"


class TestCoreFlow:
    def test_end_to_end_scaffold_draft(self) -> None:
        raw_input = {
            "procedure_id": "es.aeat.303",
            "period": "SYNTHETIC-PERIOD",
            "notes": "Cliente sintetico 12345678Z IBAN ES00 0000 0000 0000 0000 0000",
            "records": [
                {
                    "label": "synthetic-invoice",
                    "detail": "Contacto ana.sintetica@example.com telefono 612345678",
                }
            ],
        }
        client_directory = ClientWorkspace.client_dir(IDENTIFIER, SALT, repo_root=REPO, create=True)
        try:
            result = DraftPipeline.run(
                repo_root=REPO,
                procedure_id="es.aeat.303",
                identifier=IDENTIFIER,
                raw_input=raw_input,
                salt=SALT,
            )
            assert result["ok"] is True
            output = result["output"]
            dumped = json.dumps(output, ensure_ascii=False)
            assert "12345678Z" not in dumped
            assert "ES00 0000 0000 0000 0000 0000" not in dumped
            assert "ana.sintetica@example.com" not in dumped
            assert output["execution_mode"] == "DRAFT_ONLY"
            assert output["calculation_performed"] is False
            assert output["normative_verified"] is False
            assert output["status"] == "scaffold"
            audit = output["audit"]
            assert len(audit["input_hash"]) == 64
            assert len(audit["output_hash"]) == 64
            assert 3 <= len(audit["human_review_checklist"]) <= 5
            draft_path = Path(result["draft_path"])
            assert draft_path.is_file()
            assert client_directory.name == ClientWorkspace.client_hash(IDENTIFIER, SALT)
            log_path = client_directory / "audit_log.jsonl"
            assert log_path.is_file()
            log_text = log_path.read_text(encoding="utf-8")
            assert "draft_assembled" in log_text
            assert SALT not in log_text
            assert "12345678Z" not in log_text
            assert AirlockSanitizer.contains_raw_pattern(dumped) is False
            assert result["normative"]["halted"] is True
        finally:
            if client_directory.exists():
                shutil.rmtree(client_directory)

    def test_placeholder_is_not_implemented(self) -> None:
        result = DraftPipeline.run(
            repo_root=REPO,
            procedure_id="es.foral.ticketbai",
            identifier=IDENTIFIER,
            raw_input={"procedure_id": "es.foral.ticketbai"},
            salt=SALT,
        )
        assert result["ok"] is False
        assert result["code"] == "PLACEHOLDER_NOT_IMPLEMENTED"

    def test_submission_is_refused(self) -> None:
        refusal = DraftPipeline.refuse_submission("submit_modelo_303")
        assert refusal["ok"] is False
        assert refusal["code"] == "DRAFT_ONLY"
