import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PATH_TOKEN_RE = re.compile(r"[0-9A-Za-zÁÉÍÓÚÜÑáéíóúüñÀÈÌÒÙàèìòùÇç]+")

SKIP_DIR_NAMES = {".git", ".pytest_cache", "__pycache__", ".mypy_cache", ".venv", "venv"}
SKIP_SUFFIXES = {".png", ".jpg", ".pyc", ".xlsx", ".xls", ".zip", ".pdf", ".whl"}
LICENSE_FILES = {"LICENSE-MIT", "LICENSE-APACHE"}
CONTENT_SCAN_SKIP_FILES = LICENSE_FILES | {"test_language_policy.py"}

# Marcadores de contenido. Se conservan los de la comprobación anterior y se amplían.
CATALAN_CONTENT_MARKERS = (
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
    "bones pràctiques",
    "bones practiques",
    "pràctiques",
    "activitats",
    "empleats",
    "signatura",
    "finques",
    "operacions",
    "reducció",
    "guia_bones",
    "registre_activitats",
    "annex_transparencia",
    "politica_draft_only_i_signatura",
    "inici_activitat",
    "operacions_triangulars",
    "l·l",
)

# Tokens de nombres de archivo o directorio. Cubren los casos que la comprobación
# anterior no detectó, incluidos los listados en la incidencia.
CATALAN_PATH_TOKENS = (
    "readme.ca.md",
    "registre",
    "activitats",
    "activitat",
    "bones",
    "practiques",
    "pràctiques",
    "empleats",
    "annex",
    "signatura",
    "finques",
    "inici",
    "reduccio",
    "reducció",
    "operacions",
    "triangulars",
    "catala",
    "català",
    "despatx",
    "esborrany",
    "fitxer",
    "llicencia",
    "llicència",
)

PREVIOUS_CATALAN_PATHS = (
    "compliance/01_registre_activitats_rgpd.md",
    "compliance/02_guia_bones_practiques_empleats.md",
    "compliance/03_annex_transparencia_eu_ai_act.md",
    "compliance/04_politica_draft_only_i_signatura.md",
    "procedures/finques",
    "procedures/finques/lph-cccat",
    "tests/cases/130_inici_activitat_reduccio.json",
    "tests/cases/349_operacions_triangulars.json",
    "README.ca.md",
)

SPANISH_REPLACEMENT_PATHS = (
    "compliance/01_registro_actividades_rgpd.md",
    "compliance/02_guia_buenas_practicas_empleados.md",
    "compliance/03_anexo_transparencia_eu_ai_act.md",
    "compliance/04_politica_draft_only_y_firma.md",
    "procedures/fincas/lph-cccat",
    "tests/cases/130_inicio_actividad_reduccion.json",
    "tests/cases/349_operaciones_triangulares.json",
)


class LanguagePolicy:
    """Recorre el repositorio y detecta catalán en nombres y contenidos."""

    @staticmethod
    def should_skip(path: Path) -> bool:
        return any(part in SKIP_DIR_NAMES for part in path.parts)

    @staticmethod
    def iter_paths() -> list[Path]:
        found: list[Path] = []
        for path in REPO.rglob("*"):
            if LanguagePolicy.should_skip(path):
                continue
            found.append(path)
        return found

    @staticmethod
    def path_tokens(relative: str) -> set[str]:
        return {token.lower() for token in PATH_TOKEN_RE.findall(relative)}

    @staticmethod
    def path_offenders() -> list[str]:
        offenders: list[str] = []
        catalan_tokens = {token.lower() for token in CATALAN_PATH_TOKENS}
        for path in LanguagePolicy.iter_paths():
            relative = path.relative_to(REPO).as_posix()
            if path.name.lower() == "readme.ca.md":
                offenders.append(f"{relative}:README.ca.md")
            matched = LanguagePolicy.path_tokens(relative) & catalan_tokens
            for token in sorted(matched):
                offenders.append(f"{relative}:{token}")
        return offenders

    @staticmethod
    def content_offenders() -> list[str]:
        offenders: list[str] = []
        for path in LanguagePolicy.iter_paths():
            if not path.is_file():
                continue
            if path.suffix in SKIP_SUFFIXES:
                continue
            if path.name in CONTENT_SCAN_SKIP_FILES:
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            lowered = text.lower()
            relative = path.relative_to(REPO).as_posix()
            for marker in CATALAN_CONTENT_MARKERS:
                if marker.lower() in lowered or marker in text:
                    offenders.append(f"{relative}:{marker}")
            if re.search(r"reduccio(?!n)", lowered):
                offenders.append(f"{relative}:reduccio")
        return offenders


class TestLanguagePolicy:
    def test_catalan_readme_is_absent(self) -> None:
        assert not (REPO / "README.ca.md").exists()

    def test_language_policy_is_documented(self) -> None:
        agents = (REPO / "AGENTS.md").read_text(encoding="utf-8")
        contributing = (REPO / "CONTRIBUTING.md").read_text(encoding="utf-8")
        assert "español" in agents.lower() or "castellano" in agents.lower()
        assert "español" in contributing.lower() or "castellano" in contributing.lower()
        assert "inglés" in contributing.lower() or "ingles" in contributing.lower()
        assert "nombres de archivos" in agents.lower()
        assert "nombres de archivos" in contributing.lower()

    def test_repository_text_has_no_catalan_markers(self) -> None:
        assert LanguagePolicy.content_offenders() == []

    def test_repository_paths_have_no_catalan_tokens(self) -> None:
        assert LanguagePolicy.path_offenders() == []

    def test_previous_catalan_paths_are_gone(self) -> None:
        remaining = [relative for relative in PREVIOUS_CATALAN_PATHS if (REPO / relative).exists()]
        assert remaining == []

    def test_path_scanner_detects_previous_catalan_names(self) -> None:
        catalan_tokens = {token.lower() for token in CATALAN_PATH_TOKENS}
        undetected = []
        for relative in PREVIOUS_CATALAN_PATHS:
            if relative == "README.ca.md":
                continue
            matched = LanguagePolicy.path_tokens(relative) & catalan_tokens
            if not matched:
                undetected.append(relative)
        assert undetected == []

    def test_spanish_replacement_paths_exist(self) -> None:
        missing = [relative for relative in SPANISH_REPLACEMENT_PATHS if not (REPO / relative).exists()]
        assert missing == []

    def test_root_docs_are_spanish(self) -> None:
        readme_en = (REPO / "README.md").read_text(encoding="utf-8")
        assert "OpenProcedures Spain" in readme_en
        assert "Draft-Only" in readme_en
        readme = (REPO / "README.es.md").read_text(encoding="utf-8")
        assert "español" in readme.lower() or "castellano" in readme.lower()
        skill = (REPO / "SKILL.md").read_text(encoding="utf-8")
        assert "Propósito" in skill
        assert "Load only" not in skill
        for relative in (
            "README.es.md",
            "compliance/01_registro_actividades_rgpd.md",
            "compliance/02_guia_buenas_practicas_empleados.md",
            "compliance/03_anexo_transparencia_eu_ai_act.md",
            "compliance/04_politica_draft_only_y_firma.md",
        ):
            text = (REPO / relative).read_text(encoding="utf-8")
            assert "01_registre_activitats_rgpd.md" not in text
            assert "02_guia_bones_practiques_empleats.md" not in text
            assert "03_annex_transparencia_eu_ai_act.md" not in text
            assert "04_politica_draft_only_i_signatura.md" not in text
