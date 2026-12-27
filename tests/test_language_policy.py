from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

SKIP_SUFFIXES = {".png", ".jpg", ".pyc"}
LICENSE_FILES = {"LICENSE-MIT", "LICENSE-APACHE"}
CATALAN_MARKERS = (
    "README.ca.md",
    "català",
    "aquest repositori",
    "aquesta ",
    "fitxer",
    "esborrany",
    "despatx",
    "llicència",
    "Carrer",
    "Plaça",
    "Passeig",
    "Camí",
)


class TestLanguagePolicy:
    def test_catalan_readme_is_absent(self) -> None:
        assert not (REPO / "README.ca.md").exists()

    def test_language_policy_is_documented(self) -> None:
        agents = (REPO / "AGENTS.md").read_text(encoding="utf-8")
        contributing = (REPO / "CONTRIBUTING.md").read_text(encoding="utf-8")
        assert "español" in agents.lower() or "castellano" in agents.lower()
        assert "español" in contributing.lower() or "castellano" in contributing.lower()
        assert "inglés" in contributing.lower() or "ingles" in contributing.lower()

    def test_repository_text_has_no_catalan_markers(self) -> None:
        offenders = []
        for path in REPO.rglob("*"):
            if not path.is_file():
                continue
            if any(part in {".git", ".pytest_cache", "__pycache__"} for part in path.parts):
                continue
            if path.suffix in SKIP_SUFFIXES:
                continue
            if path.name in LICENSE_FILES or path.name == "test_language_policy.py":
                continue
            text = path.read_text(encoding="utf-8")
            lowered = text.lower()
            for marker in CATALAN_MARKERS:
                if marker.lower() in lowered or marker in text:
                    offenders.append(f"{path.relative_to(REPO)}:{marker}")
        assert offenders == []

    def test_root_docs_are_spanish(self) -> None:
        readme = (REPO / "README.md").read_text(encoding="utf-8")
        assert "español" in readme.lower() or "castellano" in readme.lower()
        assert "Tu copiloto" in readme
        skill = (REPO / "SKILL.md").read_text(encoding="utf-8")
        assert "Propósito" in skill
        assert "Load only" not in skill
