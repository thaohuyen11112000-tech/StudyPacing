"""Các lỗi riêng của phần US08."""


class AppError(Exception):
    """Lỗi gốc."""


class NotFoundError(AppError):
    """Không tìm thấy bản ghi."""


class DuplicateError(AppError):
    """Trùng username."""


class ValidationError(AppError):
    """Dữ liệu đầu vào không hợp lệ."""