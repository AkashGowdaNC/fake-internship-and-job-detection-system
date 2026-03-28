from flask import Blueprint, request, jsonify
from pipeline.company import verify_company
from pipeline.nlp import run_nlp
from pipeline.reviews import check_reviews
from routes.report import store_result

analyze_bp = Blueprint("analyze", __name__)

@analyze_bp.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json(force=True)
    if not data.get("title"):
        return jsonify({"error": "Missing title"}), 400

    cs = data.get("company_signals", {})

    print("\n" + "="*50)
    print(f"  Title   : {data.get('title')}")
    print(f"  Company : {data.get('company')}")

    nlp_result = run_nlp(
        title         = data.get("title", ""),
        description   = data.get("description", ""),
        salary        = data.get("salary", ""),
        contact_email = data.get("contact_email", ""),
    )

    company_result = verify_company(
        company_name     = data.get("company", ""),
        website_url      = cs.get("website", ""),
        contact_email    = data.get("contact_email", ""),
        linkedin_signals = cs,
    )

    review_result = check_reviews(
        company_name     = data.get("company", ""),
        linkedin_signals = cs,
    )

    fused_score = round(
        0.40 * nlp_result["score"] +
        0.35 * company_result["score"] +
        0.25 * review_result["score"],
        4
    )

    if fused_score >= 0.70:
        verdict = "fake"
    elif fused_score >= 0.40:
        verdict = "suspicious"
    else:
        verdict = "real"

    all_reasons = (
        nlp_result["reasons"] +
        company_result["reasons"] +
        review_result["reasons"]
    )

    print(f"\n[Fusion] NLP:{nlp_result['score']} + Company:{company_result['score']} + Review:{review_result['score']} = {fused_score} → {verdict.upper()}")
    print("="*50)

    result = {
        "verdict": verdict,
        "score": fused_score,
        "top_reason": all_reasons[0] if all_reasons else "No suspicious signals detected",
        "reasons": all_reasons[:6],
        "signals": {
            "nlp": nlp_result["score"],
            "company": company_result["score"],
            "review": review_result["score"],
        },
        "highlighted": nlp_result["highlighted"],
        "flags": nlp_result["flags"],
        "company_details": company_result["details"],
        "review_details": review_result["details"],
        "from_cache": False,
        "platform": data.get("platform", "unknown"),
    }
    store_result(data.get("job_id", "unknown"), data, result)
    return jsonify(result), 200