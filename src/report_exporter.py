import csv
import io
from pathlib import Path
from typing import Iterable, Mapping

from fpdf import FPDF

CSV_FIELDNAMES = ["user_id", "record_date", "total_minutes", "completed_tasks", "note"]


def build_csv_report(rows: Iterable[Mapping[str, object]]) -> bytes:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=CSV_FIELDNAMES)
    writer.writeheader()
    for row in rows:
        writer.writerow({key: row.get(key, "") for key in CSV_FIELDNAMES})
    return buffer.getvalue().encode("utf-8-sig")


def build_pdf_report(
    rows: Iterable[Mapping[str, object]],
    title: str = "Bao cao hoc tap US05",
) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", size=14)
    pdf.cell(0, 10, text=title, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=10)

    for row in rows:
        line = (
            f"User {row.get('user_id', '')} | {row.get('record_date', '')} | "
            f"{row.get('total_minutes', 0)} min | Tasks: {row.get('completed_tasks', 0)} | "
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
    path.write_bytes(build_pdf_report(rows, title=f"Bao cao hoc tap - {username}"))
    return str(path)