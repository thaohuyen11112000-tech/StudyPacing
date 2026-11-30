-- StudyPacing - schema.sql
-- Tuần 1 (TS03): thiết kế CSDL 5 bảng
-- Các bảng: users, tasks, study_sessions, pacing_logs, daily_analytics

PRAGMA foreign_keys = ON;

-- users: tài khoản người học và mục tiêu học mỗi ngày
CREATE TABLE users (
    user_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username           TEXT    NOT NULL UNIQUE,
    email              TEXT,
    daily_goal_minutes INTEGER NOT NULL DEFAULT 120,
    created_at         TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

