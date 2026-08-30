from decimal import Decimal

from calc import (
    calculate_project_cost,
    calculate_working_capital_via_turnover_method,
    estimate_working_capital,
    evaluate_margin,
    get_business_category_reference,
)
from lenders import get_lender_options
from repayment import build_repayment_schedule
from schemes import select_scheme


def create_financial_plan(
    available_margin_capital,
    business_category=None,
    expected_annual_turnover=None,
):
    """
    Build a financial and scheme-eligibility roadmap.

    This never approves a loan. It only evaluates supplied inputs against
    configured scheme rules.
    """

    project_cost = calculate_project_cost(available_margin_capital)

    scheme = select_scheme(project_cost)
    
    if scheme is None:
        return {
            "application_readiness": "outside_supported_scheme_range",
            "project_cost": project_cost,
            "message": (
                "No supported scheme matches this project cost. "
                "This calculator currently supports projects up to ₹50,00,000."
            ),
        }

    financial_check = evaluate_margin(
        project_cost=project_cost,
        available_margin_capital=available_margin_capital,
        maximum_finance_percentage=scheme["maximum_finance_percentage"],
        maximum_loan_cap=scheme["maximum_loan_cap"],
    )

    repayment_estimate = build_repayment_schedule(
        loan_amount=financial_check["maximum_eligible_loan"],
        annual_interest_rate=scheme["annual_interest_rate"],
        tenure_months=scheme["tenure_months"],
        moratorium_months=scheme["moratorium_months"],
    )

    if expected_annual_turnover is not None:
        working_capital_estimate = calculate_working_capital_via_turnover_method(
            expected_annual_turnover
        )
    else:
        working_capital_estimate = {
            "amount": estimate_working_capital(project_cost),
            "buffer_percentage": Decimal("15"),
            "basis": (
                "No expected_annual_turnover was supplied, so this is a "
                "rough 15%-of-project-cost placeholder -- NOT the real RBI "
                "Nayak Committee formula. Look up a real turnover figure "
                "for this business category from an official KVIC PMEGP "
                "project profile and pass it as expected_annual_turnover "
                "to get the actual bank-standard calculation."
            ),
        }

    if not financial_check["is_margin_sufficient"]:
        application_readiness = "needs_more_margin_capital"
    else:
        application_readiness = (
            "ready_for_channel_partner_assessment"
        )
    lender_options = get_lender_options(scheme)
    category_reference = get_business_category_reference(business_category)
    return {
        "application_readiness": application_readiness,
        "scheme": {
            "id": scheme["id"],
            "name": scheme["name"],
            "annual_interest_rate": scheme["annual_interest_rate"],
            "tenure_months": scheme["tenure_months"],
            "moratorium_months": scheme["moratorium_months"],
            "repayment_frequency": scheme["repayment_frequency"],
            "source_url": scheme["source_url"],
            "verified_on": scheme["verified_on"],
        },
        "financial_check": financial_check,
        "repayment_estimate": repayment_estimate,
        "working_capital_estimate": working_capital_estimate,
        "lender_options": lender_options,
        "category_reference": category_reference,
        "important_note": (
            "This is not loan approval. An authorized channel partner must "
            "verify documents, project viability, KYC, creditworthiness, "
            "and local availability. The repayment schedule is illustrative."
        ),
    }