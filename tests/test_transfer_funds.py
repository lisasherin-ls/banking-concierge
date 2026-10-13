import importlib
import os
import unittest

os.environ.setdefault("OPENAI_API_KEY", "test")

transfer_funds = importlib.import_module("concierge.tools").transfer_funds


class TransferFundsTests(unittest.TestCase):
    def test_submits_transfer_between_owned_accounts(self):
        result = transfer_funds.invoke(
            {
                "customer_id": "CUST-0002",
                "from_account": "2233",
                "to_account": "4455",
                "amount": 500,
            }
        )

        self.assertEqual(result["status"], "submitted")
        self.assertTrue(result["confirmation"])

    def test_rejects_missing_or_malformed_customer(self):
        for customer_id in ("CUST-9999", "bad-id"):
            with self.subTest(customer_id=customer_id):
                with self.assertRaisesRegex(ValueError, "CUST-####"):
                    transfer_funds.invoke(
                        {
                            "customer_id": customer_id,
                            "from_account": "2233",
                            "to_account": "4455",
                            "amount": 500,
                        }
                    )

    def test_rejects_accounts_not_owned_by_customer(self):
        for from_account, to_account in (("2233", "1234"), ("9999", "4455")):
            with self.subTest(from_account=from_account, to_account=to_account):
                with self.assertRaisesRegex(ValueError, "belong to customer"):
                    transfer_funds.invoke(
                        {
                            "customer_id": "CUST-0002",
                            "from_account": from_account,
                            "to_account": to_account,
                            "amount": 500,
                        }
                    )

    def test_rejects_identical_accounts(self):
        with self.assertRaisesRegex(ValueError, "must be different"):
            transfer_funds.invoke(
                {
                    "customer_id": "CUST-0002",
                    "from_account": "2233",
                    "to_account": "2233",
                    "amount": 500,
                }
            )

    def test_rejects_insufficient_balance(self):
        with self.assertRaisesRegex(ValueError, "balance is insufficient"):
            transfer_funds.invoke(
                {
                    "customer_id": "CUST-0003",
                    "from_account": "9912",
                    "to_account": "9911",
                    "amount": 100,
                }
            )


if __name__ == "__main__":
    unittest.main()
