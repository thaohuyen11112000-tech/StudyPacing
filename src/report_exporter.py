import csv
import io
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Iterable, Mapping

from fpdf import FPDF

CSV_FIELDNAMES = ["Người học", "Họ và tên", "Thời lượng (phút)", "Hoàn thành", "Ghi chú"]
SUPPORTED_EXPORT_FORMATS = ("csv", "pdf")

VIETNAMESE_FONT_CANDIDATES = [
    r"C:\Windows\Fonts\arial.ttf",
    r"C:\Windows\Fonts\tahoma.ttf",
    "arial.ttf",
    "tahoma.ttf",
    "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def _find_vietnamese_font_path() -> str | None:
    for candidate in VIETNAMESE_FONT_CANDIDATES:
        if os.path.isfile(candidate) or os.path.exists(candidate):
            return candidate
    return None


def _find_vietnamese_font(custom_font_path: str | None = None) -> str:
    if custom_font_path is not None:
        if custom_font_path and os.path.isfile(custom_font_path):
            return custom_font_path
        raise FileNotFoundError(
            f"Không tìm thấy font tiếng Việt tại đường dẫn: {custom_font_path}"
        )

    found = _find_vietnamese_font_path()
    if not found:
        raise FileNotFoundError(
            "Không tìm thấy font tiếng Việt (arial.ttf hoặc tahoma.ttf) để xuất PDF có dấu."
        )
    return found


def _apply_vietnamese_font(pdf: FPDF, size: int, custom_font_path: str | None = None) -> str:
    font_path = _find_vietnamese_font(custom_font_path=custom_font_path)
    font_name = "VNFont"
    pdf.add_font(font_name, "", font_path)
    pdf.set_font(font_name, size=size)
    return font_name


def build_csv_report(rows: Iterable[Mapping[str, object]]) -> bytes:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=CSV_FIELDNAMES)
    writer.writeheader()
    for row in rows:
        learner = row.get("learner", row.get("user_id", ""))
        student_name = row.get("student_name", row.get("record_date", ""))
        duration = row.get("duration", row.get("total_minutes", 0))
        completed = row.get("completed", row.get("completed_tasks", 0))
        notes = row.get("notes", row.get("note", ""))
        writer.writerow({
            "Người học": "" if learner is None else str(learner),
            "Họ và tên": "" if student_name is None else str(student_name),
            "Thời lượng (phút)": "" if duration is None else str(duration),
            "Hoàn thành": "" if completed is None else str(completed),
            "Ghi chú": "" if notes is None else str(notes),
        })
    return buffer.getvalue().encode("utf-8-sig")


def build_pdf_report(
    rows: Iterable[Mapping[str, object]],
    title: str = "Báo cáo học tập US05",
    font_path: str | None = None,
) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    _apply_vietnamese_font(pdf, size=14, custom_font_path=font_path)
    pdf.cell(0, 10, text=str(title), new_x="LMARGIN", new_y="NEXT")
    _apply_vietnamese_font(pdf, size=10, custom_font_path=font_path)

    for row in rows:
        line = (
            f"User {row.get('user_id', '')} | {row.get('record_date', '')} | "
            f"{row.get('total_minutes', 0)} phút | Hoàn thành: {row.get('completed_tasks', 0)} | "
            f"{row.get('note', '')}"
        )
        pdf.multi_cell(0, 7, text=line)

    raw_out = pdf.output()
    if isinstance(raw_out, (bytes, bytearray)):
        return bytes(raw_out)
    return raw_out.encode("latin-1")


def export_to_csv(
    records: Iterable[Mapping[str, object]],
    output_path: str,
    username: str = "",
    learner_name: str = "",
) -> str:
    owner = str(username or learner_name or "").strip()
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    if owner:
        writer.writerow(["Người học", owner])
    writer.writerow(["STT", "Bài tập", "Trạng thái", "Số giờ học"])

    for idx, record in enumerate(records, start=1):
        exercise = record.get("exercise", record.get("note", ""))
        status = record.get("status", "")
        raw_hours = record.get("hours")
        if raw_hours is not None:
            hours_val = float(raw_hours)
        else:
            minutes_val = float(record.get("total_minutes", 0.0) or 0.0)
            hours_val = round(minutes_val / 60.0, 2)
        writer.writerow([str(idx), str(exercise), str(status), str(hours_val)])

    path.write_bytes(buffer.getvalue().encode("utf-8-sig"))
    return str(path)


def export_to_pdf(
    records: Iterable[Mapping[str, object]],
    output_path: str,
    username: str = "",
    learner_name: str = "",
    font_path: str | None = None,
) -> str:
    owner = username or learner_name
    _find_vietnamese_font(custom_font_path=font_path)
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [
        {
            "user_id": owner,
            "record_date": "",
            "total_minutes": round(float(record.get("hours", 0.0)) * 60),
            "completed_tasks": 1
            if str(record.get("status", "")).lower()
            in ("done", "completed", "hoàn thành", "hoan thanh", "xong")
            else 0,
            "note": f"{record.get('exercise', '')} ({record.get('status', '')})",
        }
        for record in records
    ]
    path.write_bytes(
        build_pdf_report(rows, title=f"Báo cáo học tập - {owner}", font_path=font_path)
    )
    return str(path)


def sanitize_filename_part(value: object, fallback: str = "report") -> str:
    text = str(value or "").strip()
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", text).strip("_")
    return cleaned or fallback


def build_report_filename(
    user_id: int,
    extension: str,
    timestamp: datetime | None = None,
) -> str:
    ext = extension.lstrip(".").lower() or "csv"
    stamp = (timestamp or datetime.now()).strftime("%Y%m%d_%H%M")
    safe_uid = sanitize_filename_part(user_id, fallback="user")
    return f"Bao_Cao_User_{safe_uid}_{stamp}.{ext}"


def normalize_report_rows(
    rows: Iterable[Mapping[str, object]],
) -> list[dict[str, object]]:
    normalized: list[dict[str, object]] = []
    for row in rows:
        raw_minutes = row.get("total_minutes", 0)
        try:
            minutes = max(0, int(float(raw_minutes or 0)))
        except (TypeError, ValueError):
            minutes = 0

        raw_tasks = row.get("completed_tasks", 0)
        try:
            tasks = max(0, int(float(raw_tasks or 0)))
        except (TypeError, ValueError):
            tasks = 0

        normalized.append(
            {
                "user_id": str(row.get("user_id", "")).strip(),
                "record_date": str(row.get("record_date", "")).strip(),
                "total_minutes": minutes,
                "completed_tasks": tasks,
                "note": str(row.get("note", "")).strip(),
            }
        )
    return normalized


def validate_export_params(user_id: object, fmt: str = "csv") -> tuple[int, str]:
    if isinstance(user_id, bool):
        raise ValueError("user_id không hợp lệ")
    try:
        parsed_uid = int(user_id)
    except (TypeError, ValueError) as exc:
        raise ValueError("user_id phải là số nguyên") from exc

    if parsed_uid <= 0:
        raise ValueError("user_id phải lớn hơn 0")

    normalized_fmt = str(fmt or "").strip().lower()
    if normalized_fmt not in SUPPORTED_EXPORT_FORMATS:
        raise ValueError("Định dạng xuất chỉ hỗ trợ 'csv' hoặc 'pdf'")

    return parsed_uid, normalized_fmt


def summarize_report_rows(rows: Iterable[Mapping[str, object]]) -> dict[str, object]:
    normalized = normalize_report_rows(rows)
    total_minutes = sum(int(row.get("total_minutes", 0) or 0) for row in normalized)
    total_completed_tasks = sum(int(row.get("completed_tasks", 0) or 0) for row in normalized)
    total_hours = round(total_minutes / 60.0, 2)
    return {
        "total_rows": len(normalized),
        "total_minutes": total_minutes,
        "total_hours": total_hours,
        "total_completed_tasks": total_completed_tasks,
    }


def calculate_total_hours(rows: Iterable[Mapping[str, object]]) -> float:
    total_minutes = 0.0
    for row in rows:
        if "total_minutes" in row and row.get("total_minutes") is not None:
            try:
                total_minutes += max(0.0, float(row.get("total_minutes") or 0.0))
            except (TypeError, ValueError):
                pass
        elif "hours" in row and row.get("hours") is not None:
            try:
                total_minutes += max(0.0, float(row.get("hours") or 0.0)) * 60.0
            except (TypeError, ValueError):
                pass
        elif "duration_minutes" in row and row.get("duration_minutes") is not None:
            try:
                total_minutes += max(0.0, float(row.get("duration_minutes") or 0.0))
            except (TypeError, ValueError):
                pass
    return round(total_minutes / 60.0, 2)


def report_exporter(
    records: Iterable[Mapping[str, object]],
    export_format: str = "csv",
    output_path: str = "",
    username: str = "",
    learner_name: str = "",
    font_path: str | None = None,
) -> str:
    owner = username or learner_name
    fmt = str(export_format or "").strip().lower()
    if fmt == "csv":
        return export_to_csv(records, output_path, username=owner)
    if fmt == "pdf":
        return export_to_pdf(records, output_path, username=owner, font_path=font_path)
    raise ValueError(f"Định dạng không được hỗ trợ: {export_format}")
def _normalize_streak_info(streak_data: dict | None = None) -> tuple[int, int]:
    """Trích xuất (current_streak, longest_streak) an toàn với giá trị mặc định 0."""
    if not streak_data:
        return 0, 0
    current_streak = int(streak_data.get("current_streak", 0) or 0)
    longest_streak = int(streak_data.get("longest_streak", 0) or 0)
    return current_streak, max(longest_streak, current_streak)
def _append_csv_streak_summary(writer, streak_data: dict | None = None) -> None:
    """Ghi dòng thông tin Study Streak vào đầu file CSV."""
    current_streak, longest_streak = _normalize_streak_info(streak_data)
    writer.writerow(["Chuoi ngay hoc lien tiep (Study Streak)", f"{current_streak} ngay"])
    writer.writerow(["Ky luc chuoi ngay hoc dai nhat", f"{longest_streak} ngay"])
def _append_pdf_streak_line(pdf, streak_data: dict | None = None) -> None:
    """Ghi dòng thông tin Study Streak vào nội dung file PDF."""
    current_streak, longest_streak = _normalize_streak_info(streak_data)
    pdf.cell(
        0,
        8,
        txt=f"Chuoi ngay hoc lien tiep (Study Streak): {current_streak} ngay (Ky luc: {longest_streak} ngay)",
        ln=True,
    )