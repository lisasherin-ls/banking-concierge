import unittest

from concierge.mock_data import CUSTOMERS, TRANSACTIONS
from concierge.tools import account_lookup, recent_transactions


class CustomerToolTests(unittest.TestCase):
    def test_1_account_lookup_normalizes_customer_id(self):
        result = account_lookup.invoke({"customer_id": " cust-0004 "})

        self.assertEqual(result, CUSTOMERS["CUST-0004"])

    def test_2_recent_transactions_normalizes_customer_id(self):
        result = recent_transactions.invoke({"customer_id": " cust-0001 "})

        self.assertEqual(result, TRANSACTIONS["CUST-0001"][:5])

    def test_3_account_lookup_rejects_unknown_customer_id(self):
        with self.assertRaises(ValueError):
            account_lookup.invoke({"customer_id": "CUST-9999"})

    def test_4_account_lookup_preserves_uppercase_x_outage(self):
        with self.assertRaises(RuntimeError):
            account_lookup.invoke({"customer_id": "X-CUST-0001"})

    def test_5_account_lookup_lowercase_x_does_not_trigger_outage(self):
        with self.assertRaises(ValueError):
            account_lookup.invoke({"customer_id": "x-cust-0001"})

    def test_6_account_lookup_documents_customer_id_format(self):
        self.assertIn("CUST-####", account_lookup.description)
        self.assertIn("CUST-0001", account_lookup.description)


if __name__ == "__main__":
    unittest.main()
