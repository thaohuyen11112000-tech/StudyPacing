import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from src.report_exporter import (
    build_csv_report,
    build_pdf_report,
    build_report_filename,
    export_to_csv,
    export_to_pdf,
    normalize_report_rows,
    sanitize_filename_part,
    summarize_report_rows,
    validate_export_params,
)


class TestReportExporterUS05(unittest.TestCase):
    def test_build_csv_report_utf8_bom_and_rows(self):
        rows = [
            {
                "user_id": 1,
                "record_date": "2026-12-05",
                "total_minutes": 90,
                "completed_tasks": 2,
                "note": "Học SQLite và FastAPI",
            }
        ]
        data = build_csv_report(rows)
        self.assertTrue(data.startswith(b"\xef\xbb\xbf"))
        decoded = data.decode("utf-8-sig")
        self.assertIn("Học SQLite và FastAPI", decoded)

    def test_build_pdf_report_returns_valid_pdf_header(self):
        rows = [
            {
                "user_id": 1,
                "record_date": "2026-12-05",
                "total_minutes": 60,
                "completed_tasks": 1,
                "note": "Báo cáo tiếng Việt có dấu",
            }
        ]
        pdf_bytes = build_pdf_report(rows, title="Báo cáo học tập US05")
        self.assertTrue(pdf_bytes.startswith(b"%PDF-"))
        self.assertGreater(len(pdf_bytes), 100)

    def test_normalize_and_filename_helpers(self):
        normalized = normalize_report_rows(
            [
                {
                    "user_id": " 1 ",
                    "record_date": "2026-12-05",
                    "total_minutes": -15,
                    "completed_tasks": "3",
                    "note": "  Ôn tập  ",
                }
            ]
        )
        self.assertEqual(normalized[0]["total_minutes"], 0)
        self.assertEqual(normalized[0]["completed_tasks"], 3)
        self.assertEqual(normalized[0]["note"], "Ôn tập")

        self.assertEqual(sanitize_filename_part("Nguyễn Văn A!@#"), "Nguy_n_V_n_A")
        fname = build_report_filename(1, "csv", datetime(2026, 12, 5, 1, 20))
        self.assertEqual(fname, "Bao_Cao_User_1_20261205_0120.csv")

    def test_validate_export_params_valid_and_invalid(self):
        uid, fmt = validate_export_params(2, "PDF")
        self.assertEqual((uid, fmt), (2, "pdf"))

        with self.assertRaises(ValueError):
            validate_export_params(0, "csv")

        with self.assertRaises(ValueError):
            validate_export_params(1, "xlsx")

    def test_export_to_csv_and_pdf_files(self):
        records = [{"exercise": "Làm bài tập SQL", "status": "done", "hours": 1.5}]
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = export_to_csv(records, str(Path(tmpdir) / "out.csv"), "thao_vy")
            pdf_path = export_to_pdf(records, str(Path(tmpdir) / "out.pdf"), "thao_vy")
            self.assertTrue(Path(csv_path).exists())
            self.assertTrue(Path(pdf_path).exists())
            self.assertGreater(Path(pdf_path).stat().st_size, 100)

    def test_summarize_report_rows(self):
        rows = [
            {
                "user_id": 1,
                "record_date": "2026-12-05",
                "total_minutes": 90,
                "completed_tasks": 2,
                "note": "Buổi sáng",
            },
            {
                "user_id": 1,
                "record_date": "2026-12-05",
                "total_minutes": 30,
                "completed_tasks": 1,
                "note": "Buổi tối",
            },
        ]
        summary = summarize_report_rows(rows)
        self.assertEqual(summary["total_rows"], 2)
        self.assertEqual(summary["total_minutes"], 120)
        self.assertEqual(summary["total_hours"], 2.0)
        self.assertEqual(summary["total_completed_tasks"], 3)

        empty_summary = summarize_report_rows([])
        self.assertEqual(empty_summary["total_rows"], 0)
        self.assertEqual(empty_summary["total_minutes"], 0)
        self.assertEqual(empty_summary["total_hours"], 0.0)
        self.assertEqual(empty_summary["total_completed_tasks"], 0)


if __name__ == "__main__":
    unittest.main()
