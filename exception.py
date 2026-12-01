"""Các exception riêng của ứng dụng (NGÀY 1)."""


class AppError(Exception):
    """Lỗi gốc của ứng dụng."""


class NotFoundError(AppError):
    """Không tìm thấy bản ghi."""


class DuplicateError(AppError):
    """Trùng dữ liệu unique (username/email)."""


class ValidationError(AppError):
    """Dữ liệu đầu vào không hợp lệ."""