"""Reconcile the A10 order CSV and generate the three reporting files."""

import argparse
import csv
import json
import re
from pathlib import Path


VND_RATES = {"VND": 1, "USD": 25_000}
INPUT_FIELDS = {"order_id", "customer_id", "status", "amount", "currency"}


def assess_order(order, is_duplicate, row_number):
    if is_duplicate:
        return None, "DUPLICATE"
    if order["status"] != "COMPLETED":
        return None, "STATUS"

    amount_text = (order["amount"] or "").strip()
    if not amount_text:
        return None, "MISSING_AMOUNT"
    if re.fullmatch(r"[+-]?[0-9]+", amount_text) is None:
        raise ValueError(f"row {row_number} ({order['order_id']}): amount must be an integer")

    amount = int(amount_text)
    if amount < 0:
        return None, "NEGATIVE_AMOUNT"
    rate = VND_RATES.get(order["currency"])
    if rate is None:
        return None, "CURRENCY"
    return amount * rate, None


def reconcile_orders(input_path):
    seen_ids = set()
    clean = []
    excluded = []
    revenue_by_customer = {}

    with input_path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        missing_fields = INPUT_FIELDS.difference(reader.fieldnames or ())
        if missing_fields:
            raise ValueError(f"missing CSV columns: {', '.join(sorted(missing_fields))}")

        for order in reader:
            order_id = order["order_id"]
            is_duplicate = order_id in seen_ids
            seen_ids.add(order_id)

            row_number = reader.line_num
            revenue, reason = assess_order(order, is_duplicate, row_number)
            if reason is not None:
                excluded.append((row_number, order_id, reason))
                continue

            customer_id = order["customer_id"]
            clean.append((order_id, customer_id, revenue))
            revenue_by_customer[customer_id] = revenue_by_customer.get(customer_id, 0) + revenue

    summary = {
        "valid_orders": len(clean),
        "revenue_vnd": sum(revenue_by_customer.values()),
        "revenue_by_customer": revenue_by_customer,
    }
    return clean, excluded, summary


def write_csv(path, headers, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(headers)
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", default=Path("orders.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("."))
    args = parser.parse_args()

    try:
        clean, excluded, summary = reconcile_orders(args.input)
        args.output_dir.mkdir(parents=True, exist_ok=True)
        write_csv(args.output_dir / "clean.csv", ("order_id", "customer_id", "revenue_vnd"), clean)
        write_csv(args.output_dir / "excluded.csv", ("row", "order_id", "reason"), excluded)
        (args.output_dir / "summary.json").write_text(
            json.dumps(summary, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")

    print(f"{len(clean)} valid orders, {len(excluded)} excluded rows, "
          f"{summary['revenue_vnd']:,} VND revenue")


if __name__ == "__main__":
    main()
