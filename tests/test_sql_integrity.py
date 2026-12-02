from pathlib import Path
import sqlite3
import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT_DIR / "sql" / "schema.sql"
SEED_PATH = ROOT_DIR / "sql" / "seed_data.sql"


def _create_db_from_schema() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON;")
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    conn.executescript(schema_sql)
    return conn


def test_on_delete_cascade_removes_user_related_records():
    conn = _create_db_from_schema()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (username, email, daily_goal_minutes) VALUES (?, ?, ?)",
            ("alice_test", "alice@example.com", 180),
        )
        user_id = cur.lastrowid

        cur.execute(
            "INSERT INTO tasks (user_id, title, priority, status, completed_minutes) VALUES (?, ?, ?, ?, ?)",
            (user_id, "Ôn tập CSDL", "High", "Todo", 30),
        )
        task_id = cur.lastrowid

        cur.execute(
            "INSERT INTO study_sessions (user_id, task_id, record_date, start_time, duration_minutes) VALUES (?, ?, ?, ?, ?)",
            (user_id, task_id, "2026-12-01", "20:00", 25),
        )
        session_id = cur.lastrowid

        cur.execute(
            "INSERT INTO pacing_logs (user_id, session_id, record_date, energy_level, work_minutes, break_minutes) VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, session_id, "2026-12-01", 4, 25, 5),
        )

        cur.execute(
            "INSERT INTO daily_analytics (user_id, record_date, total_minutes, completed_tasks) VALUES (?, ?, ?, ?)",
            (user_id, "2026-12-01", 25, 1),
        )
        conn.commit()

        cur.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
        conn.commit()

        assert cur.execute("SELECT COUNT(*) FROM users WHERE user_id = ?", (user_id,)).fetchone()[0] == 0
        assert cur.execute("SELECT COUNT(*) FROM tasks WHERE user_id = ?", (user_id,)).fetchone()[0] == 0
        assert cur.execute("SELECT COUNT(*) FROM study_sessions WHERE user_id = ?", (user_id,)).fetchone()[0] == 0
        assert cur.execute("SELECT COUNT(*) FROM pacing_logs WHERE user_id = ?", (user_id,)).fetchone()[0] == 0
        assert cur.execute("SELECT COUNT(*) FROM daily_analytics WHERE user_id = ?", (user_id,)).fetchone()[0] == 0
    finally:
        conn.close()
   
def test_rejects_negative_or_out_of_range_values():
    conn = _create_db_from_schema()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (username, email, daily_goal_minutes) VALUES (?, ?, ?)",
            ("bob_test", "bob@example.com", 120),
        )
        user_id = cur.lastrowid

        with pytest.raises(sqlite3.IntegrityError):
            cur.execute(
                "INSERT INTO users (username, email, daily_goal_minutes) VALUES (?, ?, ?)",
                ("bad_goal_user", "bad@example.com", 0),
            )

        with pytest.raises(sqlite3.IntegrityError):
            cur.execute(
                "INSERT INTO tasks (user_id, title, completed_minutes) VALUES (?, ?, ?)",
                (user_id, "Task âm phút", -5),
            )

        with pytest.raises(sqlite3.IntegrityError):
            cur.execute(
                "INSERT INTO study_sessions (user_id, record_date, duration_minutes) VALUES (?, ?, ?)",
                (user_id, "2026-12-01", -10),
            )

        with pytest.raises(sqlite3.IntegrityError):
            cur.execute(
                "INSERT INTO pacing_logs (user_id, record_date, energy_level, work_minutes, break_minutes) VALUES (?, ?, ?, ?, ?)",
                (user_id, "2026-12-01", 6, 25, 5),
            )
    finally:
        conn.close()


def test_rejects_missing_not_null_and_duplicate_username():
    conn = _create_db_from_schema()
    try:
        cur = conn.cursor()
        with pytest.raises(sqlite3.IntegrityError):
            cur.execute(
                "INSERT INTO users (username, email, daily_goal_minutes) VALUES (?, ?, ?)",
                (None, "noname@example.com", 120),
            )

        cur.execute(
            "INSERT INTO users (username, email, daily_goal_minutes) VALUES (?, ?, ?)",
            ("charlie_test", "charlie@example.com", 120),
        )
        user_id = cur.lastrowid

        with pytest.raises(sqlite3.IntegrityError):
            cur.execute(
                "INSERT INTO tasks (user_id, title) VALUES (?, ?)",
                (user_id, None),
            )

        with pytest.raises(sqlite3.IntegrityError):
            cur.execute(
                "INSERT INTO users (username, email, daily_goal_minutes) VALUES (?, ?, ?)",
                ("charlie_test", "dup@example.com", 120),
            )
    finally:
        conn.close()

from pathlib import Path
import sqlite3
import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT_DIR / "sql" / "schema.sql"
SEED_PATH = ROOT_DIR / "sql" / "seed_data.sql"


def _create_db_from_schema() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON;")
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    conn.executescript(schema_sql)
    return conn


def test_on_delete_cascade_removes_user_related_records():
    conn = _create_db_from_schema()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (username, email, daily_goal_minutes) VALUES (?, ?, ?)",
            ("alice_test", "alice@example.com", 180),
        )
        user_id = cur.lastrowid

        cur.execute(
            "INSERT INTO tasks (user_id, title, priority, status, completed_minutes) VALUES (?, ?, ?, ?, ?)",
            (user_id, "Ôn tập CSDL", "High", "Todo", 30),
        )
        task_id = cur.lastrowid

        cur.execute(
            "INSERT INTO study_sessions (user_id, task_id, record_date, start_time, duration_minutes) VALUES (?, ?, ?, ?, ?)",
            (user_id, task_id, "2026-12-01", "20:00", 25),
        )
        session_id = cur.lastrowid

        cur.execute(
            "INSERT INTO pacing_logs (user_id, session_id, record_date, energy_level, work_minutes, break_minutes) VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, session_id, "2026-12-01", 4, 25, 5),
        )

        cur.execute(
            "INSERT INTO daily_analytics (user_id, record_date, total_minutes, completed_tasks) VALUES (?, ?, ?, ?)",
            (user_id, "2026-12-01", 25, 1),
        )
        conn.commit()

        cur.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
        conn.commit()

        assert cur.execute("SELECT COUNT(*) FROM users WHERE user_id = ?", (user_id,)).fetchone()[0] == 0
        assert cur.execute("SELECT COUNT(*) FROM tasks WHERE user_id = ?", (user_id,)).fetchone()[0] == 0
        assert cur.execute("SELECT COUNT(*) FROM study_sessions WHERE user_id = ?", (user_id,)).fetchone()[0] == 0
        assert cur.execute("SELECT COUNT(*) FROM pacing_logs WHERE user_id = ?", (user_id,)).fetchone()[0] == 0
        assert cur.execute("SELECT COUNT(*) FROM daily_analytics WHERE user_id = ?", (user_id,)).fetchone()[0] == 0
    finally:
        conn.close()


def test_rejects_negative_or_out_of_range_values():
    conn = _create_db_from_schema()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (username, email, daily_goal_minutes) VALUES (?, ?, ?)",
            ("bob_test", "bob@example.com", 120),
        )
        user_id = cur.lastrowid

        with pytest.raises(sqlite3.IntegrityError):
            cur.execute(
                "INSERT INTO users (username, email, daily_goal_minutes) VALUES (?, ?, ?)",
                ("bad_goal_user", "bad@example.com", 0),
            )

        with pytest.raises(sqlite3.IntegrityError):
            cur.execute(
                "INSERT INTO tasks (user_id, title, completed_minutes) VALUES (?, ?, ?)",
                (user_id, "Task âm phút", -5),
            )

        with pytest.raises(sqlite3.IntegrityError):
            cur.execute(
                "INSERT INTO study_sessions (user_id, record_date, duration_minutes) VALUES (?, ?, ?)",
                (user_id, "2026-12-01", -10),
            )

        with pytest.raises(sqlite3.IntegrityError):
            cur.execute(
                "INSERT INTO pacing_logs (user_id, record_date, energy_level, work_minutes, break_minutes) VALUES (?, ?, ?, ?, ?)",
                (user_id, "2026-12-01", 6, 25, 5),
            )
    finally:
        conn.close()


def test_rejects_missing_not_null_and_duplicate_username():
    conn = _create_db_from_schema()
    try:
        cur = conn.cursor()
        with pytest.raises(sqlite3.IntegrityError):
            cur.execute(
                "INSERT INTO users (username, email, daily_goal_minutes) VALUES (?, ?, ?)",
                (None, "noname@example.com", 120),
            )

        cur.execute(
            "INSERT INTO users (username, email, daily_goal_minutes) VALUES (?, ?, ?)",
            ("charlie_test", "charlie@example.com", 120),
        )
        user_id = cur.lastrowid

        with pytest.raises(sqlite3.IntegrityError):
            cur.execute(
                "INSERT INTO tasks (user_id, title) VALUES (?, ?)",
                (user_id, None),
            )

        with pytest.raises(sqlite3.IntegrityError):
            cur.execute(
                "INSERT INTO users (username, email, daily_goal_minutes) VALUES (?, ?, ?)",
                ("charlie_test", "dup@example.com", 120),
            )
    finally:
        conn.close()

def test_task_deletion_sets_study_session_task_id_to_null():
    conn = _create_db_from_schema()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (username, email, daily_goal_minutes) VALUES (?, ?, ?)",
            ("setnull_user", "setnull@example.com", 120),
        )
        user_id = cur.lastrowid

        cur.execute(
            "INSERT INTO tasks (user_id, title) VALUES (?, ?)",
            (user_id, "Task sẽ bị xóa"),
        )
        task_id = cur.lastrowid

        cur.execute(
            "INSERT INTO study_sessions (user_id, task_id, record_date, duration_minutes) VALUES (?, ?, ?, ?)",
            (user_id, task_id, "2026-12-01", 25),
        )
        session_id = cur.lastrowid

        cur.execute("DELETE FROM tasks WHERE task_id = ?", (task_id,))
        conn.commit()

        task_ref = cur.execute(
            "SELECT task_id FROM study_sessions WHERE session_id = ?",
            (session_id,),
        ).fetchone()[0]
        assert task_ref is None
    finally:
        conn.close()

def test_daily_analytics_rejects_duplicate_user_and_date():
    conn = _create_db_from_schema()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (username, email, daily_goal_minutes) VALUES (?, ?, ?)",
            ("analytics_user", "analytics@example.com", 120),
        )
        user_id = cur.lastrowid

        cur.execute(
            "INSERT INTO daily_analytics (user_id, record_date, total_minutes, completed_tasks) VALUES (?, ?, ?, ?)",
            (user_id, "2026-12-01", 30, 1),
        )
        conn.commit()

        with pytest.raises(sqlite3.IntegrityError):
            cur.execute(
                "INSERT INTO daily_analytics (user_id, record_date, total_minutes, completed_tasks) VALUES (?, ?, ?, ?)",
                (user_id, "2026-12-01", 45, 2),
            )
    finally:
        conn.close()

def test_pacing_logs_rejects_invalid_check_values():
    conn = _create_db_from_schema()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (username, email, daily_goal_minutes) VALUES (?, ?, ?)",
            ("pacing_user", "pacing@example.com", 120),
        )
        user_id = cur.lastrowid
        conn.commit()

        invalid_rows = [
            (user_id, None, "2026-12-01", 0, 25, 5),
            (user_id, None, "2026-12-01", 6, 25, 5),
            (user_id, None, "2026-12-01", 3, 0, 5),
            (user_id, None, "2026-12-01", 3, -10, 5),
            (user_id, None, "2026-12-01", 3, 25, -1),
        ]

        for row in invalid_rows:
            with pytest.raises(sqlite3.IntegrityError):
                cur.execute(
                    """
                    INSERT INTO pacing_logs (
                        user_id, session_id, record_date,
                        energy_level, work_minutes, break_minutes
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    row,
                )
    finally:
        conn.close()

def test_tasks_rejects_invalid_check_values():
    conn = _create_db_from_schema()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (username, email, daily_goal_minutes) VALUES (?, ?, ?)",
            ("task_user", "task@example.com", 120),
        )
        user_id = cur.lastrowid
        conn.commit()

        invalid_tasks = [
            (user_id, "Task invalid priority", "Urgent", "Todo", 0),
            (user_id, "Task invalid status", "Medium", "InProgress", 0),
            (user_id, "Task negative minutes", "Low", "Done", -5),
        ]

        for row in invalid_tasks:
            with pytest.raises(sqlite3.IntegrityError):
                cur.execute(
                    """
                    INSERT INTO tasks (
                        user_id, title, priority, status, completed_minutes
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    row,
                )
    finally:
        conn.close()  

def test_users_and_study_sessions_reject_non_positive_minutes():
    conn = _create_db_from_schema()
    try:
        cur = conn.cursor()

        for invalid_goal in (0, -30):
            with pytest.raises(sqlite3.IntegrityError):
                cur.execute(
                    "INSERT INTO users (username, email, daily_goal_minutes) VALUES (?, ?, ?)",
                    (f"goal_user_{invalid_goal}", "goal@example.com", invalid_goal),
                )

        cur.execute(
            "INSERT INTO users (username, email, daily_goal_minutes) VALUES (?, ?, ?)",
            ("session_user", "session@example.com", 120),
        )
        user_id = cur.lastrowid
        conn.commit()

        for invalid_duration in (0, -15):
            with pytest.raises(sqlite3.IntegrityError):
                cur.execute(
                    """
                    INSERT INTO study_sessions (
                        user_id, task_id, record_date, start_time, duration_minutes
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (user_id, None, "2026-12-01", "08:00", invalid_duration),
                )
    finally:
        conn.close()    

def test_foreign_key_rejects_nonexistent_parent_ids():
    conn = _create_db_from_schema()
    try:
        cur = conn.cursor()
        nonexistent_id = 999999

        with pytest.raises(sqlite3.IntegrityError):
            cur.execute(
                "INSERT INTO tasks (user_id, title) VALUES (?, ?)",
                (nonexistent_id, "Orphan task"),
            )

        with pytest.raises(sqlite3.IntegrityError):
            cur.execute(
                """
                INSERT INTO study_sessions (
                    user_id, task_id, record_date, start_time, duration_minutes
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (nonexistent_id, None, "2026-12-01", "09:00", 25),
            )

        with pytest.raises(sqlite3.IntegrityError):
            cur.execute(
                """
                INSERT INTO pacing_logs (
                    user_id, session_id, record_date,
                    energy_level, work_minutes, break_minutes
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (nonexistent_id, None, "2026-12-01", 4, 25, 5),
            )

        with pytest.raises(sqlite3.IntegrityError):
            cur.execute(
                """
                INSERT INTO daily_analytics (
                    user_id, record_date, total_minutes, completed_tasks
                ) VALUES (?, ?, ?, ?)
                """,
                (nonexistent_id, "2026-12-01", 25, 1),
            )
    finally:
        conn.close() 

def test_schema_applies_expected_default_values():
    conn = _create_db_from_schema()
    try:
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO users (username, email) VALUES (?, ?)",
            ("default_user", "default@example.com"),
        )
        user_id = cur.lastrowid

        cur.execute(
            "SELECT daily_goal_minutes, created_at FROM users WHERE user_id = ?",
            (user_id,),
        )
        goal_minutes, created_at = cur.fetchone()
        assert goal_minutes == 120
        assert created_at is not None

        cur.execute(
            "INSERT INTO tasks (user_id, title) VALUES (?, ?)",
            (user_id, "Default task"),
        )
        task_id = cur.lastrowid

        cur.execute(
            "SELECT priority, status, completed_minutes FROM tasks WHERE task_id = ?",
            (task_id,),
        )
        priority, status, completed_minutes = cur.fetchone()
        assert priority == "Medium"
        assert status == "Todo"
        assert completed_minutes == 0

        cur.execute(
            "INSERT INTO daily_analytics (user_id, record_date) VALUES (?, ?)",
            (user_id, "2026-12-02"),
        )
        cur.execute(
            """
            SELECT total_minutes, completed_tasks
            FROM daily_analytics
            WHERE user_id = ? AND record_date = ?
            """,
            (user_id, "2026-12-02"),
        )
        total_minutes, completed_tasks = cur.fetchone()
        assert total_minutes == 0
        assert completed_tasks == 0
    finally:
        conn.close()                         