import unittest
from app.logic import validate_transaction, money

class ValidationTests(unittest.TestCase):
    def test_valid_transaction(self):
        errors, amount = validate_transaction('Income','12.50','Wolt','2026-12-04')
        self.assertEqual(errors,{})
        self.assertEqual(amount,12.5)

    def test_invalid_amount_and_date(self):
        errors, _ = validate_transaction('Expense','abc','Fuel','04/12/2026')
        self.assertIn('amount',errors)
        self.assertIn('date',errors)

    def test_zero_amount_rejected(self):
        errors, _ = validate_transaction('Expense','0','Fuel','2026-12-04')
        self.assertIn('amount',errors)

    def test_currency_format(self):
        self.assertEqual(money(5,'EUR'),'€5.00')

if __name__ == '__main__': unittest.main()
