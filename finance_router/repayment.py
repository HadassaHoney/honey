from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def money(value):
    return Decimal(value).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )


def calculate_quarterly_payment(
    principal,
    annual_interest_rate,
    number_of_quarters,
):
    """
    Calculate the fixed quarterly payment using the annuity formula.
    """

    quarterly_rate = (
        annual_interest_rate / Decimal("100") / Decimal("4")
    )

    if quarterly_rate == 0:
        return money(principal / number_of_quarters)

    factor = (Decimal("1") + quarterly_rate) ** number_of_quarters

    return money(
        principal * quarterly_rate * factor / (factor - Decimal("1"))
    )


def build_repayment_schedule(
    loan_amount,
    annual_interest_rate,
    tenure_months,
    moratorium_months,
):
    """
    Create an illustrative quarterly repayment schedule.

    Assumption: simple interest accrues during the moratorium and is
    capitalized before repayments begin.
    """

    try:
        loan_amount = Decimal(str(loan_amount))
        annual_interest_rate = Decimal(str(annual_interest_rate))
        tenure_months = int(tenure_months)
        moratorium_months = int(moratorium_months)
    except (InvalidOperation, ValueError) as error:
        raise ValueError("Repayment inputs must be valid numbers.") from error

    if loan_amount <= 0:
        raise ValueError("Loan amount must be greater than zero.")

    if annual_interest_rate < 0:
        raise ValueError("Interest rate cannot be negative.")

    if tenure_months <= moratorium_months:
        raise ValueError(
            "Tenure must be longer than the moratorium period."
        )

    repayment_months = tenure_months - moratorium_months

    if repayment_months % 3 != 0:
        raise ValueError(
            "Repayment period must divide evenly into quarterly installments."
        )

    number_of_quarters = repayment_months // 3

    moratorium_interest = money(
        loan_amount
        * annual_interest_rate
        / Decimal("100")
        * Decimal(str(moratorium_months))
        / Decimal("12")
    )

    repayment_principal = money(loan_amount + moratorium_interest)

    quarterly_payment = calculate_quarterly_payment(
        repayment_principal,
        annual_interest_rate,
        number_of_quarters,
    )

    quarterly_rate = (
        annual_interest_rate / Decimal("100") / Decimal("4")
    )

    remaining_balance = repayment_principal
    installments = []

    for installment_number in range(1, number_of_quarters + 1):
        opening_balance = remaining_balance
        interest_amount = money(opening_balance * quarterly_rate)

        if installment_number == number_of_quarters:
            payment_amount = money(opening_balance + interest_amount)
            principal_amount = opening_balance
        else:
            payment_amount = quarterly_payment
            principal_amount = money(payment_amount - interest_amount)

        remaining_balance = money(
            opening_balance - principal_amount
        )

        installments.append({
            "installment_number": installment_number,
            "due_after_month": (
                moratorium_months + installment_number * 3
            ),
            "opening_balance": opening_balance,
            "interest_amount": interest_amount,
            "principal_amount": principal_amount,
            "payment_amount": payment_amount,
            "closing_balance": remaining_balance,
        })

    total_repayment = money(
        sum(item["payment_amount"] for item in installments)
    )

    return {
        "assumption": (
            "Illustrative estimate: simple interest accrues during the "
            "moratorium and is added to the repayment principal."
        ),
        "loan_amount": money(loan_amount),
        "annual_interest_rate": annual_interest_rate,
        "tenure_months": tenure_months,
        "moratorium_months": moratorium_months,
        "moratorium_interest": moratorium_interest,
        "repayment_principal": repayment_principal,
        "repayment_frequency": "quarterly",
        "number_of_quarters": number_of_quarters,
        "quarterly_payment": quarterly_payment,
        "installments": installments,
        "total_repayment": total_repayment,
        "total_interest": money(total_repayment - loan_amount),
    }