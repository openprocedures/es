from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CODE_GLOBS = [
    "airlock/*.py",
    "openprocedures_es/*.py",
    "normative/scripts/*.py",
]
FORBIDDEN = (
    "urllib.request",
    "http.client",
    "requests.",
    "httpx.",
    "socket.create_connection",
    "sede.agenciatributaria",
    "www.agenciatributaria",
)


class TestNoNetworkOrSubmission:
    def test_local_code_has_no_network_clients(self) -> None:
        offenders = []
        for pattern in CODE_GLOBS:
            for path in REPO.glob(pattern):
                text = path.read_text(encoding="utf-8")
                for needle in FORBIDDEN:
                    if needle in text:
                        offenders.append(f"{path.relative_to(REPO)}:{needle}")
        assert offenders == []
