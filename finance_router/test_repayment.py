import unittest
from decimal import Decimal

from repayment import build_repayment_schedule


class TestRepaymentSchedule(unittest.TestCase):

    def test_micro_finance_has_eleven_quarterly_payments(self):
        result = build_repayment_schedule(
            loan_amount="125000",
            annual_interest_rate="6.5",
            tenure_months=36,
            moratorium_months=3,
        )

        self.assertEqual(result["number_of_quarters"], 11)
        self.assertEqual(
            result["installments"][-1]["closing_balance"],
            Decimal("0.00"),
        )

    def test_term_loan_has_twenty_six_quarterly_payments(self):
        result = build_repayment_schedule(
            loan_amount="900000",
            annual_interest_rate="8",
            tenure_months=84,
            moratorium_months=6,
        )

        self.assertEqual(result["number_of_quarters"], 26)
        self.assertEqual(
            result["installments"][-1]["closing_balance"],
            Decimal("0.00"),
        )

    def test_total_repayment_includes_interest(self):
        result = build_repayment_schedule(
            loan_amount="900000",
            annual_interest_rate="8",
            tenure_months=84,
            moratorium_months=6,
        )

        self.assertGreater(
            result["total_repayment"],
            result["loan_amount"],
        )

    def test_tenure_must_exceed_moratorium(self):
        with self.assertRaises(ValueError):
            build_repayment_schedule(
                loan_amount="100000",
                annual_interest_rate="8",
                tenure_months=6,
                moratorium_months=6,
            )

    def test_repayment_period_must_fit_quarters(self):
        with self.assertRaises(ValueError):
            build_repayment_schedule(
                loan_amount="100000",
                annual_interest_rate="8",
                tenure_months=37,
                moratorium_months=3,
            )


if __name__ == "__main__":
    unittest.main()