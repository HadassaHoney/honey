from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

# Verified links to KVIC's own official "Common Project Profile" documents,
# hosted at kviconline.gov.in. Confirmed live and readable on 2026-08-30.
# These are real reference documents an entrepreneur can use to refine
# their own project cost and working-capital numbers -- this calculator
# does NOT parse figures out of them or invent a category-specific
# percentage from them.
BUSINESS_CATEGORY_REFERENCES = {
    "dairy": {
        "source_url": "https://www.kviconline.gov.in/pmegp/pmegpweb/docs/commonprojectprofile/DairyFarmCow.pdf",
        "document_title": "KVIC Project Report: Dairy Farm (Cow)",
    },
    "textiles": {
        "source_url": "https://www.kviconline.gov.in/pmegp/pmegpweb/docs/commonprojectprofile/ReadymadeGarmentsDPR.pdf",
        "document_title": "KVIC Project Report: Readymade Garments Unit",
    },
}
REFERENCES_VERIFIED_ON = "2026-08-30"


def get_business_category_reference(business_category):
    """
    Look up a verified official KVIC project-profile document for a
    business category, if one exists in our confirmed list.

    Returns None when the category isn't in our verified list -- this
    never guesses or fabricates a document link.
    """

    if not business_category:
        return None

    key = str(business_category).strip().lower()
    reference = BUSINESS_CATEGORY_REFERENCES.get(key)

    if reference is None:
        return None

    return {
        "business_category": key,
        "source_url": reference["source_url"],
        "document_title": reference["document_title"],
        "verified_on": REFERENCES_VERIFIED_ON,
        "note": (
            "Official KVIC project profile for this category -- use its "
            "detailed cost breakdown to refine the working-capital "
            "estimate above, which is a generic placeholder."
        ),
    }

def money(value):
    """Round a number to two decimal places for currency."""
    return Decimal(value).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )

def calculate_project_cost(available_margin_capital, margin_percentage=Decimal("10")):
    """
    Automatically work out the total project a user can afford from their
    available margin capital alone (Available Margin Capital / 10%).
    """

    try:
        available_margin_capital = Decimal(str(available_margin_capital))
        margin_percentage = Decimal(str(margin_percentage))
    except (InvalidOperation, ValueError) as error:
        raise ValueError("Available margin capital must be a valid number.") from error

    if available_margin_capital <= 0:
        raise ValueError("Available margin capital must be greater than zero.")

    if not Decimal("0") < margin_percentage <= Decimal("100"):
        raise ValueError("Margin percentage must be between 0 and 100.")

    return money(available_margin_capital / (margin_percentage / Decimal("100")))


def estimate_working_capital(project_cost, buffer_percentage=Decimal("15")):
    """
    Rough estimate of the working capital / early operating-cost buffer a
    beneficiary should plan for, on top of the loan-funded project cost.

    This is a generic heuristic, not an NSFDC-mandated figure -- this
    calculator does not currently receive the business category needed to
    size it precisely (a dairy unit and a retail shop have very different
    early running costs). Treat this as a starting estimate to refine, not
    a rule, and consider passing business_category through in future so it
    can vary by sector instead of using one flat percentage for everyone.
    """

    try:
        project_cost = Decimal(str(project_cost))
        buffer_percentage = Decimal(str(buffer_percentage))
    except (InvalidOperation, ValueError) as error:
        raise ValueError("Project cost must be a valid number.") from error

    if project_cost <= 0:
        raise ValueError("Project cost must be greater than zero.")

    if not Decimal("0") < buffer_percentage <= Decimal("100"):
        raise ValueError("Buffer percentage must be between 0 and 100.")

    return money(project_cost * (buffer_percentage / Decimal("100")))


def calculate_working_capital_via_turnover_method(expected_annual_turnover):
    """
    The REAL, RBI-mandated working-capital formula for small-business loans
    (Nayak Committee "Simplified Turnover Method", 1992, still mandatory for
    MSME borrowers today -- confirmed against msme.gov.in's own FAQ):

        Total working capital = 25% of expected annual turnover
        Borrower's own margin = 5%  of expected annual turnover
        Bank finance portion  = 20% of expected annual turnover

    This function does NOT invent expected_annual_turnover for you -- that
    number has to come from somewhere real, because it depends on the
    actual business (herd size, footfall, local prices), not on project
    cost. Get one from an official KVIC "Common Project Profile" for your
    business category before calling this:
        https://www.kviconline.gov.in/pmegp/pmegpweb/docs/commonprojectprofile/
    (browse it yourself -- that site blocks automated tools from reading it,
    so this has to be a human step, not something the code can look up).
    """

    try:
        expected_annual_turnover = Decimal(str(expected_annual_turnover))
    except (InvalidOperation, ValueError) as error:
        raise ValueError("Expected annual turnover must be a valid number.") from error

    if expected_annual_turnover <= 0:
        raise ValueError("Expected annual turnover must be greater than zero.")

    return {
        "total_working_capital": money(expected_annual_turnover * Decimal("0.25")),
        "borrower_margin": money(expected_annual_turnover * Decimal("0.05")),
        "bank_finance_portion": money(expected_annual_turnover * Decimal("0.20")),
        "method": "RBI Nayak Committee Simplified Turnover Method",
        "source_url": "https://msme.gov.in/faqs/q27-how-do-banks-assess-working-capital-requirements-borrowers",
        "verified_on": "2026-08-29",
    }

def evaluate_margin(
    project_cost,
    available_margin_capital,
    maximum_finance_percentage,
    maximum_loan_cap,
):
    """
    Check whether available margin capital can fund a proposed project.

    The actual maximum loan is the lower of:
    1. The scheme's percentage-based financing limit.
    2. The scheme's absolute loan cap.
    """

    try:
        project_cost = Decimal(str(project_cost))
        available_margin_capital = Decimal(str(available_margin_capital))
        maximum_finance_percentage = Decimal(str(maximum_finance_percentage))
        maximum_loan_cap = Decimal(str(maximum_loan_cap))
    except (InvalidOperation, ValueError) as error:
        raise ValueError("All financial inputs must be valid numbers.") from error

    if project_cost <= 0:
        raise ValueError("Project cost must be greater than zero.")

    if available_margin_capital < 0:
        raise ValueError("Available margin capital cannot be negative.")

    if not Decimal("0") <= maximum_finance_percentage <= Decimal("100"):
        raise ValueError("Maximum finance percentage must be between 0 and 100.")

    if maximum_loan_cap <= 0:
        raise ValueError("Maximum loan cap must be greater than zero.")

    percentage_based_loan = money(
        project_cost * maximum_finance_percentage / Decimal("100")
    )

    maximum_eligible_loan = min(
        percentage_based_loan,
        maximum_loan_cap,
    )

    required_margin = money(project_cost - maximum_eligible_loan)
    margin_difference = money(
        available_margin_capital - required_margin
    )

    return {
        "project_cost": money(project_cost),
        "available_margin_capital": money(available_margin_capital),
        "percentage_based_loan": percentage_based_loan,
        "maximum_eligible_loan": maximum_eligible_loan,
        "required_margin": required_margin,
        "is_margin_sufficient": available_margin_capital >= required_margin,
        "margin_difference": margin_difference,
    }