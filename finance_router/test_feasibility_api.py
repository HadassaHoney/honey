import unittest

from app import create_app


class TestFeasibilityApi(unittest.TestCase):

    def setUp(self):
        app = create_app()
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_health_endpoint(self):
        response = self.client.get("/api/v1/feasibility/health")

        self.assertEqual(response.status_code, 200)

        data = response.get_json()
        assert isinstance(data, dict)
        self.assertEqual(data["status"], "ok")

    def test_feasibility_requires_location(self):
        response = self.client.post(
            "/api/v1/feasibility",
            json={"business_category": "Dairy", "capital": 100000},
        )

        self.assertEqual(response.status_code, 400)

        data = response.get_json()
        assert isinstance(data, dict)
        self.assertEqual(data["error"]["code"], "MISSING_FIELDS")

    def test_feasibility_rejects_invalid_capital(self):
        response = self.client.post(
            "/api/v1/feasibility",
            json={
                "location": "Kondapur village, Telangana",
                "business_category": "Dairy",
                "capital": "not-a-number",
            },
        )

        self.assertEqual(response.status_code, 400)

        data = response.get_json()
        assert isinstance(data, dict)
        self.assertEqual(data["error"]["code"], "VALIDATION_ERROR")

    def test_feasibility_returns_report_in_mock_mode(self):
        response = self.client.post(
            "/api/v1/feasibility",
            json={
                "location": "Kondapur village, Telangana",
                "business_category": "Dairy",
                "capital": 100000,
            },
        )

        self.assertEqual(response.status_code, 200)

        data = response.get_json()
        assert isinstance(data, dict)
        self.assertIn(data["mode"], ("mock", "live", "fallback"))
        self.assertIn("executive_summary", data["report"])
        self.assertIn("swot", data["report"])

    def test_feasibility_defaults_language_to_en_when_unsupported(self):
        response = self.client.post(
            "/api/v1/feasibility",
            json={
                "location": "Kondapur village, Telangana",
                "business_category": "Dairy",
                "capital": 100000,
                "language": "xx",
            },
        )

        self.assertEqual(response.status_code, 200)

        data = response.get_json()
        assert isinstance(data, dict)
        self.assertEqual(data["language"], "en")

    def test_feasibility_parses_live_ai_response_correctly(self):
        import feasibility

        fake_ai_json = '''{
            "market_reach": {"estimated_consumer_base": "5000 people", "radius_km": "5-10", "distribution_channels": ["market"]},
            "opportunity_analysis": {"underserved_niches": ["packaged curd"], "rationale": "no local supplier"},
            "swot": {"strengths": ["low competition"], "weaknesses": ["low capital"], "opportunities": ["demand"], "threats": ["seasonality"]},
            "threats_identification": [{"threat": "milk spoilage", "mitigation": "cold storage"}],
            "competitor_mapping": {"estimated_similar_businesses_in_block": "2", "density_comment": "open"},
            "product_market_value": {"suggested_pricing_strategy": "cost-plus", "estimated_price_range": "Rs.50-60/litre", "notes": "local rates"},
            "executive_summary": "Viable dairy opportunity in this block."
        }'''

        original_mock_mode = feasibility.MOCK_MODE
        feasibility.MOCK_MODE = False
        feasibility.call_ai_model = lambda prompt: fake_ai_json
        feasibility._CACHE.clear()

        try:
            response = self.client.post(
                "/api/v1/feasibility",
                json={
                    "location": "Kondapur village, Telangana",
                    "business_category": "Dairy",
                    "capital": 100000,
                },
            )

            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertEqual(data["mode"], "live")
            self.assertEqual(
                data["report"]["executive_summary"],
                "Viable dairy opportunity in this block.",
            )
        finally:
            feasibility.MOCK_MODE = original_mock_mode
    def test_combined_report_endpoint_returns_both_plans(self):
        response = self.client.post(
            "/api/v1/report",
            json={
                "location": "Kondapur village, Telangana",
                "business_category": "Dairy",
                "capital": 100000,
            },
        )

        self.assertEqual(response.status_code, 200)

        data = response.get_json()
        assert isinstance(data, dict)
        self.assertIn("financial_plan", data)
        self.assertIn("feasibility_report", data)
        self.assertEqual(
            data["financial_plan"]["application_readiness"],
            "ready_for_channel_partner_assessment",
        )
        self.assertIn("executive_summary", data["feasibility_report"])

    def test_combined_report_requires_fields(self):
        response = self.client.post(
            "/api/v1/report",
            json={"business_category": "Dairy", "capital": 100000},
        )

        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertEqual(data["error"]["code"], "MISSING_FIELDS")
if __name__ == "__main__":
    unittest.main()