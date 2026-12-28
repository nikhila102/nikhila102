import unittest
from invoice import check


class InvoiceTests(unittest.TestCase):
    def test_currency_and_evidence(self):
        result = check("Tax 0.01\nSubtotal: $1,000.09\nTotal 1000.10")
        self.assertEqual(result["status"], "balanced")
        self.assertEqual(result["evidence"]["subtotal"]["line"], 2)

    def test_one_cent(self):
        result = check("Net amount 0.10\nSales tax 0.20\nAmount due 0.29")
        self.assertEqual(result["difference_cents"], -1)
        self.assertEqual(result["status"], "review")

    def test_missing(self):
        self.assertIn("Missing tax", check("Subtotal 1.00\nTotal 1.00")["issues"])

    def test_duplicate_alias(self):
        result = check("Subtotal 1.00\nTax 0.00\nTotal 1.00\nAmount due 2.00")
        self.assertIn("Duplicate total", result["issues"])

    def test_malformed(self):
        for price in ("1,00.00", "1.O0", "-1.00", "1.000"):
            self.assertIn("Invalid total", check("Total " + price)["issues"])

    def test_extra_charge(self):
        result = check("Subtotal 1.00\nTax 0.00\nTotal 1.00\nFee 2.00")
        self.assertEqual(result["status"], "review")
