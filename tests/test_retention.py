import unittest
from datetime import datetime

from main import CHECK_DATE, load_json
from src.retention_checker import RetentionChecker, add_months
from src.deletion_manager import DeletionManager
from src.data_minimization import audit_mh01


class TestRetention(unittest.TestCase):
    def setUp(self):
        self.checker = RetentionChecker()
        self.rows = load_json("retention_records.json")

    def test_due_and_active_per_store(self):
        checked = self.checker.check_batch(self.rows, CHECK_DATE)
        self.assertEqual({r["store"] for r in checked if r["is_expired"]},
                         {f"KHO-{n:02}" for n in range(1, 8)})
        self.assertEqual({r["store"] for r in checked if r["status"] == "ACTIVE"},
                         {f"KHO-{n:02}" for n in range(1, 8)})

    def test_deletion(self):
        result = DeletionManager().delete_expired(self.rows, CHECK_DATE)
        self.assertEqual(result["total_records"], result["deleted_count"] + result["remaining_count"])
        self.assertTrue(all(r["verified"] for r in result["deletion_evidence"]))
        after = self.checker.check_batch(result["remaining_records"], CHECK_DATE)
        self.assertFalse(any(r["is_expired"] for r in after))
        self.assertEqual(sum(r["status"] == "HOLD" for r in after), 1)

    def test_zero_retention_and_source_limit(self):
        checked = self.checker.check_batch(self.rows, CHECK_DATE)
        for row in checked:
            if row["data_type"] in ("prompt", "response") and row["status"] == "EXPIRED":
                self.assertIn(row["overdue_seconds"], (0, 30))
        vector = next(row for row in checked if row["data_type"] == "embedding")
        self.assertTrue(vector["is_overdue"])
        self.assertEqual(vector["overdue_days"], 1)

    def test_calendar_months(self):
        self.assertEqual(add_months(datetime(2024, 2, 29), 12), datetime(2025, 2, 28))

    def test_mh01(self):
        fields, metrics = audit_mh01()
        self.assertEqual(metrics["row_count"], 30)
        self.assertEqual(len(fields), 6)
        self.assertEqual(metrics["data_minimization_rate"], 100)
        self.assertTrue(metrics["valid_unique_pseudo_ids"])
        self.assertTrue(metrics["column_allowlist_match"])
        self.assertEqual(metrics["regex_flagged_rows"], 0)
