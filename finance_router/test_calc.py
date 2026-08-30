import unittest
from decimal import Decimal

from calc import evaluate_margin, get_business_category_reference


class TestEvaluateMargin(unittest.TestCase):

    def test_term_loan_with_exact_required_margin(self):
        result = evaluate_margin(
            project_cost="1000000",
            available_margin_capital="100000",
            maximum_finance_percentage="90",
            maximum_loan_cap="4500000",
        )

        self.assertEqual(
            result["maximum_eligible_loan"],
            Decimal("900000.00"),
        )
        self.assertEqual(
            result["required_margin"],
            Decimal("100000.00"),
        )
        self.assertTrue(result["is_margin_sufficient"])
        self.assertEqual(
            result["margin_difference"],
            Decimal("0.00"),
        )

    def test_insufficient_margin_is_detected(self):
        result = evaluate_margin(
            project_cost="1000000",
            available_margin_capital="90000",
            maximum_finance_percentage="90",
            maximum_loan_cap="4500000",
        )

        self.assertFalse(result["is_margin_sufficient"])
        self.assertEqual(
            result["margin_difference"],
            Decimal("-10000.00"),
        )

    def test_micro_finance_loan_cap_overrides_90_percent(self):
        result = evaluate_margin(
            project_cost="140000",
            available_margin_capital="14000",
            maximum_finance_percentage="90",
            maximum_loan_cap="125000",
        )

        self.assertEqual(
            result["percentage_based_loan"],
            Decimal("126000.00"),
        )
        self.assertEqual(
            result["maximum_eligible_loan"],
            Decimal("125000.00"),
        )
        self.assertEqual(
            result["required_margin"],
            Decimal("15000.00"),
        )
        self.assertFalse(result["is_margin_sufficient"])

    def test_project_cost_must_be_positive(self):
        with self.assertRaises(ValueError):
            evaluate_margin(
                project_cost="0",
                available_margin_capital="10000",
                maximum_finance_percentage="90",
                maximum_loan_cap="125000",
            )

class TestBusinessCategoryReference(unittest.TestCase):

    def test_known_category_returns_verified_reference(self):
        reference = get_business_category_reference("dairy")

        assert isinstance(reference, dict)
        self.assertEqual(reference["business_category"], "dairy")
        self.assertIn(
            "kviconline.gov.in",
            reference["source_url"],
        )

    def test_category_lookup_is_case_insensitive(self):
        reference = get_business_category_reference("  Dairy  ")

        assert isinstance(reference, dict)
        self.assertEqual(reference["business_category"], "dairy")

    def test_unknown_category_returns_none(self):
        reference = get_business_category_reference("retail")

        self.assertIsNone(reference)

    def test_no_category_returns_none(self):
        reference = get_business_category_reference(None)

        self.assertIsNone(reference)
if __name__ == "__main__":
    unittest.main()