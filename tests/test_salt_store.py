import os
import stat
from pathlib import Path

from airlock.counterparty import CounterpartyHasher
from airlock.salt import SaltStore


class FakeKeyring:
    """Keyring en memoria para probar continuidad sin el llavero del sistema."""

    def __init__(self, available: bool = True) -> None:
        self.available = available
        self.store: dict[tuple[str, str], str] = {}

    def get_password(self, service: str, user: str) -> str | None:
        if not self.available:
            raise RuntimeError("keyring unavailable")
        return self.store.get((service, user))

    def set_password(self, service: str, user: str, value: str) -> None:
        if not self.available:
            raise RuntimeError("keyring unavailable")
        self.store[(service, user)] = value


class TestSaltStore:
    def setup_method(self) -> None:
        self._previous = SaltStore.keyring_impl

    def teardown_method(self) -> None:
        SaltStore.keyring_impl = self._previous

    def test_working_keyring_does_not_create_salt_file(self, tmp_path: Path) -> None:
        SaltStore.keyring_impl = FakeKeyring(available=True)
        salt = SaltStore.load_or_create(demo=False, environ={}, home=tmp_path)
        assert len(salt) >= SaltStore.MIN_LENGTH
        assert SaltStore.keyring_impl.get_password(SaltStore.KEYRING_SERVICE, SaltStore.KEYRING_USER) == salt
        assert not SaltStore.fallback_path(tmp_path).exists()
        again = SaltStore.load_or_create(demo=False, environ={}, home=tmp_path)
        assert again == salt
        assert not SaltStore.fallback_path(tmp_path).exists()

    def test_unavailable_keyring_creates_mode_600_fallback(self, tmp_path: Path) -> None:
        SaltStore.keyring_impl = FakeKeyring(available=False)
        salt = SaltStore.load_or_create(demo=False, environ={}, home=tmp_path)
        path = SaltStore.fallback_path(tmp_path)
        assert path.is_file()
        assert path.read_text(encoding="utf-8").strip() == salt
        mode = stat.S_IMODE(path.stat().st_mode)
        assert mode == (stat.S_IRUSR | stat.S_IWUSR)
        again = SaltStore.load_or_create(demo=False, environ={}, home=tmp_path)
        assert again == salt

    def test_existing_fallback_migrates_into_keyring_for_continuity(self, tmp_path: Path) -> None:
        SaltStore.keyring_impl = FakeKeyring(available=False)
        original = SaltStore.load_or_create(demo=False, environ={}, home=tmp_path)
        SaltStore.keyring_impl = FakeKeyring(available=True)
        restored = SaltStore.load_or_create(demo=False, environ={}, home=tmp_path)
        assert restored == original
        assert SaltStore.keyring_impl.get_password(SaltStore.KEYRING_SERVICE, SaltStore.KEYRING_USER) == original

    def test_sha256_counterparty_hash_stays_stable_across_loads(self, tmp_path: Path) -> None:
        SaltStore.keyring_impl = FakeKeyring(available=True)
        first = SaltStore.load_or_create(demo=False, environ={}, home=tmp_path)
        second = SaltStore.load_or_create(demo=False, environ={}, home=tmp_path)
        assert CounterpartyHasher.digest("SYN-CLI-001", first) == CounterpartyHasher.digest(
            "SYN-CLI-001", second
        )
        assert len(CounterpartyHasher.digest("SYN-CLI-001", first)) == 64

    def test_env_override_does_not_touch_keyring_or_file(self, tmp_path: Path) -> None:
        SaltStore.keyring_impl = FakeKeyring(available=True)
        salt = SaltStore.load_or_create(
            demo=False,
            environ={SaltStore.ENV_NAME: "ci-override-salt-16"},
            home=tmp_path,
        )
        assert salt == "ci-override-salt-16"
        assert SaltStore.keyring_impl.store == {}
        assert not SaltStore.fallback_path(tmp_path).exists()
        assert os.environ.get("UNUSED_FOR_TEST") is None
