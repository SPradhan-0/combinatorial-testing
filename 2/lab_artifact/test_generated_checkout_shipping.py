"""Run the generated pairwise test suite against the checkout artifact."""

import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from checkout_shipping import quote_order, validate_order


TEST_CASES = json.loads(
    (Path(__file__).resolve().parent / "generated" / "checkout_shipping_pairwise.json").read_text(
        encoding="utf-8"
    )
)


class GeneratedCheckoutShippingTests(unittest.TestCase):
    def test_generated_cases_are_valid_and_quoteable(self):
        for case_number, order in enumerate(TEST_CASES, start=1):
            with self.subTest(case=case_number, order=order):
                self.assertEqual([], validate_order(order))

                quote = quote_order(order)

                self.assertGreaterEqual(quote["shipping"], 0)
                self.assertGreater(quote["total"], 0)
                if order["promo"] != "employee_discount":
                    self.assertGreaterEqual(quote["total"], quote["cart_total"])
                self.assertEqual(
                    order["payment"] == "invoice" or order["hazmat"] == "yes",
                    quote["manual_review"],
                )

                if order["shipping_speed"] == "pickup" and order["gift_wrap"] == "no":
                    self.assertEqual(0, quote["shipping"])

                if order["promo"] == "free_shipping" and order["gift_wrap"] == "no":
                    self.assertEqual(0, quote["shipping"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
