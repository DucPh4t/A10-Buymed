import json
import subprocess
import sys
import unittest
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent


class CheckoutV2Tests(unittest.TestCase):
    def run_checkout(self, script, *args, orders=None):
        result = subprocess.run(
            [sys.executable, str(PROJECT_DIR / script), *map(str, args)],
            input=json.dumps(orders) if orders is not None else None,
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_discount_uses_eligible_and_shipping_uses_full_subtotal(self):
        # subtotal, eligible, automatic discount, shipping, total
        cases = (
            (900_000, 600_000, 0, 30_000, 930_000),
            (900_000, 600_001, 48_000, 30_000, 882_000),
            (1_199_999, 700_000, 56_000, 30_000, 1_173_999),
            (1_200_000, 0, 0, 0, 1_200_000),
            (1_200_000, 600_012, 48_000, 0, 1_152_000),
            (2_000_000, 1_437_499, 114_999, 0, 1_885_001),
            (2_000_000, 1_437_500, 115_000, 0, 1_885_000),
            (2_000_000, 1_500_000, 115_000, 0, 1_885_000),
        )
        orders = [
            {"id": str(i), "subtotal": subtotal, "eligible": eligible, "shipping": 30_000}
            for i, (subtotal, eligible, _, _, _) in enumerate(cases)
        ]
        expected = [
            {
                "id": str(i), "automatic_discount": discount, "voucher_discount": 0,
                "shipping": shipping, "total": total,
            }
            for i, (_, _, discount, shipping, total) in enumerate(cases)
        ]
        self.assertEqual(self.run_checkout("checkout_v2.py", orders=orders), expected)

    def test_invalid_items_preserve_ids_and_do_not_stop_batch(self):
        base = {"subtotal": 1_200_000, "shipping": 30_000}
        invalid = [
            {"id": "missing", **base},
            *[
                {"id": f"eligible-{i}", **base, "eligible": value}
                for i, value in enumerate((-1, 1_200_001, True, False, "123", None, 1.0, 1.5))
            ],
            {"id": "invalid-subtotal", **base, "subtotal": True, "eligible": 0},
            {"id": "invalid-shipping", **base, "shipping": None, "eligible": 0},
        ]
        orders = [
            {"id": "first", **base, "eligible": 0},
            *invalid,
            {"id": "last", "subtotal": 700_000, "eligible": 650_000, "shipping": 30_000},
        ]
        self.assertEqual(self.run_checkout("checkout_v2.py", orders=orders), [
            {
                "id": "first", "automatic_discount": 0, "voucher_discount": 0,
                "shipping": 0, "total": 1_200_000,
            },
            *[{"id": order["id"], "error": "INVALID_INPUT"} for order in invalid],
            {
                "id": "last", "automatic_discount": 52_000, "voucher_discount": 0,
                "shipping": 30_000, "total": 678_000,
            },
        ])

    def test_eligible_equal_to_subtotal_matches_complete_v1_output(self):
        v1_orders = json.loads(
            (PROJECT_DIR / "v1_compatibility_input.json").read_text(encoding="utf-8")
        )
        v1_output = json.loads(
            (PROJECT_DIR / "v1_compatibility_output.json").read_text(encoding="utf-8")
        )
        v2_orders = [{**order, "eligible": order["subtotal"]} for order in v1_orders]
        v2_output = self.run_checkout("checkout_v2.py", orders=v2_orders)
        self.assertEqual(v2_output, v1_output)
        self.assertEqual(len(v2_output), 39)
        self.assertTrue(all("total" in order for order in v2_output))

    def test_reads_provided_v2_sample_from_file(self):
        result = self.run_checkout("checkout_v2.py", PROJECT_DIR / "sample_v2.json")
        expected = [
            {
                "id": order_id, "automatic_discount": 0, "voucher_discount": 0,
                "shipping": 30_000, "total": total,
            }
            for order_id, total in (("S1", 30_000), ("S2", 30_001), ("S3", 629_999))
        ]
        self.assertEqual(result, expected)
