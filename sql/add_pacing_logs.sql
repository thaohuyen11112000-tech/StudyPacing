-- Migration độc lập SQLite cho bảng pacing_logs.
-- Khi deploy PostgreSQL/Neon, main.py._ensure_auth_schema() tạo bảng bằng SERIAL PRIMARY KEY.

CREATE TABLE IF NOT EXISTS pacing_logs (
    log_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER NOT NULL,
    session_id    INTEGER,
    record_date   TEXT NOT NULL,
    energy_level  INTEGER NOT NULL CHECK (energy_level BETWEEN 1 AND 5),
    work_minutes  INTEGER NOT NULL CHECK (work_minutes > 0),
    break_minutes INTEGER NOT NULL CHECK (break_minutes >= 0),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (session_id) REFERENCES study_sessions(session_id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_pacing_logs_user_id
    ON pacing_logs(user_id);

CREATE INDEX IF NOT EXISTS idx_pacing_logs_record_date
    ON pacing_logs(record_date);
