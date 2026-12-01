import sqlite3
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT_DIR / "sql" / "schema.sql"
SEED_PATH = ROOT_DIR / "sql" / "seed_data.sql"

QUERIES = {
    "1. Tổng giờ học theo ngày (US10)": (
        """
        SELECT
            record_date AS ngay_hoc,
            SUM(duration_minutes) AS tong_so_phut,
            ROUND(SUM(duration_minutes) / 60.0, 2) AS tong_so_gio,
            COUNT(*) AS so_phien_hoc
        FROM study_sessions
        WHERE user_id = ? AND duration_minutes > 0
        GROUP BY record_date
        ORDER BY record_date DESC;
        """,
        (1,),
    ),
    "2. Tổng giờ học theo tuần (US10)": (
        """
        SELECT
            strftime('%Y-W%W', record_date) AS ma_tuan,
            SUM(duration_minutes) AS tong_so_phut,
            ROUND(SUM(duration_minutes) / 60.0, 2) AS tong_so_gio,
            COUNT(*) AS so_phien_hoc
        FROM study_sessions
        WHERE user_id = ? AND duration_minutes > 0
        GROUP BY strftime('%Y-W%W', record_date)
        ORDER BY ma_tuan DESC;
        """,
        (1,),
    ),
    "3. Thống kê khung giờ vàng (HOUR)": (
        """
        SELECT
            substr(start_time, 1, 2) AS khung_gio,
            SUM(duration_minutes) AS tong_phut,
            COUNT(*) AS so_phien
        FROM study_sessions
        WHERE start_time IS NOT NULL
        GROUP BY khung_gio
        ORDER BY tong_phut DESC;
        """,
        (),
    ),
    "4. Lọc Task theo độ ưu tiên & JOIN User": (
        """
        SELECT u.username, t.title, t.priority, t.status, t.completed_minutes
        FROM tasks t
        JOIN users u ON u.user_id = t.user_id
        WHERE t.priority = ?
        ORDER BY t.due_date ASC;
        """,
        ("High",),
    ),
}


def run_benchmark() -> None:
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON;")

    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    conn.executescript(SEED_PATH.read_text(encoding="utf-8"))

    print("=== KẾT QUẢ KIỂM TRA DỮ LIỆU MẪU & HIỆU NĂNG SQL (US11) ===")
    for table in ("users", "tasks", "study_sessions"):
        count = conn.execute(f"SELECT COUNT(*) FROM {table};").fetchone()[0]
        print(f"- Bảng {table}: {count} bản ghi")

    print("\n=== THỜI GIAN THỰC THI TRUY VẤN (< 100ms) ===")
    for name, (sql, params) in QUERIES.items():
        start = time.perf_counter()
        rows = conn.execute(sql, params).fetchall()
        elapsed_ms = (time.perf_counter() - start) * 1000
        status = "PASS (<100ms)" if elapsed_ms < 100 else "SLOW (>=100ms)"
        print(f"{name}: {elapsed_ms:.3f} ms | {len(rows)} dòng | {status}")

    conn.close()


if __name__ == "__main__":
    run_benchmark()
def inspect_query_plans(conn: sqlite3.Connection) -> None:
    print("\n=== KẾ HOẠCH THỰC THI TRUY VẤN (EXPLAIN QUERY PLAN) ===")
    sample_sqls = [
        "SELECT record_date, SUM(duration_minutes) FROM study_sessions WHERE user_id = 1 AND duration_minutes > 0 GROUP BY record_date;",
        "SELECT task_id, title, priority FROM tasks WHERE priority = 'High';",
    ]
    for sql in sample_sqls:
        plan = conn.execute(f"EXPLAIN QUERY PLAN {sql}").fetchall()
        print(f"SQL: {sql}")
        for row in plan:
            print("  ->", row)
def verify_us11_acceptance(conn: sqlite3.Connection) -> None:
    users_cnt = conn.execute("SELECT COUNT(*) FROM users;").fetchone()[0]
    tasks_cnt = conn.execute("SELECT COUNT(*) FROM tasks;").fetchone()[0]
    sessions_cnt = conn.execute("SELECT COUNT(*) FROM study_sessions;").fetchone()[0]

    assert users_cnt >= 10, f"Thiếu users: {users_cnt}"
    assert tasks_cnt >= 20, f"Thiếu tasks: {tasks_cnt}"
    assert sessions_cnt >= 50, f"Thiếu study_sessions: {sessions_cnt}"

    for name, (sql, params) in QUERIES.items():
        start = time.perf_counter()
        conn.execute(sql, params).fetchall()
        elapsed_ms = (time.perf_counter() - start) * 1000
        assert elapsed_ms < 100, f"Truy vấn vượt 100ms ({name}): {elapsed_ms:.2f} ms"

    print("\n[OK] Đạt đầy đủ tiêu chí AC1 & AC2 của US11.")
    def verify_foreign_keys(conn: sqlite3.Connection) -> None:
    violations = conn.execute("PRAGMA foreign_key_check;").fetchall()
    assert len(violations) == 0, f"Phát hiện lỗi khóa ngoại: {violations}"
    print("[OK] Toàn bộ dữ liệu mẫu hợp lệ khóa ngoại (0 lỗi).")