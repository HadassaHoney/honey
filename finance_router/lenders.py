from datetime import date


# NSFDC's specific channel-partner list pages keep moving/breaking.
# This is the most stable confirmed-live NSFDC page as of 2026-08-29 
CHANNEL_PARTNERS_SOURCE_URL = "https://nsfdc.nic.in/en/about-nsfdc"

SMALL_FINANCE_BANK_SOURCE_URL = "https://nsfdc.nic.in/en/about-nsfdc"

VERIFIED_ON = "2026-08-29"  # Only change this when a human actually re-checks
FRESH_FOR_DAYS = 30

LENDER_ROUTES = [
    {
        "id": "indian_overseas_bank",
        "name": "Indian Overseas Bank",
        "provider_type": "Public Sector Bank",
        "source_url": CHANNEL_PARTNERS_SOURCE_URL,
    },
    {
        "id": "bank_of_baroda",
        "name": "Bank of Baroda",
        "provider_type": "Public Sector Bank",
        "source_url": CHANNEL_PARTNERS_SOURCE_URL,
    },
    {
        "id": "canara_bank",
        "name": "Canara Bank",
        "provider_type": "Public Sector Bank",
        "source_url": CHANNEL_PARTNERS_SOURCE_URL,
    },
    {
        "id": "punjab_national_bank",
        "name": "Punjab National Bank",
        "provider_type": "Public Sector Bank",
        "source_url": CHANNEL_PARTNERS_SOURCE_URL,
    },
    {
        "id": "punjab_and_sind_bank",
        "name": "Punjab & Sind Bank",
        "provider_type": "Public Sector Bank",
        "source_url": CHANNEL_PARTNERS_SOURCE_URL,
    },
    {
        "id": "union_bank_of_india",
        "name": "Union Bank of India",
        "provider_type": "Public Sector Bank",
        "source_url": CHANNEL_PARTNERS_SOURCE_URL,
    },
    {
        "id": "indian_bank",
        "name": "Indian Bank",
        "provider_type": "Public Sector Bank",
        "source_url": CHANNEL_PARTNERS_SOURCE_URL,
    },
    {
        "id": "bank_of_maharashtra",
        "name": "Bank of Maharashtra",
        "provider_type": "Public Sector Bank",
        "source_url": CHANNEL_PARTNERS_SOURCE_URL,
    },
    {
        "id": "bank_of_india",
        "name": "Bank of India",
        "provider_type": "Public Sector Bank",
        "source_url": CHANNEL_PARTNERS_SOURCE_URL,
    },
    {
        "id": "central_bank_of_india",
        "name": "Central Bank of India",
        "provider_type": "Public Sector Bank",
        "source_url": CHANNEL_PARTNERS_SOURCE_URL,
    },
    {
        "id": "uco_bank",
        "name": "UCO Bank",
        "provider_type": "Public Sector Bank",
        "source_url": CHANNEL_PARTNERS_SOURCE_URL,
    },
    {
        "id": "au_small_finance_bank",
        "name": "AU Small Finance Bank",
        "provider_type": "Small Finance Bank",
        "source_url": SMALL_FINANCE_BANK_SOURCE_URL,
    },
    {
        "id": "ujjivan_small_finance_bank",
        "name": "Ujjivan Small Finance Bank",
        "provider_type": "Small Finance Bank",
        "source_url": SMALL_FINANCE_BANK_SOURCE_URL,
    },
]


def get_rate_freshness():
    verified_date = date.fromisoformat(VERIFIED_ON)
    age_in_days = (date.today() - verified_date).days

    if age_in_days <= FRESH_FOR_DAYS:
        return "fresh"

    return "stale_reverify_before_using"


def get_lender_options(scheme):
    """
    Return official channel-partner routes for one selected scheme.

    These are possible application routes, not bank approval or a
    bank-specific quoted interest rate.
    """

    options = []

    for lender in LENDER_ROUTES:
        options.append({
            "lender_id": lender["id"],
            "lender_name": lender["name"],
            "provider_type": lender["provider_type"],
            "scheme": {
                "id": scheme["id"],
                "name": scheme["name"],
            },
            "rate": {
                "annual_percent": scheme["annual_interest_rate"],
                "rate_type": "NSFDC scheme beneficiary rate",
                "bank_specific_rate_available": False,
                "source_url": scheme["source_url"],
                "verified_on": scheme["verified_on"],
                "freshness": get_rate_freshness(),
            },
            "channel_partner_source_url": lender["source_url"],
            "channel_partner_verified_on": VERIFIED_ON,
            "availability_status": (
                "listed_channel_partner_confirm_local_availability"
            ),
            "important_note": (
                "This is not a bank quote or loan approval. Confirm that the "
                "local branch/channel partner currently processes this scheme."
            ),
        })

    return options