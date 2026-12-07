import unittest

import bank


class BankTest(unittest.TestCase):
    def test_withdraw(self):
        self.assertEqual(bank.withdraw(100, 30), 70)

    def test_zero_amount_raises(self):
        with self.assertRaises(ValueError):
            bank.withdraw(100, 0)


if __name__ == "__main__":
    unittest.main()
