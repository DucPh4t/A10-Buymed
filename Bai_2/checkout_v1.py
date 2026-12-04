"""Calculate v1 checkout totals for a JSON array of orders."""

from checkout_common import checkout_order as checkout_with_discount_base
from checkout_common import run_cli


def checkout_order(order):
    return checkout_with_discount_base(order, discount_base_field="subtotal")


def main():
    run_cli(checkout_order, description=__doc__)


if __name__ == "__main__":
    main()
