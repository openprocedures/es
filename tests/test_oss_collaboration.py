from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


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

        assert "Fork" in contributing or "fork" in contributing
        assert "AI-assisted" in contributing
        assert "real client data" in contributing
        assert "Decision-making" in governance
        assert "Releases and versioning" in governance
        assert "scaffold" in governance
        assert "private vulnerability reporting" in security.lower() or "Private vulnerability reporting" in security
        assert "Discussions" in support
        assert "real client data" in conduct or "real personal or tax data" in conduct

    def test_ci_workflow_keeps_required_check_and_hardens_permissions(self) -> None:
        workflow = (REPO / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        assert "scaffold:" in workflow
        assert "pull_request:" in workflow
        assert "branches:" in workflow
        assert "- main" in workflow
        assert "pull_request_target" not in workflow
        assert "permissions:" in workflow
        assert "contents: read" in workflow
        assert "actions/checkout@11d5960a326750d5838078e36cf38b85af677262" in workflow
        assert "actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065" in workflow
        assert "persist-credentials: false" in workflow
        assert "uses: actions/checkout@v4" not in workflow
        assert "uses: actions/setup-python@v5" not in workflow

    def test_codeql_and_dependabot_are_present(self) -> None:
        codeql = (REPO / ".github" / "workflows" / "codeql.yml").read_text(encoding="utf-8")
        dependabot = (REPO / ".github" / "dependabot.yml").read_text(encoding="utf-8")
        assert "pull_request:" in codeql
        assert "- main" in codeql
        assert "pull_request_target" not in codeql
        assert "github/codeql-action/init@536ab0cf61cdc964bbc218ac93b5274e7c297b2c" in codeql
        assert "package-ecosystem: pip" in dependabot
        assert "package-ecosystem: github-actions" in dependabot
