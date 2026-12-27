import json
import shutil
from pathlib import Path

import yaml
from airlock.salt import SaltStore
from openprocedures_es.engine.classify import ExpenseClassifier
from openprocedures_es.engine.ingest import InvoiceIngest
from openprocedures_es.engine.models import Phase1Models
from openprocedures_es.engine.pipeline import Phase1Pipeline
from openprocedures_es.engine.reta import AutonomoSlSimulator, RetaProjector
from openprocedures_es.engine.rules import RulesCatalog

REPO = Path(__file__).resolve().parents[1]
SALT = SaltStore.DEMO_SALT
RULES = REPO / "rules" / "2026-2027"


def load_yaml(name: str) -> dict:
    return yaml.safe_load((RULES / name).read_text(encoding="utf-8"))


def load_context() -> dict:
    return json.loads((REPO / "data" / "synthetic" / "business_context.json").read_text(encoding="utf-8"))


class TestVerificationMatrix:
    def test_verified_rule_files_have_official_citations(self) -> None:
        verified_files = (
            "vat.yaml",
            "modelo_303.yaml",
            "modelo_130.yaml",
            "modelo_111.yaml",
            "modelo_115.yaml",
            "modelo_347.yaml",
            "modelo_349.yaml",
            "reta_2026.yaml",
            "calendar.yaml",
            "rounding.yaml",
            "expenses.yaml",
        )
        for name in verified_files:
            data = load_yaml(name)
            assert data["verification_status"] == "verified"
            citations = data.get("citations") or []
            assert citations, name
            for item in citations:
                assert item.get("source")
                assert item.get("url")
                assert item.get("accessed") == "2026-12-27"
                assert item["url"].startswith("https://")

    def test_nested_verified_blocks_have_citations(self) -> None:
        irpf = load_yaml("irpf.yaml")
        for key in ("modelo_130_rate", "minoracion_130"):
            assert irpf[key]["verification_status"] == "verified"
            assert irpf[key]["citations"]
        gdj = irpf["gastos_dificil_justificacion"]
        for key in ("2026", "2026_pagos_1t_3t", "2027"):
            assert gdj[key]["verification_status"] == "verified"
            assert gdj[key]["citations"]
        retentions = load_yaml("retentions.yaml")
        assert retentions["professional"]["citations"]
        assert retentions["rent_urban"]["citations"]
        modelo_115 = load_yaml("modelo_115.yaml")
        assert modelo_115["exemptions"]["verification_status"] == "verified"
        assert modelo_115["exemptions"]["automatic_application"] is False
        modelo_347 = load_yaml("modelo_347.yaml")
        assert modelo_347["record_design"]["verification_status"] == "verified"
        modelo_349 = load_yaml("modelo_349.yaml")
        assert modelo_349["periodicity"]["verification_status"] == "verified"

    def test_unverified_items_stay_unverified(self) -> None:
        modelo_036 = load_yaml("modelo_036.yaml")
        assert modelo_036["verification_status"] == "unverified"
        assert modelo_036["phase1_boxes"]["verification_status"] == "verified"
        reta = load_yaml("reta_2026.yaml")
        assert reta["reta_2027"]["verification_status"] == "unverified"
        matrix = (REPO / "VERIFICATION.md").read_text(encoding="utf-8")
        assert "unverified" in matrix
        assert "RETA 2027" in matrix
        assert "impreso 036" in matrix.lower() or "036 completo" in matrix

    def test_gdj_2026_first_quarter_uses_general_rule(self) -> None:
        context = load_context()
        issued = [
            {
                "fecha": "2026-01-10",
                "serie": "A",
                "numero": "1",
                "nif_contraparte": "SYN-CLI-001",
                "base": "10000.00",
                "tipo_iva": "0.21",
                "cuota": "2100.00",
            }
        ]
        result = Phase1Pipeline.run(REPO, "client_demo", context, issued, [], SALT)
        rule = result["output"]["modelo_130"]["gastos_dificil_justificacion_rule"]
        assert rule["rate"] == "0.05"
        assert rule["annual_cap"] == "2000.00"
        assert result["output"]["modelo_130"]["gastos_dificil_justificacion"] == "500.00"
        shutil.rmtree(REPO / "workspace" / "clients" / "client_demo", ignore_errors=True)

    def test_gdj_2026_fourth_quarter_uses_increased_rule(self) -> None:
        context = load_context()
        context["period"] = "4T"
        issued = [
            {
                "fecha": "2026-10-10",
                "serie": "A",
                "numero": "1",
                "nif_contraparte": "SYN-CLI-001",
                "base": "10000.00",
                "tipo_iva": "0.21",
                "cuota": "2100.00",
            }
        ]
        result = Phase1Pipeline.run(REPO, "client_demo", context, issued, [], SALT)
        rule = result["output"]["modelo_130"]["gastos_dificil_justificacion_rule"]
        assert rule["rate"] == "0.10"
        assert rule["annual_cap"] == "3000.00"
        assert result["output"]["modelo_130"]["gastos_dificil_justificacion"] == "1000.00"
        shutil.rmtree(REPO / "workspace" / "clients" / "client_demo", ignore_errors=True)

    def test_gdj_2027_uses_general_rule(self) -> None:
        context = load_context()
        context["fiscal_year"] = 2027
        context["period"] = "1T"
        issued = [
            {
                "fecha": "2027-01-10",
                "serie": "A",
                "numero": "1",
                "nif_contraparte": "SYN-CLI-001",
                "base": "10000.00",
                "tipo_iva": "0.21",
                "cuota": "2100.00",
            }
        ]
        result = Phase1Pipeline.run(REPO, "client_demo", context, issued, [], SALT)
        rule = result["output"]["modelo_130"]["gastos_dificil_justificacion_rule"]
        assert rule["rate"] == "0.05"
        assert result["output"]["reta_projection"]["verification_status"] == "unverified"
        shutil.rmtree(REPO / "workspace" / "clients" / "client_demo", ignore_errors=True)

    def test_reta_2026_includes_cese_and_formacion(self) -> None:
        result = RetaProjector.project("1500.00", REPO, 2026)
        assert result["base_min_eur"] == "960.78"
        assert result["cuota_min_orientativa_eur"] == "302.65"
        pending = RetaProjector.project("1500.00", REPO, 2027)
        assert pending["verification_status"] == "unverified"
        assert "cuota_min_orientativa_eur" not in pending

    def test_036_phase1_boxes_are_suggested_but_form_stays_unverified(self) -> None:
        context = load_context()
        result = Phase1Models.modelo_036(context, REPO)
        assert result["verification_status"] == "unverified"
        assert result["phase1_boxes"]["verification_status"] == "verified"
        assert "510" in result["phase1_boxes"]["suggested"]
        assert "701" in result["phase1_boxes"]["suggested"]
        assert "702" in result["phase1_boxes"]["suggested"]

    def test_115_exemptions_are_not_applied_automatically(self) -> None:
        received = InvoiceIngest.prepare(
            [
                {
                    "fecha": "2026-01-10",
                    "serie": "R",
                    "numero": "1",
                    "nif_contraparte": "SYN-ARR-001",
                    "base": "200.00",
                    "tipo_iva": "0.21",
                    "cuota": "42.00",
                    "categoria": "alquiler",
                    "retencion": "38.00",
                }
            ],
            SALT,
            "recibidas",
        )["records"]
        result = Phase1Models.modelo_115(received, 2026, "1T", REPO)
        assert result["boxes"]["02"] == "200.00"
        assert result["boxes"]["03"] == "38.00"
        assert any("900" in item for item in result["review"])
        assert result["verification_status"] == "verified"

    def test_347_includes_quarterly_breakdown_and_suggested_keys(self) -> None:
        issued = InvoiceIngest.prepare(
            [
                {
                    "fecha": "2026-02-10",
                    "serie": "A",
                    "numero": "1",
                    "nif_contraparte": "SYN-CLI-001",
                    "base": "4000.00",
                    "tipo_iva": "0.21",
                    "cuota": "840.00",
                }
            ],
            SALT,
            "emitidas",
        )["records"]
        result = Phase1Models.modelo_347(issued, [], 2026, REPO)
        assert result["record_design_verified"] is True
        assert result["file_generation"] is False
        party = result["counterparties"][0]
        assert party["claves_sugeridas"] == ["B"]
        assert party["desglose_trimestral"]["1T"] == "4840.00"

    def test_yellow_expenses_still_require_human_review(self) -> None:
        classified = ExpenseClassifier.classify({"categoria": "vehiculo"}, REPO)
        assert classified["risk_level"] == "yellow"
        assert classified["auto_deductible"] is False
        assert classified["requires_human_review"] is True
        red = ExpenseClassifier.classify({"categoria": "multa"}, REPO)
        assert red["risk_level"] == "red"
        assert red["auto_deductible"] is False

    def test_autonomo_vs_sl_simulator_stays_unverified(self) -> None:
        result = AutonomoSlSimulator.compare("18000.00", REPO)
        assert result["verification_status"] == "unverified"
        assert result["sl"]["in_scope"] is False

    def test_rules_catalog_collects_nested_citations(self) -> None:
        citations = RulesCatalog.citations(REPO)
        assert any("sexagésima séptima" in item for item in citations)
        assert any("artículo 37" in item.lower() or "Artículo 37" in item for item in citations)
