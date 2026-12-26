import sqlite3
import pytest
from fastapi.testclient import TestClient

import config.database as db
import main


@pytest.fixture()
def account_client(tmp_path, monkeypatch):
    test_db = tmp_path / "account_test.db"
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setattr(db, "DB_PATH", str(test_db))
    monkeypatch.setattr(main, "is_postgres", lambda: False)

    conn = sqlite3.connect(test_db)
    conn.execute("""
        CREATE TABLE users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT UNIQUE,
            password_hash TEXT,
            daily_goal_minutes INTEGER DEFAULT 180,
            sound_type VARCHAR(30) DEFAULT 'none',
            sound_volume INTEGER DEFAULT 50,
            bell_enabled BOOLEAN DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

    with TestClient(main.app) as client:
        yield client


def _register_and_login(client: TestClient, username: str, email: str, password: str):
    r = client.post("/register", data={"username": username, "email": email, "password": password}, follow_redirects=False)
    assert r.status_code == 302


def test_account_requires_login(account_client):
    assert account_client.get("/api/user/me").status_code == 401
    assert account_client.put("/api/user/username", json={"username": "newname"}).status_code == 401
    assert account_client.put(
        "/api/user/password",
        json={"current_password": "old", "new_password": "newpassword", "confirm_password": "newpassword"},
    ).status_code == 401
    r = account_client.get("/account", follow_redirects=False)
    assert r.status_code == 302 and r.headers["location"] == "/login"


def test_change_username_and_duplicate_blocked(account_client):
    _register_and_login(account_client, "other_user", "other@example.com", "secret123")
    account_client.get("/logout", follow_redirects=False)
    _register_and_login(account_client, "alice_user", "alice@example.com", "secret123")

    me = account_client.get("/api/user/me")
    assert me.status_code == 200
    assert me.json()["username"] == "alice_user"
    assert "password_hash" not in me.json()

    # Too short
    assert account_client.put("/api/user/username", json={"username": "ab"}).status_code == 400
    # Duplicate (case-insensitive)
    assert account_client.put("/api/user/username", json={"username": "OTHER_USER"}).status_code == 409
    # Valid change
    res = account_client.put("/api/user/username", json={"username": "alice_renamed"})
    assert res.status_code == 200
    assert res.json()["username"] == "alice_renamed"
    assert account_client.get("/api/user/me").json()["username"] == "alice_renamed"
    page = account_client.get("/account")
    assert page.status_code == 200
    assert "alice_renamed" in page.text
    assert "Đổi mật khẩu" in page.text


def test_change_password_flow(account_client):
    _register_and_login(account_client, "bob_user", "bob@example.com", "oldpass123")

    # Wrong current password
    assert account_client.put(
        "/api/user/password",
        json={"current_password": "wrong", "new_password": "newpass456", "confirm_password": "newpass456"},
    ).status_code == 400

    # Mismatch confirm
    assert account_client.put(
        "/api/user/password",
        json={"current_password": "oldpass123", "new_password": "newpass456", "confirm_password": "diff"},
    ).status_code == 400

    # Too short
    assert account_client.put(
        "/api/user/password",
        json={"current_password": "oldpass123", "new_password": "123", "confirm_password": "123"},
    ).status_code == 400

    # Success
    ok = account_client.put(
        "/api/user/password",
        json={"current_password": "oldpass123", "new_password": "newpass456", "confirm_password": "newpass456"},
    )
    assert ok.status_code == 200

    # Old password fails login, new password succeeds
    account_client.get("/logout", follow_redirects=False)
    bad_login = account_client.post("/login", data={"email": "bob@example.com", "password": "oldpass123"}, follow_redirects=False)
    assert bad_login.status_code == 400
    good_login = account_client.post("/login", data={"email": "bob@example.com", "password": "newpass456"}, follow_redirects=False)
    assert good_login.status_code == 302
