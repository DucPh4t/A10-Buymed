"""Calculate v2 checkout totals using the eligible portion of each order."""

from checkout_common import checkout_order as checkout_with_discount_base
from checkout_common import run_cli


def checkout_order(order):
    return checkout_with_discount_base(order, discount_base_field="eligible")


def main():
    run_cli(checkout_order, description=__doc__)


if __name__ == "__main__":
    main()
