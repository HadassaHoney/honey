import os
import re
import json
import time
import hashlib
import logging
from datetime import datetime, timezone

from flask import Blueprint, request, jsonify

logger = logging.getLogger("feasibility")
logging.basicConfig(level=logging.INFO)

feasibility_bp = Blueprint("feasibility", __name__)

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "").strip()
MODEL_NAME = os.environ.get("FEASIBILITY_MODEL", "claude-sonnet-4-6")
MAX_TOKENS = 1600
MOCK_MODE = not bool(ANTHROPIC_API_KEY)

if MOCK_MODE:
    logger.warning(
        "ANTHROPIC_API_KEY not set - feasibility module running in MOCK MODE."
    )

_CACHE = {}
_CACHE_TTL_SECONDS = 60 * 30

SUPPORTED_LANGUAGES = {
    "en": "English", "hi": "Hindi", "te": "Telugu", "ta": "Tamil",
    "bn": "Bengali", "mr": "Marathi", "kn": "Kannada", "gu": "Gujarati",
}


def build_prompt(location, business_category, capital, language):
    lang_name = SUPPORTED_LANGUAGES.get(language, "English")
    return f"""You are a rural business-advisory expert working for a government
micro-enterprise scheme in India. A first-time entrepreneur has given you:

- Location: {location}
- Proposed business category: {business_category}
- Available margin capital: Rs.{capital:,.0f} (this is the person's own 10% contribution;
  realistic total project budget is roughly 10x this, i.e. Rs.{capital * 10:,.0f})

Produce a hyper-local business feasibility report grounded in the scale of a single
village/block economy and this specific budget tier. Do not give generic national-level
advice.

Respond with WRITTEN TEXT VALUES in {lang_name}, but keep every JSON KEY in English exactly
as specified below. Return ONLY valid JSON, no markdown fences, no preamble, no commentary:

{{
  "market_reach": {{
    "estimated_consumer_base": "<estimate with reasoning>",
    "radius_km": "5-10",
    "distribution_channels": ["<channel 1>", "<channel 2>", "<channel 3>"]
  }},
  "opportunity_analysis": {{
    "underserved_niches": ["<niche 1>", "<niche 2>"],
    "rationale": "<why underserved locally>"
  }},
  "swot": {{
    "strengths": ["<point 1>", "<point 2>"],
    "weaknesses": ["<point 1>", "<point 2>"],
    "opportunities": ["<point 1>", "<point 2>"],
    "threats": ["<point 1>", "<point 2>"]
  }},
  "threats_identification": [
    {{"threat": "<specific local risk>", "mitigation": "<practical mitigation>"}},
    {{"threat": "<specific local risk>", "mitigation": "<practical mitigation>"}}
  ],
  "competitor_mapping": {{
    "estimated_similar_businesses_in_block": "<rough number/range with reasoning>",
    "density_comment": "<saturated, moderate, or open>"
  }},
  "product_market_value": {{
    "suggested_pricing_strategy": "<concrete pricing approach>",
    "estimated_price_range": "<Rs. range appropriate to this category>",
    "notes": "<local purchasing-power context>"
  }},
  "executive_summary": "<3-4 sentence plain-language summary and top recommendation>"
}}

Return ONLY the JSON object."""


def extract_json(raw_text):
    text = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    if fence_match:
        text = fence_match.group(1)
    if not text.startswith("{"):
        brace_match = re.search(r"\{.*\}", text, re.DOTALL)
        if brace_match:
            text = brace_match.group(0)
    return json.loads(text)


def build_mock_report(location, business_category, capital):
    project_cost = capital * 10
    return {
        "market_reach": {
            "estimated_consumer_base": (
                f"Approx. 3,000-6,000 people typically live within a 5-10 km radius "
                f"of a village/block like {location} (MOCK MODE placeholder)."
            ),
            "radius_km": "5-10",
            "distribution_channels": ["Local weekly market", "Direct door-to-door", "Nearby retail shops"],
        },
        "opportunity_analysis": {
            "underserved_niches": [f"Value-added {business_category} products", "Delivery to nearby hamlets"],
            "rationale": "Placeholder rationale (MOCK MODE - no live API key set).",
        },
        "swot": {
            "strengths": ["Low competition at this budget tier", "Government-backed concessional credit"],
            "weaknesses": ["Limited initial capital", "Seasonal demand variation"],
            "opportunities": ["Growing rural consumption", "Scheme-linked working capital support"],
            "threats": ["Input price volatility", "Dependence on local buyers"],
        },
        "threats_identification": [
            {"threat": "Seasonal demand dip", "mitigation": "Diversify product mix across seasons"},
            {"threat": "Single-buyer dependency", "mitigation": "Build 3-4 recurring buyer relationships early"},
        ],
        "competitor_mapping": {
            "estimated_similar_businesses_in_block": "2-4 (placeholder)",
            "density_comment": "Moderate (MOCK MODE placeholder)",
        },
        "product_market_value": {
            "suggested_pricing_strategy": "Cost-plus pricing with a modest local-trust premium",
            "estimated_price_range": "Depends on category (MOCK MODE placeholder)",
            "notes": f"Based on an approximate project cost of Rs.{project_cost:,.0f}.",
        },
        "executive_summary": (
            f"[MOCK MODE] A {business_category} business at this budget tier is plausible "
            f"in {location}, pending confirmation of local demand and buyer relationships."
        ),
    }


def call_ai_model(prompt):
    import anthropic
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    response = client.messages.create(
        model=MODEL_NAME,
        max_tokens=MAX_TOKENS,
        messages=[{"role": "user", "content": prompt}],
    )
    return "".join(block.text for block in response.content if block.type == "text")


def generate_report(location, business_category, capital, language):
    cache_key = hashlib.sha256(
        f"{location.lower().strip()}|{business_category.lower().strip()}|{round(capital, -3)}|{language}".encode()
    ).hexdigest()

    cached = _CACHE.get(cache_key)
    if cached and (time.time() - cached["ts"] < _CACHE_TTL_SECONDS):
        return cached["report"], cached["mode"]

    if MOCK_MODE:
        report = build_mock_report(location, business_category, capital)
        mode = "mock"
    else:
        prompt = build_prompt(location, business_category, capital, language)
        try:
            raw = call_ai_model(prompt)
            report = extract_json(raw)
            mode = "live"
        except Exception as exc:
            logger.error("Live AI call failed, falling back to mock report: %s", exc)
            report = build_mock_report(location, business_category, capital)
            mode = "fallback"

    _CACHE[cache_key] = {"report": report, "mode": mode, "ts": time.time()}
    return report, mode


@feasibility_bp.post("/api/v1/feasibility")
def feasibility_endpoint():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": {"code": "INVALID_JSON", "message": "Request body must be a JSON object."}
        }), 400

    location = str(data.get("location") or "").strip()
    business_category = str(data.get("business_category") or "").strip()
    capital = data.get("capital")
    language = str(data.get("language") or "en").strip().lower()

    if not location or not business_category or capital is None:
        return jsonify({
            "error": {
                "code": "MISSING_FIELDS",
                "message": "location, business_category, and capital are all required.",
            }
        }), 400

    try:
        capital = float(capital)
        if capital <= 0:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify({
            "error": {"code": "VALIDATION_ERROR", "message": "capital must be a positive number."}
        }), 400

    if language not in SUPPORTED_LANGUAGES:
        language = "en"

    report, mode = generate_report(location, business_category, capital, language)

    return jsonify({
        "status": "ok",
        "mode": mode,
        "language": language,
        "location": location,
        "business_category": business_category,
        "report": report,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }), 200


@feasibility_bp.get("/api/v1/feasibility/health")
def feasibility_health():
    return jsonify({"status": "ok", "mock_mode": MOCK_MODE, "model": MODEL_NAME})
from financial_plan import create_financial_plan


@feasibility_bp.post("/api/v1/report")
def combined_report_endpoint():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": {"code": "INVALID_JSON", "message": "Request body must be a JSON object."}
        }), 400

    location = str(data.get("location") or "").strip()
    business_category = str(data.get("business_category") or "").strip()
    capital = data.get("capital")
    language = str(data.get("language") or "en").strip().lower()

    if not location or not business_category or capital is None:
        return jsonify({
            "error": {
                "code": "MISSING_FIELDS",
                "message": "location, business_category, and capital are all required.",
            }
        }), 400

    try:
        capital_float = float(capital)
        if capital_float <= 0:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify({
            "error": {"code": "VALIDATION_ERROR", "message": "capital must be a positive number."}
        }), 400

    if language not in SUPPORTED_LANGUAGES:
        language = "en"

    try:
        financial_plan = create_financial_plan(
            available_margin_capital=capital,
            business_category=business_category,
        )
    except ValueError as error:
        return jsonify({
            "error": {"code": "VALIDATION_ERROR", "message": str(error)}
        }), 400

    from app import make_json_safe

    report, mode = generate_report(location, business_category, capital_float, language)

    return jsonify({
        "status": "ok",
        "mode": mode,
        "language": language,
        "location": location,
        "business_category": business_category,
        "financial_plan": make_json_safe(financial_plan),
        "feasibility_report": report,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }), 200