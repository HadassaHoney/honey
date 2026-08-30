import unittest
from decimal import Decimal

from financial_plan import create_financial_plan


class TestFinancialPlan(unittest.TestCase):

    def test_ready_for_channel_partner_assessment(self):
        result = create_financial_plan(
            available_margin_capital="100000",
        )

        self.assertEqual(
            result["application_readiness"],
            "ready_for_channel_partner_assessment",
        )

        financial_check = result.get("financial_check")
        assert isinstance(financial_check, dict)
        self.assertEqual(
            financial_check["maximum_eligible_loan"],
            Decimal("900000.00"),
        )
    def test_plan_includes_category_reference_when_matched(self):
        result = create_financial_plan(
            available_margin_capital="100000",
            business_category="dairy",
        )

        category_reference = result.get("category_reference")
        assert isinstance(category_reference, dict)
        self.assertEqual(
            category_reference["business_category"],
            "dairy",
        )

    def test_plan_has_no_category_reference_when_unmatched(self):
        result = create_financial_plan(
            available_margin_capital="100000",
            business_category="retail",
        )

        self.assertIsNone(result.get("category_reference"))

    def test_micro_cap_requires_more_margin(self):
        result = create_financial_plan(
            available_margin_capital="14000",
        )

        self.assertEqual(
            result["application_readiness"],
            "needs_more_margin_capital",
        )

    def test_unsupported_project_cost(self):
        result = create_financial_plan(
            available_margin_capital="600000",
        )

        self.assertEqual(
            result["application_readiness"],
            "outside_supported_scheme_range",
        )

    def test_plan_contains_quarterly_repayment_estimate(self):
        result = create_financial_plan(
            available_margin_capital="100000",
        )

        repayment_estimate = result.get("repayment_estimate")
        assert isinstance(repayment_estimate, dict)

        self.assertEqual(
            repayment_estimate["number_of_quarters"],
            26,
        )
        self.assertEqual(
            repayment_estimate["repayment_frequency"],
            "quarterly",
        )

    def test_plan_contains_lender_options(self):
        result = create_financial_plan(
            available_margin_capital="100000",
        )

        lender_options = result.get("lender_options")
        assert isinstance(lender_options, list)

        self.assertEqual(len(lender_options), 13)
        self.assertEqual(
            lender_options[0]["lender_name"],
            "Indian Overseas Bank",
        )


if __name__ == "__main__":
    unittest.main()