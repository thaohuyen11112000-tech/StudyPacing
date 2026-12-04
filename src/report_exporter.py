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