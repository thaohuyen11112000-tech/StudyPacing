import sqlite3
import pytest

from config import database
from src.services import auth_service


@pytest.fixture
def temp_auth_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test_auth.db"
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username VARCHAR(100) NOT NULL,
                email VARCHAR(150) NOT NULL,
                password_hash TEXT NOT NULL DEFAULT '',
                daily_goal_minutes INTEGER DEFAULT 180,
                sound_type VARCHAR(20) DEFAULT 'none',
                sound_volume INTEGER DEFAULT 50,
                bell_enabled BOOLEAN DEFAULT 1
            )
            """
        )
        conn.execute("CREATE UNIQUE INDEX idx_users_email_unique ON users(email)")
        conn.commit()

    monkeypatch.setattr(database, "DB_PATH", str(db_path))
    monkeypatch.delenv("DATABASE_URL", raising=False)
    return db_path


def test_register_success_and_hash_password(temp_auth_db):
    res = auth_service.register_user("Nguyen Van A", "User@Example.com", "matkhau123", 180)
    assert res["success"] is True

    with sqlite3.connect(temp_auth_db) as conn:
        row = conn.execute(
            "SELECT username, email, password_hash FROM users WHERE email = ?",
            ("user@example.com",),
        ).fetchone()
    assert row is not None
    assert row[0] == "Nguyen Van A"
    assert row[1] == "user@example.com"
    assert row[2] != "matkhau123"


@pytest.mark.parametrize(
    "username,email,password",
    [
        ("", "user@example.com", "123456"),
        ("User A", "", "123456"),
        ("User A", "email-sai-dinh-dang", "123456"),
        ("User A", "user@example.com", "123"),
    ],
)
def test_register_invalid_inputs(temp_auth_db, username, email, password):
    res = auth_service.register_user(username, email, password, 180)
    assert res["success"] is False


def test_register_duplicate_email(temp_auth_db):
    first = auth_service.register_user("User 1", "test@gmail.com", "123456", 180)
    assert first["success"] is True

    dup = auth_service.register_user("User 2", "TEST@gmail.com", "654321", 180)
    assert dup["success"] is False


def test_login_success_and_wrong_credentials(temp_auth_db):
    reg = auth_service.register_user("Hoc Vien", "hocvien@gmail.com", "secret123", 180)
    assert reg["success"] is True

    ok = auth_service.login_user("hocvien@gmail.com", "secret123")
    assert ok["success"] is True
    assert ok["user"]["email"] == "hocvien@gmail.com"

    assert auth_service.login_user("hocvien@gmail.com", "sai_pass")["success"] is False
    assert auth_service.login_user("khong_ton_tai@gmail.com", "secret123")["success"] is False
    assert auth_service.login_user("", "")["success"] is False