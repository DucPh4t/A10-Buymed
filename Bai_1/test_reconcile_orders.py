import csv
import json
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent
SCRIPT = PROJECT_DIR / "reconcile_orders.py"


class ReconcileOrdersTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work_dir = Path(temp.name)

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, args)],
            cwd=self.work_dir,
            capture_output=True,
            text=True,
        )

    def read_csv(self, path):
        with path.open(encoding="utf-8", newline="") as handle:
            return list(csv.reader(handle))

    def test_uses_first_occurrence_and_reason_priority(self):
        source = self.work_dir / "input.csv"
        source.write_text(
            "order_id,customer_id,status,amount,currency\n"
            "O1,C01,COMPLETED,,EUR\n"
            "\n"
            "O1,C01,COMPLETED,,EUR\n"
            "O2,C01,PENDING,,EUR\n"
            "O3,C01,COMPLETED,-1,EUR\n"
            "O4,C01,COMPLETED,5,EUR\n"
            "O5,C02,COMPLETED,0,VND\n"
            "O6,C03,COMPLETED,2,USD\n"
            "O7,C03,COMPLETED,1,VND\n",
            encoding="utf-8",
        )
        output = self.work_dir / "results"
        result = self.run_cli(source, "--output-dir", output)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.read_csv(output / "excluded.csv"), [
            ["row", "order_id", "reason"],
            ["2", "O1", "MISSING_AMOUNT"],
            ["4", "O1", "DUPLICATE"],
            ["5", "O2", "STATUS"],
            ["6", "O3", "NEGATIVE_AMOUNT"],
            ["7", "O4", "CURRENCY"],
        ])
        self.assertEqual(self.read_csv(output / "clean.csv"), [
            ["order_id", "customer_id", "revenue_vnd"],
            ["O5", "C02", "0"],
            ["O6", "C03", "50000"],
            ["O7", "C03", "1"],
        ])
        summary = json.loads((output / "summary.json").read_text(encoding="utf-8"))
        self.assertEqual(summary, {
            "valid_orders": 3,
            "revenue_vnd": 50001,
            "revenue_by_customer": {"C02": 0, "C03": 50001},
        })

    def test_reconciles_provided_data_with_default_cli(self):
        (self.work_dir / "orders.csv").write_bytes((PROJECT_DIR / "orders.csv").read_bytes())
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        clean = self.read_csv(self.work_dir / "clean.csv")[1:]
        excluded = self.read_csv(self.work_dir / "excluded.csv")[1:]
        self.assertEqual(len(clean), 20)
        self.assertEqual(len(excluded), 30)
        self.assertEqual(Counter(row[2] for row in excluded), {
            "DUPLICATE": 5, "STATUS": 22, "MISSING_AMOUNT": 1,
            "NEGATIVE_AMOUNT": 1, "CURRENCY": 1,
        })
        self.assertEqual(sum(int(row[2]) for row in clean), 11010000)
        summary = json.loads((self.work_dir / "summary.json").read_text(encoding="utf-8"))
        self.assertEqual(summary, {
            "valid_orders": 20,
            "revenue_vnd": 11010000,
            "revenue_by_customer": {
                "C01": 2130000, "C02": 1670000, "C03": 1930000, "C04": 460000,
                "C05": 1330000, "C06": 1350000, "C07": 2140000,
            },
        })

    def test_reports_malformed_amount_before_writing_outputs(self):
        (self.work_dir / "orders.csv").write_text(
            "order_id,customer_id,status,amount,currency\n"
            "O1,C01,COMPLETED,1.5,VND\n",
            encoding="utf-8",
        )
        result = self.run_cli()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("row 2 (O1)", result.stderr)
        self.assertIn("amount must be an integer", result.stderr)
        for filename in ("clean.csv", "excluded.csv", "summary.json"):
            self.assertFalse((self.work_dir / filename).exists())
