import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from config.database import execute_query


def register_user(username: str, email: str, password: str, daily_goal_minutes: int = 180) -> dict:
    """Đăng ký tài khoản mới và lưu xuống bảng users."""
    if not username or not email or not password:
        return {"success": False, "message": "Vui lòng nhập đầy đủ thông tin."}
    if len(password) < 6:
        return {"success": False, "message": "Mật khẩu phải có ít nhất 6 ký tự."}

    hashed_pw = generate_password_hash(password)
    query = """
        INSERT INTO users (username, email, password_hash, daily_goal_minutes)
        VALUES (?, ?, ?, ?)
    """
    try:
        user_id = execute_query(query, (username.strip(), email.strip().lower(), hashed_pw, daily_goal_minutes))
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