import pytest
from config.database import execute_query, check_db_health
from src.services.auth_service import register_user, login_user


@pytest.fixture(autouse=True)
def setup_users_table():
    execute_query("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            daily_goal_minutes INTEGER DEFAULT 180
        )
    """)
    yield
    execute_query("DELETE FROM users WHERE email LIKE '%@teststudypacing.com'")


def test_db_health():
    assert check_db_health() is True


def test_auth_sqlite_flow():
    res1 = register_user("TV1_Lead", "tv1@teststudypacing.com", "123456")
    assert res1["success"] is True

    res2 = register_user("TV1_Lead", "tv1@teststudypacing.com", "123456")
    assert res2["success"] is False

    res3 = login_user("tv1@teststudypacing.com", "123456")
    assert res3["success"] is True
    assert res3["user"]["username"] == "TV1_Lead"


def test_sql_injection_protection():
    res = login_user("' OR 1=1 --", "any_password")
    assert res["success"] is False