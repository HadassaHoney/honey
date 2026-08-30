from flask_cors import CORS
from dotenv import load_dotenv
load_dotenv()
import os
from decimal import Decimal
from flask import Flask, jsonify,  request
from feasibility import feasibility_bp

from financial_plan import create_financial_plan
from lenders import get_lender_options
from schemes import SCHEMES


def make_json_safe(value):
    """Convert Decimal values to strings because JSON has no Decimal type."""

    if isinstance(value, Decimal):
        return str(value)

    if isinstance(value, dict):
        return {
            key: make_json_safe(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [
            make_json_safe(item)
            for item in value
        ]

    return value


def find_scheme_by_id(scheme_id):
    for scheme in SCHEMES:
        if scheme["id"] == scheme_id:
            return scheme

    return None


def create_app():
    app = Flask(__name__)
    CORS(app)
    @app.get("/health")
    def health():
        return jsonify({
            "status": "ok",
            "service": "Person 1 Financial Router",
            "api_version": "v1",
        })

    @app.get("/api/v1/lenders")
    def lenders():
        scheme_id = request.args.get("scheme_id")

        if not scheme_id:
            return jsonify({
                "error": {
                    "code": "MISSING_SCHEME_ID",
                    "message": (
                        "Provide scheme_id, for example "
                        "?scheme_id=term_loan."
                    ),
                }
            }), 400

        scheme = find_scheme_by_id(scheme_id)

        if scheme is None:
            return jsonify({
                "error": {
                    "code": "UNKNOWN_SCHEME_ID",
                    "message": "The requested scheme_id is not supported.",
                }
            }), 400

        offers = get_lender_options(scheme)

        return jsonify(make_json_safe({
            "scheme": {
                "id": scheme["id"],
                "name": scheme["name"],
                "annual_interest_rate": (
                    scheme["annual_interest_rate"]
                ),
                "source_url": scheme["source_url"],
                "verified_on": scheme["verified_on"],
            },
            "offers": offers,
            "important_note": (
                "Offers are official NSFDC channel-partner routes. The "
                "displayed rate is the scheme beneficiary rate, not an "
                "individual bank quote. Confirm local availability and "
                "complete lender assessment before applying."
            ),
        }))

    @app.post("/api/v1/financial-plan")
    def financial_plan():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": {
                    "code": "INVALID_JSON",
                    "message": "Request body must be a JSON object.",
                }
            }), 400

        try:
            result = create_financial_plan(
                available_margin_capital=data.get(
                    "available_margin_capital"
                ),
                business_category=data.get("business_category"),
                expected_annual_turnover=data.get(
                    "expected_annual_turnover"
                ),
            )
            
        except ValueError as error:
            return jsonify({
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": str(error),
                }
            }), 400

        return jsonify(make_json_safe(result)), 200
    app.register_blueprint(feasibility_bp)
    return app


app = create_app()

if __name__ == "__main__":
    # Debug mode gives anyone who triggers an error a live Python console
    # in the browser. Off by default; turn it on locally only by setting
    # FLASK_DEBUG=1, never when this is reachable by anyone but you.
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", port=5000, threaded=True)