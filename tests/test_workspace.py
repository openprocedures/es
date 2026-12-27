from pathlib import Path

import pytest

from airlock.workspace import ClientWorkspace

SALT = "test-salt-value-16"
IDENTIFIER = "12345678Z"


class TestClientWorkspace:
    def test_hash_is_sha256_of_identifier_plus_salt(self) -> None:
        import hashlib

        expected = hashlib.sha256(f"{IDENTIFIER}{SALT}".encode("utf-8")).hexdigest()
        assert ClientWorkspace.client_hash(IDENTIFIER, SALT) == expected
        assert ClientWorkspace.client_hash("12345678-Z", SALT) == expected

    def test_nie_and_cif_are_accepted(self) -> None:
        assert len(ClientWorkspace.client_hash("X1234567L", SALT)) == 64
        assert len(ClientWorkspace.client_hash("A12345674", SALT)) == 64

    def test_path_escape_is_rejected(self, tmp_path: Path) -> None:
        client = tmp_path / "client"
        client.mkdir()
        with pytest.raises(PermissionError):
            ClientWorkspace.confine(client, "../outside.txt")
        with pytest.raises(PermissionError):
            ClientWorkspace.write_text(client, "../outside.txt", "nope")

    def test_symlink_escape_is_rejected(self, tmp_path: Path) -> None:
        client = tmp_path / "client"
        outside = tmp_path / "outside"
        client.mkdir()
        outside.mkdir()
        (outside / "secret.txt").write_text("secret", encoding="utf-8")
        (client / "link").symlink_to(outside)
        with pytest.raises(PermissionError):
            ClientWorkspace.read_text(client, "link/secret.txt")

    def test_missing_salt_is_rejected(self, tmp_path: Path) -> None:
        with pytest.raises(ValueError):
            ClientWorkspace.load_salt(tmp_path, environ={})
