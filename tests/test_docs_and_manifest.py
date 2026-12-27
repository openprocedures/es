import json
from pathlib import Path

from jsonschema import Draft7Validator

REPO = Path(__file__).resolve().parents[1]

REQUIRED_DOCS = [
    "AGENTS.md",
    "SKILL.md",
    "llms.txt",
    "manifest.json",
    "LICENSE",
    "LICENSE-MIT",
    "LICENSE-APACHE",
    "README.md",
    "README.es.md",
    "CONTRIBUTING.md",
    "GOVERNANCE.md",
    "SECURITY.md",
    "CODE_OF_CONDUCT.md",
    "SUPPORT.md",
    ".github/CODEOWNERS",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/dependabot.yml",
    ".github/ISSUE_TEMPLATE/config.yml",
    ".github/ISSUE_TEMPLATE/bug_report.yml",
    ".github/ISSUE_TEMPLATE/procedure_case.yml",
    ".github/ISSUE_TEMPLATE/documentation.yml",
    ".github/workflows/ci.yml",
    ".github/workflows/codeql.yml",
    ".well-known/mcp.json",
    "compliance/01_registro_actividades_rgpd.md",
    "compliance/02_guia_buenas_practicas_empleados.md",
    "compliance/03_anexo_transparencia_eu_ai_act.md",
    "compliance/04_politica_draft_only_y_firma.md",
    "airlock/README.md",
    "playbooks/modelo-036.md",
    "playbooks/modelo-303.md",
    "playbooks/modelo-130.md",
    "playbooks/modelo-111.md",
    "playbooks/modelo-115.md",
    "playbooks/modelo-347.md",
    "playbooks/modelo-349.md",
    "playbooks/certificados-telematicos.md",
    "airlock/patterns_es.yaml",
    "airlock/vault_policy.json",
    "procedures/fiscal/aeat/036/PROCEDURE.md",
    "procedures/fiscal/aeat/036/SKILL.md",
    "procedures/fiscal/aeat/303/PROCEDURE.md",
    "procedures/fiscal/aeat/303/SKILL.md",
    "procedures/fiscal/aeat/130/PROCEDURE.md",
    "procedures/fiscal/aeat/130/SKILL.md",
    "procedures/fiscal/aeat/111/PROCEDURE.md",
    "procedures/fiscal/aeat/111/SKILL.md",
    "procedures/fiscal/aeat/115/PROCEDURE.md",
    "procedures/fiscal/aeat/115/SKILL.md",
    "procedures/fiscal/aeat/347/PROCEDURE.md",
    "procedures/fiscal/aeat/347/SKILL.md",
    "procedures/fiscal/aeat/349/PROCEDURE.md",
    "procedures/fiscal/aeat/349/SKILL.md",
    "procedures/fiscal/foral/ticketbai/PROCEDURE.md",
    "procedures/fiscal/foral/ticketbai/SKILL.md",
    "procedures/laboral/tgss-siltra/PROCEDURE.md",
    "procedures/laboral/tgss-siltra/SKILL.md",
    "procedures/mercantil/sociedades-200/PROCEDURE.md",
    "procedures/mercantil/sociedades-200/SKILL.md",
    "procedures/fincas/lph-cccat/PROCEDURE.md",
    "procedures/fincas/lph-cccat/SKILL.md",
    "integrations/a3_software/README.md",
    "integrations/sage/README.md",
    "integrations/holded/README.md",
    "integrations/diez_software/README.md",
    "integrations/aeat_boe_formats/README.md",
]


class TestDocsAndManifest:
    def test_required_documentation_exists_and_is_not_empty(self) -> None:
        missing = []
        empty = []
        for relative in REQUIRED_DOCS:
            path = REPO / relative
            if not path.is_file():
                missing.append(relative)
            elif path.stat().st_size == 0 or not path.read_text(encoding="utf-8").strip():
                empty.append(relative)
        assert missing == []
        assert empty == []

    def test_agents_opens_with_draft_only(self) -> None:
        text = (REPO / "AGENTS.md").read_text(encoding="utf-8")
        first_heading_block = text.split("## 2.", 1)[0]
        assert "Draft-Only" in first_heading_block
        assert text.lstrip().startswith("# AGENTS.md")

    def test_dual_license_texts_are_complete(self) -> None:
        license_text = (REPO / "LICENSE").read_text(encoding="utf-8")
        mit = (REPO / "LICENSE-MIT").read_text(encoding="utf-8")
        apache = (REPO / "LICENSE-APACHE").read_text(encoding="utf-8")
        assert "MIT AND Apache-2.0" in license_text
        assert "puede elegir cualquiera de las dos licencias" in license_text
        assert "Permission is hereby granted, free of charge" in mit
        assert "Apache License" in apache
        assert "Version 2.0, January 2004" in apache
        assert "END OF TERMS AND CONDITIONS" in apache
        for readme in ("README.md", "README.es.md"):
            content = (REPO / readme).read_text(encoding="utf-8")
            assert "MIT AND Apache-2.0" in content

    def test_manifest_declares_draft_only_and_honest_status(self) -> None:
        manifest = json.loads((REPO / "manifest.json").read_text(encoding="utf-8"))
        assert manifest["repository"]["execution_mode"] == "DRAFT_ONLY"
        assert manifest["repository"]["airlock_required"] is True
        assert manifest["repository"]["pii_retention"] == "ZERO"
        assert manifest["repository"]["license"] == "MIT AND Apache-2.0"
        assert manifest["normative_status"]["liability_backed"] is False
        for entry in manifest["capabilities"]["local_oss_procedures"]:
            assert entry["status"] in {"scaffold", "phase1"}
        for entry in manifest["capabilities"]["placeholder_procedures"]:
            assert entry["status"] == "placeholder"
        paid = manifest["capabilities"]["paid_extensions_x402"]
        assert paid["preflight_required"] is True
        assert paid["preflight_status"] == 422

    def test_all_json_schemas_are_valid(self) -> None:
        schemas = list(REPO.glob("procedures/**/*.schema.json"))
        assert schemas
        for path in schemas:
            schema = json.loads(path.read_text(encoding="utf-8"))
            Draft7Validator.check_schema(schema)

    def test_salt_is_not_committed(self) -> None:
        forbidden = [
            REPO / "workspace" / ".local_salt",
            REPO / ".local_salt",
        ]
        for path in forbidden:
            assert not path.exists()
        gitignore = (REPO / ".gitignore").read_text(encoding="utf-8")
        assert "workspace/.local_salt" in gitignore
        assert "workspace/clients/**" in gitignore

    def test_mcp_descriptor_has_no_submission_capability(self) -> None:
        descriptor = json.loads((REPO / ".well-known" / "mcp.json").read_text(encoding="utf-8"))
        assert descriptor["submission_capability"] is False
        assert descriptor["execution_mode"] == "DRAFT_ONLY"
        tool_names = {tool["name"] for tool in descriptor["tools"]}
        assert "submit_filing" not in tool_names
