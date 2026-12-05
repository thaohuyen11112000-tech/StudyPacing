import csv
import io
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Iterable, Mapping

from fpdf import FPDF

CSV_FIELDNAMES = ["user_id", "record_date", "total_minutes", "completed_tasks", "note"]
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
        if os.path.exists(candidate):
            return candidate
    return None


def _apply_vietnamese_font(pdf: FPDF, size: int) -> str:
    font_path = _find_vietnamese_font_path()
    if not font_path:
        raise FileNotFoundError(
            "Không tìm thấy font tiếng Việt (arial.ttf hoặc tahoma.ttf) để xuất PDF có dấu."
        )
    font_name = "VNFont"
    pdf.add_font(font_name, "", font_path)
    pdf.set_font(font_name, size=size)
    return font_name


def build_csv_report(rows: Iterable[Mapping[str, object]]) -> bytes:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=CSV_FIELDNAMES)
    writer.writeheader()
    for row in rows:
        writer.writerow({key: row.get(key, "") for key in CSV_FIELDNAMES})
    return buffer.getvalue().encode("utf-8-sig")


def build_pdf_report(
    rows: Iterable[Mapping[str, object]],
    title: str = "Báo cáo học tập US05",
) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    _apply_vietnamese_font(pdf, size=14)
    pdf.cell(0, 10, text=str(title), new_x="LMARGIN", new_y="NEXT")
    _apply_vietnamese_font(pdf, size=10)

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
) -> str:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [
        {
            "user_id": username,
            "record_date": "",
            "total_minutes": round(float(record.get("hours", 0.0)) * 60),
            "completed_tasks": 1
            if str(record.get("status", "")).lower()
            in ("done", "completed", "hoàn thành", "hoan thanh")
            else 0,
            "note": f"{record.get('exercise', '')} ({record.get('status', '')})",
        }
        for record in records
    ]
    path.write_bytes(build_csv_report(rows))
    return str(path)


def export_to_pdf(
    records: Iterable[Mapping[str, object]],
    output_path: str,
    username: str = "",
) -> str:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [
        {
            "user_id": username,
            "record_date": "",
            "total_minutes": round(float(record.get("hours", 0.0)) * 60),
            "completed_tasks": 1
            if str(record.get("status", "")).lower()
            in ("done", "completed", "hoàn thành", "hoan thanh")
            else 0,
            "note": f"{record.get('exercise', '')} ({record.get('status', '')})",
        }
        for record in records
    ]
    path.write_bytes(build_pdf_report(rows, title=f"Báo cáo học tập - {username}"))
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