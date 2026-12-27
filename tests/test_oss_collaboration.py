import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
USES_RE = re.compile(r"^\s*uses:\s*([^\s#]+)", re.MULTILINE)
FULL_SHA_RE = re.compile(r"^[^@\s]+@[0-9a-f]{40}$")
UNPINNED_TAG_RE = re.compile(r"uses:\s*\S+@v\d+(?:\.\d+)*\s*$", re.MULTILINE)


class ActionPin:
    """Comprueba que las acciones de GitHub están fijadas a un SHA completo."""

    @staticmethod
    def uses_entries(workflow_text: str) -> list[str]:
        return [match.group(1) for match in USES_RE.finditer(workflow_text)]

    @staticmethod
    def assert_full_sha_pins(workflow_text: str) -> None:
        entries = ActionPin.uses_entries(workflow_text)
        assert entries, "el workflow debe declarar al menos una acción"
        offenders = [entry for entry in entries if not FULL_SHA_RE.match(entry)]
        assert offenders == []
        assert UNPINNED_TAG_RE.search(workflow_text) is None


class TestOssCollaboration:
    def test_codeowners_names_maintainer(self) -> None:
        text = (REPO / ".github" / "CODEOWNERS").read_text(encoding="utf-8")
        assert "@acrespillo" in text

    def test_collaboration_docs_cover_required_topics(self) -> None:
        contributing = (REPO / "CONTRIBUTING.md").read_text(encoding="utf-8")
        governance = (REPO / "GOVERNANCE.md").read_text(encoding="utf-8")
        security = (REPO / "SECURITY.md").read_text(encoding="utf-8")
        support = (REPO / "SUPPORT.md").read_text(encoding="utf-8")
        conduct = (REPO / "CODE_OF_CONDUCT.md").read_text(encoding="utf-8")

        assert "fork" in contributing.lower()
        assert "asistidas por IA" in contributing or "asistente" in contributing.lower()
        assert "datos reales de clientes" in contributing
        assert "Toma de decisiones" in governance
        assert "Publicaciones y versionado" in governance
        assert "scaffold" in governance
        assert "informes privados de vulnerabilidades" in security.lower()
        assert "Discussions" in support or "Debates" in support
        assert "datos reales de clientes" in conduct or "datos personales o fiscales reales" in conduct

    def test_ci_workflow_keeps_required_check_and_hardens_permissions(self) -> None:
        workflow = (REPO / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        assert "scaffold:" in workflow
        assert "pull_request:" in workflow
        assert "branches:" in workflow
        assert "- main" in workflow
        assert "pull_request_target" not in workflow
        assert "permissions:" in workflow
        assert "contents: read" in workflow
        assert "persist-credentials: false" in workflow
        assert "python -m ruff check" in workflow
        assert "python -m mypy" in workflow
        ActionPin.assert_full_sha_pins(workflow)

    def test_codeql_and_dependabot_are_present(self) -> None:
        codeql = (REPO / ".github" / "workflows" / "codeql.yml").read_text(encoding="utf-8")
        dependabot = (REPO / ".github" / "dependabot.yml").read_text(encoding="utf-8")
        assert "pull_request:" in codeql
        assert "- main" in codeql
        assert "pull_request_target" not in codeql
        ActionPin.assert_full_sha_pins(codeql)
        assert "package-ecosystem: pip" in dependabot
        assert "package-ecosystem: github-actions" in dependabot
        assert "versioning-strategy: increase-if-necessary" in dependabot
        assert "github/codeql-action*" in dependabot
        assert "codeql-action:" in dependabot
