import unittest

from lenders import get_lender_options
from schemes import TERM_LOAN_SCHEME


class TestLenderOptions(unittest.TestCase):

    def test_returns_thirteen_official_channel_partner_routes(self):
        options = get_lender_options(TERM_LOAN_SCHEME)

        self.assertEqual(len(options), 13)

    def test_uses_selected_scheme_rate_not_invented_bank_rate(self):
        options = get_lender_options(TERM_LOAN_SCHEME)

        first_option = options[0]

        self.assertEqual(
            first_option["rate"]["annual_percent"],
            TERM_LOAN_SCHEME["annual_interest_rate"],
        )
        self.assertFalse(
            first_option["rate"]["bank_specific_rate_available"]
        )

    def test_exposes_rate_source_and_freshness(self):
        options = get_lender_options(TERM_LOAN_SCHEME)

        first_option = options[0]

        self.assertTrue(
            first_option["rate"]["source_url"].startswith("https://")
        )
        self.assertIn(
            first_option["rate"]["freshness"],
            {"fresh", "stale_reverify_before_using"},
        )

    def test_marks_local_availability_as_unconfirmed(self):
        options = get_lender_options(TERM_LOAN_SCHEME)

        first_option = options[0]

        self.assertEqual(
            first_option["availability_status"],
            "listed_channel_partner_confirm_local_availability",
        )


if __name__ == "__main__":
    unittest.main()