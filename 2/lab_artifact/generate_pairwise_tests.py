"""Generate constrained pairwise tests with allpairspy."""

from collections import OrderedDict
import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".lab_deps"))

from allpairspy import AllPairs

from checkout_shipping import validate_order


PARAMETERS = OrderedDict(
    [
        ("customer", ["guest", "member", "employee"]),
        ("destination", ["domestic", "alaska_hawaii", "international"]),
        ("shipping_speed", ["standard", "express", "overnight", "pickup"]),
        ("cart_total", ["low", "free_ship_threshold", "high"]),
        ("payment", ["card", "paypal", "gift_card", "invoice"]),
        ("promo", ["none", "free_shipping", "employee_discount", "international_saver"]),
        ("gift_wrap", ["no", "yes"]),
        ("hazmat", ["no", "yes"]),
    ]
)


def valid_partial(row):
    partial_order = {
        name: value
        for name, value in zip(PARAMETERS.keys(), row)
        if value is not None
    }

    # Reuse the artifact's rules, but only check a rule after all of the
    # fields it needs are present in the partial row that allpairspy provides.
    def has(*names):
        return all(name in partial_order for name in names)

    if has("shipping_speed", "destination"):
        if (
            partial_order["shipping_speed"] == "pickup"
            and partial_order["destination"] != "domestic"
        ):
            return False
        if (
            partial_order["shipping_speed"] == "overnight"
            and partial_order["destination"] == "international"
        ):
            return False

    if has("hazmat", "destination"):
        if partial_order["hazmat"] == "yes" and partial_order["destination"] == "international":
            return False

    if has("hazmat", "shipping_speed"):
        if partial_order["hazmat"] == "yes" and partial_order["shipping_speed"] == "overnight":
            return False

    if has("payment", "customer"):
        if partial_order["payment"] == "invoice" and partial_order["customer"] == "guest":
            return False

    if has("payment", "cart_total"):
        if partial_order["payment"] == "gift_card" and partial_order["cart_total"] == "high":
            return False

    if has("promo", "cart_total"):
        if partial_order["promo"] == "free_shipping" and partial_order["cart_total"] == "low":
            return False

    if has("promo", "customer"):
        if partial_order["promo"] == "employee_discount" and partial_order["customer"] != "employee":
            return False
        if partial_order["customer"] == "employee" and partial_order["promo"] == "international_saver":
            return False

    if has("promo", "destination"):
        if partial_order["promo"] == "international_saver" and partial_order["destination"] != "international":
            return False

    if has("shipping_speed", "gift_wrap"):
        if partial_order["shipping_speed"] == "pickup" and partial_order["gift_wrap"] == "yes":
            return False

    return True


def main():
    names = list(PARAMETERS.keys())
    rows = [dict(zip(names, values)) for values in AllPairs(PARAMETERS, filter_func=valid_partial)]

    invalid_rows = [row for row in rows if validate_order(row)]
    if invalid_rows:
        raise RuntimeError(f"generated invalid rows: {invalid_rows}")

    output_dir = Path(__file__).resolve().parent / "generated"
    output_dir.mkdir(exist_ok=True)

    with (output_dir / "checkout_shipping_pairwise.json").open("w", encoding="utf-8") as file:
        json.dump(rows, file, indent=2)
        file.write("\n")

    with (output_dir / "checkout_shipping_pairwise.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=names)
        writer.writeheader()
        writer.writerows(rows)

    print(f"generated {len(rows)} constrained pairwise tests")
    print(f"wrote {output_dir / 'checkout_shipping_pairwise.json'}")
    print(f"wrote {output_dir / 'checkout_shipping_pairwise.csv'}")


if __name__ == "__main__":
    main()
