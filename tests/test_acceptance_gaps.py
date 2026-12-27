import json
import shutil
from pathlib import Path

from airlock.salt import SaltStore
from airlock.sanitizer import AirlockSanitizer
from airlock.workspace import ClientWorkspace
from openprocedures_es.cli import Phase1Cli
from openprocedures_es.engine.bank import BankReconciler
from openprocedures_es.engine.classify import ExpenseClassifier
from openprocedures_es.engine.ingest import InvoiceIngest
from openprocedures_es.engine.onboarding import Phase1Onboarding
from openprocedures_es.engine.pipeline import Phase1Pipeline
from openprocedures_es.engine.reta import AutonomoSlSimulator
from openprocedures_es.engine.verifactu import StructuralInvoiceValidator
from openprocedures_es.engine.xlsx_io import XlsxIo

REPO = Path(__file__).resolve().parents[1]
SALT = SaltStore.DEMO_SALT
PLAYBOOKS = (
    "playbooks/modelo-036.md",
    "playbooks/modelo-303.md",
    "playbooks/modelo-130.md",
    "playbooks/modelo-111.md",
    "playbooks/modelo-115.md",
    "playbooks/modelo-347.md",
    "playbooks/modelo-349.md",
)


def load_context() -> dict:
    return json.loads((REPO / "data" / "synthetic" / "business_context.json").read_text(encoding="utf-8"))


class TestAcceptanceGaps:
    def test_playbooks_are_step_by_step_with_fnmt_or_clave(self) -> None:
        for relative in PLAYBOOKS:
            text = (REPO / relative).read_text(encoding="utf-8")
            assert "DRAFT — PENDING HUMAN REVIEW" in text
            assert "FNMT" in text or "Cl@ve" in text
            assert "Casilla" in text or "Clave" in text or "unverified" in text
            assert len(text.splitlines()) >= 20

    def test_readme_includes_ci_badge(self) -> None:
        for relative in ("README.md", "README.es.md"):
            text = (REPO / relative).read_text(encoding="utf-8")
            assert "https://github.com/openprocedures/es/actions/workflows/ci.yml/badge.svg" in text

    def test_onboarding_builds_context_without_pii(self) -> None:
        answers = json.loads(
            (REPO / "data" / "synthetic" / "onboarding_answers.json").read_text(encoding="utf-8")
        )
        result = Phase1Onboarding.run(answers, REPO)
        assert result["ok"] is True
        assert result["draft_only"] is True
        dumped = json.dumps(result, ensure_ascii=False)
        assert AirlockSanitizer.contains_raw_pattern(dumped) is False
        assert result["business_context"]["jurisdiction"] == "ES-COMMON"
        assert "modelo_303" in result["modelo_036"]["obligations"]

    def test_onboarding_out_of_scope_when_not_autonomo(self) -> None:
        answers = json.loads(
            (REPO / "data" / "synthetic" / "onboarding_answers.json").read_text(encoding="utf-8")
        )
        answers["entity_autonomo"] = False
        result = Phase1Onboarding.run(answers, REPO)
        assert result["ok"] is False
        assert result["code"] == "OUT_OF_SCOPE"

    def test_cli_onboard_exit_zero(self) -> None:
        code = Phase1Cli.main(
            [
                "onboard",
                "--answers",
                str(REPO / "data" / "synthetic" / "onboarding_answers.json"),
                "--repo-root",
                str(REPO),
            ]
        )
        assert code == 0

    def test_bank_csv_optional_reconciliation(self) -> None:
        context = load_context()
        issued = InvoiceIngest.read_table(REPO / "data" / "synthetic" / "emitidas.csv")
        received = InvoiceIngest.read_table(REPO / "data" / "synthetic" / "recibidas_sin_duplicado.csv")
        bank_rows = BankReconciler.read_table(REPO / "data" / "synthetic" / "banco.csv")
        result = Phase1Pipeline.run(
            REPO,
            "client_demo",
            context,
            issued,
            received,
            SALT,
            bank_rows=bank_rows,
        )
        assert result["ok"] is True
        recon = result["output"]["bank_reconciliation"]
        assert recon["optional"] is True
        assert recon["matched"]
        shutil.rmtree(REPO / "workspace" / "clients" / "client_demo", ignore_errors=True)

    def test_xlsx_roundtrip_ingest(self, tmp_path: Path) -> None:
        path = tmp_path / "emitidas.xlsx"
        XlsxIo.write(
            path,
            ["fecha", "serie", "numero", "nif_contraparte", "base", "tipo_iva", "cuota"],
            [["2026-01-15", "A", "1", "SYN-CLI-001", "100.00", "0.21", "21.00"]],
        )
        rows = InvoiceIngest.read_table(path)
        assert rows[0]["nif_contraparte"] == "SYN-CLI-001"
        pack = InvoiceIngest.prepare(rows, SALT, "emitidas")
        assert pack["records"][0]["base_eur"] == "100.00"

    def test_facturae_xml_structural_validation(self) -> None:
        xml_text = (REPO / "data" / "synthetic" / "facturae_minima.xml").read_text(encoding="utf-8")
        result = StructuralInvoiceValidator.validate_payload({"xml": xml_text})
        assert result["ok"] is True
        assert result["certified_issuance"] is False
        code = Phase1Cli.main(
            [
                "validate-invoice",
                "--input",
                str(REPO / "data" / "synthetic" / "facturae_minima.xml"),
                "--repo-root",
                str(REPO),
            ]
        )
        assert code == 0

    def test_yellow_expenses_are_not_auto_deducted(self) -> None:
        classified = ExpenseClassifier.classify({"categoria": "vehiculo"}, REPO)
        assert classified["risk_level"] == "yellow"
        assert classified["auto_deductible"] is False

    def test_autonomo_vs_sl_simulator_stays_unverified(self) -> None:
        result = AutonomoSlSimulator.compare("18000.00", REPO)
        assert result["draft_only"] is True
        assert result["sl"]["in_scope"] is False
        assert result["verification_status"] == "unverified"

    def test_recargo_is_out_of_scope(self) -> None:
        context = load_context()
        context["recargo_equivalencia"] = True
        result = Phase1Pipeline.run(REPO, "client_demo", context, [], [], SALT)
        assert result["ok"] is False
        assert result["code"] == "OUT_OF_SCOPE"
        assert "boxes" not in result

    def test_consecutive_clients_cannot_read_each_other(self) -> None:
        context = load_context()
        issued = [
            {
                "fecha": "2026-01-10",
                "serie": "A",
                "numero": "1",
                "nif_contraparte": "SYN-CLI-001",
                "base": "100.00",
                "tipo_iva": "0.21",
                "cuota": "21.00",
            }
        ]
        first = Phase1Pipeline.run(REPO, "client_a", context, issued, [], SALT)
        second = Phase1Pipeline.run(REPO, "client_b", context, issued, [], SALT)
        assert first["ok"] is True
        assert second["ok"] is True
        secret = Path(first["client_directory"]) / "audit_record.json"
        try:
            ClientWorkspace.confine(Path(second["client_directory"]), secret)
            raised = False
        except PermissionError:
            raised = True
        assert raised is True
        shutil.rmtree(REPO / "workspace" / "clients" / "client_a", ignore_errors=True)
        shutil.rmtree(REPO / "workspace" / "clients" / "client_b", ignore_errors=True)

    def test_markdown_summary_includes_all_phase1_models(self) -> None:
        context = load_context()
        issued = InvoiceIngest.read_table(REPO / "data" / "synthetic" / "emitidas.csv")
        received = InvoiceIngest.read_table(REPO / "data" / "synthetic" / "recibidas_sin_duplicado.csv")
        result = Phase1Pipeline.run(REPO, "client_demo", context, issued, received, SALT)
        text = (Path(result["client_directory"]) / "resumen_casillas.md").read_text(encoding="utf-8")
        headings = (
            "## Modelo 303",
            "## Modelo 130",
            "## Modelo 111",
            "## Modelo 115",
            "## Modelo 347",
            "## Modelo 349",
            "## Modelo 036",
        )
        for heading in headings:
            assert heading in text
        shutil.rmtree(REPO / "workspace" / "clients" / "client_demo", ignore_errors=True)
