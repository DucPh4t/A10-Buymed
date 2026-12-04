"""Shared checkout rules and command-line interface."""

import argparse
import json
import sys
from pathlib import Path


MAX_AMOUNT = 1_000_000_000
DISCOUNT_THRESHOLD = 600_000
DISCOUNT_CAP = 115_000
FREE_SHIPPING_THRESHOLD = 1_200_000


def is_valid_amount(value):
    # bool is a subclass of int in Python.
    return type(value) is int and 0 <= value <= MAX_AMOUNT


def parse_integer(token):
    # Allow space for the minus sign. Longer tokens exceed the allowed magnitude.
    if len(token) > len(str(MAX_AMOUNT)) + 1:
        return MAX_AMOUNT + 1
    return int(token)


def checkout_order(order, *, discount_base_field):
    order_id = order.get("id") if isinstance(order, dict) else None
    if not isinstance(order_id, str):
        return {"id": None, "error": "INVALID_INPUT"}

    subtotal = order.get("subtotal")
    shipping = order.get("shipping")
    discount_base = order.get(discount_base_field)
    if (
        not is_valid_amount(subtotal)
        or not is_valid_amount(shipping)
        or not is_valid_amount(discount_base)
        or discount_base > subtotal
    ):
        return {"id": order_id, "error": "INVALID_INPUT"}

    automatic_discount = 0
    if discount_base > DISCOUNT_THRESHOLD:
        automatic_discount = min(discount_base * 8 // 100, DISCOUNT_CAP)

    if subtotal >= FREE_SHIPPING_THRESHOLD:
        shipping = 0

    return {
        "id": order_id,
        "automatic_discount": automatic_discount,
        "voucher_discount": 0,
        "shipping": shipping,
        "total": subtotal - automatic_discount + shipping,
    }


def run_cli(checkout, *, description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("input", type=Path, nargs="?", help="JSON file (defaults to stdin)")
    args = parser.parse_args()

    try:
        if args.input is None:
            orders = json.load(sys.stdin, parse_int=parse_integer)
        else:
            with args.input.open(encoding="utf-8") as handle:
                orders = json.load(handle, parse_int=parse_integer)
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        parser.exit(1, f"{parser.prog}: invalid JSON: {error}\n")
    except OSError as error:
        parser.exit(1, f"{parser.prog}: {error}\n")

    if not isinstance(orders, list):
        parser.error("input must be a JSON array")

    print(json.dumps([checkout(order) for order in orders], indent=2))
