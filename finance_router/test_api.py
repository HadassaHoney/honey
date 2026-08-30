import unittest

from app import create_app


class TestFinancialPlanApi(unittest.TestCase):

    def setUp(self):
        app = create_app()
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_health_endpoint(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)

        data = response.get_json()
        assert isinstance(data, dict)
        self.assertEqual(data["status"], "ok")

    def test_lenders_endpoint_for_term_loan(self):
        response = self.client.get(
            "/api/v1/lenders?scheme_id=term_loan"
        )

        self.assertEqual(response.status_code, 200)

        data = response.get_json()
        assert isinstance(data, dict)

        self.assertEqual(data["scheme"]["id"], "term_loan")
        self.assertEqual(len(data["offers"]), 13)
        self.assertEqual(
            data["offers"][0]["rate"]["annual_percent"],
            "8.0",
        )

    def test_lenders_endpoint_requires_scheme_id(self):
        response = self.client.get("/api/v1/lenders")

        self.assertEqual(response.status_code, 400)

        data = response.get_json()
        assert isinstance(data, dict)
        self.assertEqual(
            data["error"]["code"],
            "MISSING_SCHEME_ID",
        )
    def test_financial_plan_endpoint_with_business_category(self):
        response = self.client.post(
            "/api/v1/financial-plan",
            json={
                "available_margin_capital": "100000",
                "business_category": "dairy",
            },
        )

        self.assertEqual(response.status_code, 200)

        data = response.get_json()
        assert isinstance(data, dict)
        self.assertEqual(
            data["category_reference"]["business_category"],
            "dairy",
        )
    def test_financial_plan_endpoint(self):
        response = self.client.post(
            "/api/v1/financial-plan",
            json={
                "available_margin_capital": "100000",
            },
        )

        self.assertEqual(response.status_code, 200)

        data = response.get_json()
        assert isinstance(data, dict)

        self.assertEqual(
            data["application_readiness"],
            "ready_for_channel_partner_assessment",
        )
        self.assertEqual(
            data["financial_check"]["maximum_eligible_loan"],
            "900000.00",
        )

    def test_invalid_request_returns_400(self):
        response = self.client.post(
            "/api/v1/financial-plan",
            json={
                "available_margin_capital": "not-a-number",
            },
        )

        self.assertEqual(response.status_code, 400)

        data = response.get_json()
        assert isinstance(data, dict)
        self.assertEqual(
            data["error"]["code"],
            "VALIDATION_ERROR",
        )


if __name__ == "__main__":
    unittest.main()