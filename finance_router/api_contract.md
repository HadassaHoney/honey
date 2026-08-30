# API Contract — Finance Router Backend

Base URL (local dev): `http://localhost:5000`

---

## POST /api/v1/feasibility
AI-generated hyper-local business feasibility report.

**Request body:**
```json
{
  "location": "Kondapur village, Sangareddy block, Telangana",
  "business_category": "Dairy",
  "capital": 100000,
  "language": "en"
}
```
- `location` (string, required)
- `business_category` (string, required)
- `capital` (number, required) — the user's available margin capital in ₹
- `language` (string, optional, default `"en"`) — one of: en, hi, te, ta, bn, mr, kn, gu

**Success response (200):**
```json
{
  "status": "ok",
  "mode": "mock",
  "language": "en",
  "location": "Kondapur village, Sangareddy block, Telangana",
  "business_category": "Dairy",
  "report": {
    "market_reach": { "estimated_consumer_base": "...", "radius_km": "5-10", "distribution_channels": ["..."] },
    "opportunity_analysis": { "underserved_niches": ["..."], "rationale": "..." },
    "swot": { "strengths": ["..."], "weaknesses": ["..."], "opportunities": ["..."], "threats": ["..."] },
    "threats_identification": [ { "threat": "...", "mitigation": "..." } ],
    "competitor_mapping": { "estimated_similar_businesses_in_block": "...", "density_comment": "..." },
    "product_market_value": { "suggested_pricing_strategy": "...", "estimated_price_range": "...", "notes": "..." },
    "executive_summary": "..."
  },
  "generated_at": "2026-08-31T12:00:00+00:00"
}
```
Note: `mode` will be `"mock"`, `"live"`, or `"fallback"` — the `report` shape is identical in all three, so the frontend never needs to branch on it.

**Error response (400):**
```json
{ "error": { "code": "MISSING_FIELDS", "message": "..." } }
```
Possible `code` values: `INVALID_JSON`, `MISSING_FIELDS`, `VALIDATION_ERROR`

---

## POST /api/v1/financial-plan
Scheme eligibility, EMI schedule, working-capital estimate.

**Request body:**
```json
{
  "available_margin_capital": "100000",
  "business_category": "dairy",
  "expected_annual_turnover": null
}
```
- `available_margin_capital` (string or number, required)
- `business_category` (string, optional)
- `expected_annual_turnover` (number, optional)

**Success response (200):** see `application_readiness`, `scheme`, `financial_check`, `repayment_estimate`, `working_capital_estimate`, `lender_options`, `category_reference` fields — full example available by running the app and calling this endpoint directly.

**Error response (400):**
```json
{ "error": { "code": "VALIDATION_ERROR", "message": "..." } }
```

---

## GET /api/v1/lenders?scheme_id=term_loan
Channel-partner bank list for a given scheme (`scheme_id`: `micro_finance` or `term_loan`).

## GET /health
Server health check.

## GET /api/v1/feasibility/health
Feasibility module health check — also reports `mock_mode: true/false`.
---

## POST /api/v1/report
Convenience endpoint — returns both the financial plan and the feasibility
report in a single call. Prefer this over calling `/api/v1/feasibility` and
`/api/v1/financial-plan` separately.

**Request body:** same as `/api/v1/feasibility`
```json
{
  "location": "Kondapur village, Sangareddy block, Telangana",
  "business_category": "Dairy",
  "capital": 100000,
  "language": "en"
}
```

**Success response (200):**
```json
{
  "status": "ok",
  "mode": "mock",
  "language": "en",
  "location": "...",
  "business_category": "...",
  "financial_plan": { ... same shape as /api/v1/financial-plan response ... },
  "feasibility_report": { ... same shape as the "report" field from /api/v1/feasibility ... },
  "generated_at": "..."
}
```

**Error response (400):** same error codes as `/api/v1/feasibility`