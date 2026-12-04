import json
import subprocess
import sys
import unittest
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent
SCRIPT = PROJECT_DIR / "checkout_v1.py"


class CheckoutV1Tests(unittest.TestCase):
    def run_cli(self, *args, stdin=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *map(str, args)],
            input=stdin,
            capture_output=True,
            encoding="utf-8",
        )

    def checkout(self, orders):
        result = self.run_cli(stdin=json.dumps(orders))
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_subtotal_boundaries_rounding_and_cap(self):
        # Each row gives subtotal, expected automatic discount, shipping, and total.
        cases = (
            (0, 0, 30_000, 30_000),
            (599_999, 0, 30_000, 629_999),
            (600_000, 0, 30_000, 630_000),
            (600_001, 48_000, 30_000, 582_001),
            (600_012, 48_000, 30_000, 582_012),
            (1_199_999, 95_999, 30_000, 1_134_000),
            (1_200_000, 96_000, 0, 1_104_000),
            (1_437_499, 114_999, 0, 1_322_500),
            (1_437_500, 115_000, 0, 1_322_500),
            (1_500_000, 115_000, 0, 1_385_000),
            (1_000_000_000, 115_000, 0, 999_885_000),
        )
        orders = [
            {"id": str(subtotal), "subtotal": subtotal, "shipping": 30_000}
            for subtotal, _, _, _ in cases
        ]
        expected = [
            {
                "id": str(subtotal),
                "automatic_discount": discount,
                "voucher_discount": 0,
                "shipping": shipping,
                "total": total,
            }
            for subtotal, discount, shipping, total in cases
        ]
        self.assertEqual(self.checkout(orders), expected)

    def test_invalid_order_fields_do_not_stop_other_orders(self):
        orders = [{"id": "first", "subtotal": 0, "shipping": 1_000_000_000}]
        invalid_ids = []
        for field in ("subtotal", "shipping"):
            for index, value in enumerate(
                (True, False, "123", None, 80.0, 80.5, -1, 1_000_000_001)
            ):
                order_id = f"{field}-{index}"
                order = {"id": order_id, "subtotal": 1_200_000, "shipping": 30_000}
                order[field] = value
                orders.append(order)
                invalid_ids.append(order_id)
        orders.extend([
            {"id": "missing-subtotal", "shipping": 0},
            {"id": "missing-shipping", "subtotal": 1_200_000},
            {"id": "last", "subtotal": 0, "shipping": 0, "voucher_discount": 5},
        ])
        invalid_ids.extend(["missing-subtotal", "missing-shipping"])

        self.assertEqual(self.checkout(orders), [
            {
                "id": "first", "automatic_discount": 0, "voucher_discount": 0,
                "shipping": 1_000_000_000, "total": 1_000_000_000,
            },
            *[{"id": order_id, "error": "INVALID_INPUT"} for order_id in invalid_ids],
            {
                "id": "last", "automatic_discount": 0, "voucher_discount": 0,
                "shipping": 0, "total": 0,
            },
        ])

    def test_reads_provided_sample_from_file(self):
        result = self.run_cli(PROJECT_DIR / "sample_v1.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [
            {
                "id": "S1", "automatic_discount": 0, "voucher_discount": 0,
                "shipping": 30_000, "total": 30_000,
            },
            {
                "id": "S2", "automatic_discount": 0, "voucher_discount": 0,
                "shipping": 30_000, "total": 30_001,
            },
            {
                "id": "S3", "automatic_discount": 0, "voucher_discount": 0,
                "shipping": 30_000, "total": 629_999,
            },
        ])

    def test_handles_empty_batch_and_non_order_items(self):
        self.assertEqual(self.checkout([]), [])
        self.assertEqual(
            self.checkout([None, {"subtotal": 200, "shipping": 0}]),
            [{"id": None, "error": "INVALID_INPUT"}] * 2,
        )

    def test_oversized_json_integer_does_not_abort_batch(self):
        huge_integer = "9" * 4_400
        payload = (
            f'[{{"id":"oversized","subtotal":{huge_integer},"shipping":0}},'
            f'{{"id":"next","subtotal":0,"shipping":0,"extra":{huge_integer}}}]'
        )
        result = self.run_cli(stdin=payload)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [
            {"id": "oversized", "error": "INVALID_INPUT"},
            {
                "id": "next", "automatic_discount": 0, "voucher_discount": 0,
                "shipping": 0, "total": 0,
            },
        ])

    def test_rejects_invalid_batch_json(self):
        for payload, diagnostic in (("{}", "JSON array"), ("[", "invalid JSON")):
            with self.subTest(payload=payload):
                result = self.run_cli(stdin=payload)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertIn(diagnostic, result.stderr)
