"""One-time first super admin from BOOTSTRAP_ADMIN_* settings (made-up test values)."""
from app import config, users, web


def _fresh(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA_DIR", tmp_path / "data")
    monkeypatch.setattr(config, "LOG_DIR", tmp_path / "logs")
    users.init_db()


def _admins():
    return [u["csp_code"] for u in users.list_users() if u["role"] == "admin"]


def test_creates_admin_when_none_exists(tmp_path, monkeypatch):
    _fresh(tmp_path, monkeypatch)
    monkeypatch.setattr(config, "BOOTSTRAP_ADMIN_CODE", "boot1")
    monkeypatch.setattr(config, "BOOTSTRAP_ADMIN_PASSWORD", "testpass123")
    monkeypatch.setattr(config, "BOOTSTRAP_ADMIN_NAME", "Test Admin")
    web._bootstrap_admin()
    assert _admins() == ["BOOT1"]
    assert users.authenticate("BOOT1", "testpass123")["role"] == "admin"


def test_does_nothing_without_both_settings(tmp_path, monkeypatch):
    _fresh(tmp_path, monkeypatch)
    monkeypatch.setattr(config, "BOOTSTRAP_ADMIN_CODE", "boot1")
    monkeypatch.setattr(config, "BOOTSTRAP_ADMIN_PASSWORD", "")
    web._bootstrap_admin()
    assert _admins() == []


def test_weak_password_is_refused_not_crashing(tmp_path, monkeypatch):
    _fresh(tmp_path, monkeypatch)
    monkeypatch.setattr(config, "BOOTSTRAP_ADMIN_CODE", "boot1")
    monkeypatch.setattr(config, "BOOTSTRAP_ADMIN_PASSWORD", "onlyletters")
    web._bootstrap_admin()
    assert _admins() == []


def test_startup_never_replaces_an_existing_admin(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    _fresh(tmp_path, monkeypatch)
    users.create_admin("BOSS", "Admin", "adminpass1")
    monkeypatch.setattr(config, "BOOTSTRAP_ADMIN_CODE", "boot1")
    monkeypatch.setattr(config, "BOOTSTRAP_ADMIN_PASSWORD", "testpass123")
    with TestClient(web.app):
        pass
    assert _admins() == ["BOSS"]
