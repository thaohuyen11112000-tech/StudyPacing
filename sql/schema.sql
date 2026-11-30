-- StudyPacing - schema.sql
-- Tuần 1 (TS03): thiết kế CSDL 5 bảng
-- Các bảng: users, tasks, study_sessions, pacing_logs, daily_analytics

PRAGMA foreign_keys = ON;
-- users: tài khoản người học và mục tiêu học mỗi ngày
CREATE TABLE users (
    user_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username           TEXT    NOT NULL UNIQUE,
    email              TEXT,
    daily_goal_minutes INTEGER NOT NULL DEFAULT 120 CHECK (daily_goal_minutes > 0),
    created_at         TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);
-- tasks: bài tập của từng người học
CREATE TABLE tasks (
    task_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id           INTEGER NOT NULL,
    title             TEXT    NOT NULL,
    description       TEXT,
    due_date          TEXT,
    priority          TEXT    NOT NULL DEFAULT 'Medium' CHECK (priority IN ('High', 'Medium', 'Low')),
    status            TEXT    NOT NULL DEFAULT 'Todo' CHECK (status IN ('Todo', 'Doing', 'Done')),
    completed_minutes INTEGER NOT NULL DEFAULT 0 CHECK (completed_minutes >= 0),
     FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);
-- study_sessions: mỗi phiên Pomodoro đã học
CREATE TABLE study_sessions (
    session_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id          INTEGER NOT NULL,
    task_id          INTEGER,
    record_date      TEXT    NOT NULL,
    start_time       TEXT,
    duration_minutes INTEGER NOT NULL CHECK (duration_minutes > 0),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (task_id) REFERENCES tasks(task_id) ON DELETE SET NULL
);
-- pacing_logs: nhật ký điều chỉnh nhịp học theo thể trạng
CREATE TABLE pacing_logs (
    log_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER NOT NULL,
    session_id    INTEGER,
    record_date   TEXT    NOT NULL,
    energy_level  INTEGER NOT NULL CHECK (energy_level BETWEEN 1 AND 5),
    work_minutes  INTEGER NOT NULL CHECK (work_minutes > 0),
    break_minutes INTEGER NOT NULL CHECK (break_minutes >= 0),
    FOREIGN KEY (user_id)    REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (session_id) REFERENCES study_sessions(session_id) ON DELETE SET NULL
);
-- daily_analytics: thống kê tổng hợp theo ngày của từng người học
CREATE TABLE daily_analytics (
    analytic_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL,
    record_date     TEXT    NOT NULL,
    total_minutes   INTEGER NOT NULL DEFAULT 0 CHECK (total_minutes >= 0),
    completed_tasks INTEGER NOT NULL DEFAULT 0 CHECK (completed_tasks >= 0),
    UNIQUE (user_id, record_date),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);
-- ===== INDEX cho user_id (4 bảng con) =====
CREATE INDEX IF NOT EXISTS idx_tasks_user_id            ON tasks(user_id);
CREATE INDEX IF NOT EXISTS idx_sessions_user_id         ON study_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_pacing_logs_user_id      ON pacing_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_daily_analytics_user_id  ON daily_analytics(user_id);
-- ===== INDEX cho record_date (3 bảng) =====
CREATE INDEX IF NOT EXISTS idx_daily_analytics_record_date ON daily_analytics(record_date);
CREATE INDEX IF NOT EXISTS idx_sessions_record_date        ON study_sessions(record_date);
CREATE INDEX IF NOT EXISTS idx_pacing_logs_record_date     ON pacing_logs(record_date);
-- ===== INDEX cho priority =====
CREATE INDEX IF NOT EXISTS idx_tasks_priority ON tasks(priority);
