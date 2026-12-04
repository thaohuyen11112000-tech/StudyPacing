import csv
import io
from typing import Iterable, Mapping


def build_csv_report(rows: Iterable[Mapping[str, object]]) -> bytes:
    buffer = io.StringIO()
    fieldnames = ["user_id", "record_date", "total_minutes", "completed_tasks", "note"]
    writer = csv.DictWriter(buffer, fieldnames=fieldnames)
    writer.writeheader()
    for row in rows:
        writer.writerow({k: row.get(k, "") for k in fieldnames})
    return buffer.getvalue().encode("utf-8-sig")
from fpdf import FPDF


def build_pdf_report(rows: Iterable[Mapping[str, object]], title: str = "Bao cao hoc tap US05") -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", size=14)
    pdf.cell(0, 10, txt=title, ln=True)
    pdf.set_font("Helvetica", size=10)

    for row in rows:
        line = (
            f"User {row.get('user_id', '')} | {row.get('record_date', '')} | "
            f"{row.get('total_minutes', 0)} min | Tasks: {row.get('completed_tasks', 0)} | "
            f"{row.get('note', '')}"
        )
        pdf.multi_cell(0, 7, txt=line)

    raw_out = pdf.output()
    if isinstance(raw_out, (bytes, bytearray)):
        return bytes(raw_out)
    return raw_out.encode("latin-1")