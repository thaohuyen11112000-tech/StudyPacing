import re
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from config.database import execute_query

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def register_user(username: str, email: str, password: str, daily_goal_minutes: int = 180) -> dict:
    """Đăng ký tài khoản mới và lưu xuống bảng users."""
    clean_username = (username or "").strip()
    clean_email = (email or "").strip().lower()
    if not clean_username or not clean_email or not password:
        return {"success": False, "message": "Vui lòng nhập đầy đủ thông tin."}
    if not EMAIL_PATTERN.match(clean_email):
        return {"success": False, "message": "Email không đúng định dạng."}
    if len(password) < 6:
        return {"success": False, "message": "Mật khẩu phải có ít nhất 6 ký tự."}

    hashed_pw = generate_password_hash(password)
    query = """
        INSERT INTO users (username, email, password_hash, daily_goal_minutes)
        VALUES (?, ?, ?, ?)
    """
    try:
        user_id = execute_query(query, (clean_username, clean_email, hashed_pw, daily_goal_minutes))
        return {"success": True, "message": "Đăng ký thành công!", "user_id": user_id}
    except sqlite3.IntegrityError:
        return {"success": False, "message": "Email này đã tồn tại trên hệ thống."}
    except Exception as e:
        return {"success": False, "message": f"Lỗi CSDL: {str(e)}"}


def login_user(email: str, password: str) -> dict:
    """Xác thực đăng nhập từ bảng users."""
    if not email or not password:
        return {"success": False, "message": "Vui lòng nhập email và mật khẩu."}

    query = "SELECT user_id, username, email, password_hash, daily_goal_minutes FROM users WHERE email = ?"
    user = execute_query(query, (email.strip().lower(),), fetch_one=True)

    if not user or not check_password_hash(user["password_hash"], password):
        return {"success": False, "message": "Email hoặc mật khẩu không chính xác."}

    return {
        "success": True,
        "message": "Đăng nhập thành công!",
        "user": {
            "user_id": user["user_id"],
            "username": user["username"],
            "email": user["email"],
            "daily_goal_minutes": user["daily_goal_minutes"]
        }
    }


def get_user_profile(user_id: int) -> dict | None:
    """Lấy thông tin tài khoản (không trả password_hash)."""
    query = """
        SELECT user_id, username, email, daily_goal_minutes, created_at
        FROM users
        WHERE user_id = ?
    """
    return execute_query(query, (int(user_id),), fetch_one=True)


def change_username(user_id: int, new_username: str) -> dict:
    """Đổi tên đăng nhập cho người dùng đang đăng nhập."""
    clean_username = (new_username or "").strip()
    if len(clean_username) < 3 or len(clean_username) > 50:
        return {"success": False, "status_code": 400, "message": "Tên đăng nhập phải từ 3 đến 50 ký tự."}

    existing = execute_query(
        "SELECT user_id FROM users WHERE LOWER(username) = LOWER(?) AND user_id != ?",
        (clean_username, int(user_id)),
        fetch_one=True,
    )
    if existing:
        return {"success": False, "status_code": 409, "message": "Tên đăng nhập này đã được sử dụng."}

    try:
        execute_query(
            "UPDATE users SET username = ? WHERE user_id = ?",
            (clean_username, int(user_id)),
        )
        return {"success": True, "status_code": 200, "message": "Đổi tên đăng nhập thành công!", "username": clean_username}
    except sqlite3.IntegrityError:
        return {"success": False, "status_code": 409, "message": "Tên đăng nhập này đã được sử dụng."}
    except Exception as e:
        return {"success": False, "status_code": 500, "message": f"Lỗi CSDL: {str(e)}"}


def change_password(user_id: int, current_password: str, new_password: str, confirm_password: str) -> dict:
    """Đổi mật khẩu (bắt buộc xác nhận mật khẩu hiện tại)."""
    if not current_password or not new_password or not confirm_password:
        return {"success": False, "status_code": 400, "message": "Vui lòng nhập đầy đủ các trường mật khẩu."}
    if len(new_password) < 6:
        return {"success": False, "status_code": 400, "message": "Mật khẩu mới phải có ít nhất 6 ký tự."}
    if new_password != confirm_password:
        return {"success": False, "status_code": 400, "message": "Mật khẩu xác nhận không khớp."}
    if current_password == new_password:
        return {"success": False, "status_code": 400, "message": "Mật khẩu mới phải khác mật khẩu hiện tại."}

    user = execute_query(
        "SELECT user_id, password_hash FROM users WHERE user_id = ?",
        (int(user_id),),
        fetch_one=True,
    )
    if not user or not check_password_hash(user["password_hash"], current_password):
        return {"success": False, "status_code": 400, "message": "Mật khẩu hiện tại không chính xác."}

    try:
        new_hash = generate_password_hash(new_password)
        execute_query(
            "UPDATE users SET password_hash = ? WHERE user_id = ?",
            (new_hash, int(user_id)),
        )
        return {"success": True, "status_code": 200, "message": "Đổi mật khẩu thành công!"}
    except Exception as e:
        return {"success": False, "status_code": 500, "message": f"Lỗi CSDL: {str(e)}"}