from decimal import Decimal, InvalidOperation


VERIFIED_ON = "2026-08-29"  # Only change this when a human actually re-checks the numbers below


MICRO_FINANCE_SCHEME = {
    "id": "micro_finance",
    "name": "Micro Finance Scheme",
    "minimum_project_cost": Decimal("0.01"),
    "maximum_project_cost": Decimal("140000.00"),
    "maximum_finance_percentage": Decimal("90"),
    "maximum_loan_cap": Decimal("125000.00"),
    "annual_interest_rate": Decimal("6.5"),
    "tenure_months": 36,
    "moratorium_months": 3,
    "repayment_frequency": "quarterly",
    "source_url": "https://nsfdc.nic.in/en/micro-credit-finance",
    "verified_on": "2026-08-29",
}


TERM_LOAN_SCHEME = {
    "id": "term_loan",
    "name": "Term Loan Scheme",
    "minimum_project_cost": Decimal("140000.01"),
    "maximum_project_cost": Decimal("5000000.00"),
    "maximum_finance_percentage": Decimal("90"),
    "maximum_loan_cap": Decimal("4500000.00"),
    "annual_interest_rate": Decimal("8.0"),
    "tenure_months": 84,
    "moratorium_months": 6,
    "repayment_frequency": "quarterly",
    "source_url": "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2223171&reg=3&lang=2",
    "source_note": (
        "This 04-Feb-2026 government reply confirms the Rs.50L project-cost "
        "ceiling and Rs.45L loan cap under 'Term Loan Scheme' by that name. "
        "It does not restate the 8% interest figure -- that number is fixed "
        "by the hackathon problem statement's Module 2 spec. NSFDC's own "
        "site separately shows a page named 'Utkarsh Loan Scheme' "
        "(nsfdc.nic.in/en/utkarsh-loan) with the same Rs.45L cap but a 9% "
        "rate -- flagging this so you go in aware, not claiming either way."
    ),
    "verified_on": "2026-08-29",
}


SCHEMES = [
    MICRO_FINANCE_SCHEME,
    TERM_LOAN_SCHEME,
]


def select_scheme(project_cost):
    """Return the matching scheme, or None when no supported scheme matches."""

    try:
        project_cost = Decimal(str(project_cost))
    except (InvalidOperation, ValueError) as error:
        raise ValueError("Project cost must be a valid number.") from error

    if project_cost <= 0:
        raise ValueError("Project cost must be greater than zero.")

    for scheme in SCHEMES:
        if (
            scheme["minimum_project_cost"]
            <= project_cost
            <= scheme["maximum_project_cost"]
        ):
            return scheme

    return None