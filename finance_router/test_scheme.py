import unittest

from schemes import select_scheme


class TestSelectScheme(unittest.TestCase):

    def test_micro_finance_at_upper_boundary(self):
        scheme = select_scheme("140000")

        assert scheme is not None
        self.assertEqual(scheme["id"], "micro_finance")

    def test_term_loan_starts_above_micro_boundary(self):
        scheme = select_scheme("140000.01")

        assert scheme is not None
        self.assertEqual(scheme["id"], "term_loan")

    def test_term_loan_at_upper_boundary(self):
        scheme = select_scheme("5000000")
        
        assert scheme is not None
        self.assertEqual(scheme["id"], "term_loan")

    def test_project_cost_above_supported_limit_has_no_scheme(self):
        scheme = select_scheme("5000000.01")

        self.assertIsNone(scheme)

    def test_project_cost_must_be_positive(self):
        with self.assertRaises(ValueError):
            select_scheme("0")


if __name__ == "__main__":
    unittest.main()