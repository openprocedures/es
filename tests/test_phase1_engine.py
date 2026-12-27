import json
import shutil
from decimal import Decimal
from pathlib import Path

import pytest
from airlock.client_alias import ClientAlias
from airlock.counterparty import CounterpartyHasher
from airlock.salt import SaltStore
from airlock.sanitizer import AirlockSanitizer
from airlock.scope import ScopeGuard
from openprocedures_es.cli import Phase1Cli
from openprocedures_es.engine.demo import Phase1Demo
from openprocedures_es.engine.ingest import InvoiceIngest
from openprocedures_es.engine.money import Money
from openprocedures_es.engine.pipeline import Phase1Pipeline
from openprocedures_es.engine.reta import RetaProjector
from openprocedures_es.engine.workspace_alias import AliasWorkspace

REPO = Path(__file__).resolve().parents[1]
SALT = SaltStore.DEMO_SALT


def load_context() -> dict:
    return json.loads((REPO / "data" / "synthetic" / "business_context.json").read_text(encoding="utf-8"))


class TestPhase1Engine:
    def test_decimal_rounding_half_up(self) -> None:
        assert Money.format("1.225") == "1.23"
        assert Money.format(Decimal("10.005")) == "10.01"
        with pytest.raises(TypeError):
            Money.parse(1.23)

    def test_demo_runs_without_env_and_writes_artifacts(self) -> None:
        result = Phase1Demo.run(REPO)
        assert result["ok"] is True
        assert result["draft_only"] is True
        assert result["duplicate_probe"]["duplicate_blocked"] is True
        client = Path(result["client_directory"])
        assert (client / "audit_record.json").is_file()
        assert (client / "libros" / "emitidas.csv").is_file()
        assert (client / "libros" / "emitidas.xlsx").is_file()
        assert (client / "resumen_casillas.md").is_file()
        dumped = json.dumps(result["output"], ensure_ascii=False)
        assert "DRAFT" in result["banner"]
        assert AirlockSanitizer.contains_raw_pattern(dumped) is False
        boxes = result["output"]["modelo_303"]["boxes"]
        assert boxes["07"] != "0.00"
        assert result["output"]["modelo_347"]["counterparties"]
        shutil.rmtree(client, ignore_errors=True)

    def test_suplido_does_not_increase_303_base(self) -> None:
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
                "suplido": "40.00",
                "moneda": "EUR",
            }
        ]
        result = Phase1Pipeline.run(REPO, "client_demo", context, issued, [], SALT)
        assert result["ok"] is True
        assert result["output"]["modelo_303"]["boxes"]["07"] == "100.00"
        assert result["output"]["modelo_303"]["boxes"]["09"] == "21.00"
        shutil.rmtree(REPO / "workspace" / "clients" / "client_demo", ignore_errors=True)

    def test_rectificativa_and_fx_and_roi(self) -> None:
        result = Phase1Demo.run(REPO)
        boxes = result["output"]["modelo_303"]["boxes"]
        assert boxes["14"].startswith("-")
        assert result["output"]["modelo_349"]["lines"]
        shutil.rmtree(REPO / "workspace" / "clients" / "client_demo", ignore_errors=True)

    def test_missing_roi_blocks_or_alerts_349(self) -> None:
        context = load_context()
        context["roi_intracommunity"] = False
        issued = InvoiceIngest.read_table(REPO / "data" / "synthetic" / "emitidas.csv")
        received = InvoiceIngest.read_table(REPO / "data" / "synthetic" / "recibidas_sin_duplicado.csv")
        result = Phase1Pipeline.run(REPO, "client_demo", context, issued, received, SALT)
        assert result["ok"] is True
        assert result["output"]["modelo_349"]["alerts"]
        shutil.rmtree(REPO / "workspace" / "clients" / "client_demo", ignore_errors=True)

    def test_duplicate_is_blocked(self) -> None:
        context = load_context()
        issued = InvoiceIngest.read_table(REPO / "data" / "synthetic" / "emitidas.csv")
        received = InvoiceIngest.read_table(REPO / "data" / "synthetic" / "recibidas.csv")
        result = Phase1Pipeline.run(REPO, "client_demo", context, issued, received, SALT)
        assert result["ok"] is False
        assert result["code"] == "DUPLICATE_INVOICE"

    @pytest.mark.parametrize(
        "patch",
        [
            {"jurisdiction": "ES-CANARIAS"},
            {"jurisdiction": "ES-PV"},
            {"jurisdiction": "ES-NC"},
            {"irpf_estimation": "objetiva"},
            {"has_employees": True},
            {"prorrata": True},
            {"entity_type": "sl"},
            {"oss_ioss": True},
        ],
    )
    def test_out_of_scope_is_fail_closed(self, patch: dict) -> None:
        context = load_context()
        context.update(patch)
        result = Phase1Pipeline.run(REPO, "client_demo", context, [], [], SALT)
        assert result["ok"] is False
        assert result["code"] == "OUT_OF_SCOPE"
        assert "boxes" not in result

    def test_scope_guard_direct(self) -> None:
        context = load_context()
        context["jurisdiction"] = "ES-CANARIAS"
        rejection = ScopeGuard.evaluate(context)
        assert rejection is not None
        assert rejection["status"] == "OUT_OF_SCOPE"

    def test_client_alias_rejects_tax_ids(self) -> None:
        with pytest.raises(ValueError):
            ClientAlias.validate("12345678Z")
        with pytest.raises(SystemExit):
            Phase1Cli.main(["--client", "12345678Z", "--repo-root", str(REPO)])

    def test_cross_client_isolation(self, tmp_path: Path) -> None:
        repo = tmp_path
        (repo / "workspace" / "clients" / "client_a").mkdir(parents=True)
        (repo / "workspace" / "clients" / "client_b").mkdir(parents=True)
        (repo / "workspace" / "clients" / "client_b" / "secret.txt").write_text("no", encoding="utf-8")
        with pytest.raises(PermissionError):
            AliasWorkspace.refuse_cross_client(
                "client_a",
                repo / "workspace" / "clients" / "client_b" / "secret.txt",
                repo,
            )

    def test_counterparty_hash_is_stable(self) -> None:
        first = CounterpartyHasher.digest("SYN-CLI-001", SALT)
        second = CounterpartyHasher.digest("SYN-CLI-001", SALT)
        assert first == second
        assert len(first) == 64

    def test_reta_bracket_2026(self) -> None:
        result = RetaProjector.project("1500.00", REPO, 2026)
        assert result["table"] == "general"
        assert result["tramo"] == 2
        assert result["base_min_eur"] == "960.78"
        assert result["cuota_min_orientativa_eur"] == "302.65"

    def test_cli_demo_exit_zero(self) -> None:
        assert Phase1Cli.main(["demo", "--repo-root", str(REPO)]) == 0
        shutil.rmtree(REPO / "workspace" / "clients" / "client_demo", ignore_errors=True)
