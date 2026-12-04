import unittest

from src.report_exporter import (
    build_csv_report,
    build_pdf_report,
    validate_export_params,
)


class TestExportAndValidationUS17(unittest.TestCase):
    def test_csv_report_content_and_bom(self):
        rows = [
            {
                "user_id": 1,
                "record_date": "2026-12-05",
                "total_minutes": 45,
                "completed_tasks": 1,
                "note": "Ôn tập thuật toán",
            }
        ]
        csv_bytes = build_csv_report(rows)
        self.assertTrue(csv_bytes.startswith(b"\xef\xbb\xbf"))
        text = csv_bytes.decode("utf-8-sig")
        self.assertIn("Ôn tập thuật toán", text)
        self.assertIn("45", text)

    def test_pdf_report_header_and_vietnamese_text(self):
        rows = [
            {
                "user_id": 1,
                "record_date": "2026-12-05",
                "total_minutes": 75,
                "completed_tasks": 2,
                "note": "Báo cáo tiến độ học tập",
            }
        ]
        pdf_bytes = build_pdf_report(rows, title="Báo cáo US17")
        self.assertTrue(pdf_bytes.startswith(b"%PDF-"))
        self.assertGreater(len(pdf_bytes), 100)

    def test_validate_export_params_cases(self):
        self.assertEqual(validate_export_params(1, "csv"), (1, "csv"))
        self.assertEqual(validate_export_params(3, "PDF"), (3, "pdf"))

        for bad_uid in (0, -2, "abc"):
            with self.assertRaises(ValueError):
                validate_export_params(bad_uid, "csv")

        for bad_fmt in ("", "doc", "json"):
            with self.assertRaises(ValueError):
                validate_export_params(1, bad_fmt)


if __name__ == "__main__":
    unittest.main()
