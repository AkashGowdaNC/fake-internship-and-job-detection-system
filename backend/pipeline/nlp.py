# pipeline/nlp.py — rule-based NLP scanner for job description red flags
import re

RED_FLAGS = {
    "fee_demand": {
        "weight": 0.40,
        "label":  "Fee Demand",
        "patterns": [
            r"registration\s+fee",
            r"training\s+(fee|kit|cost|charges)",
            r"security\s+deposit",
            r"refundable\s+deposit",
            r"pay\s+(to\s+)?(join|start|apply)",
            r"processing\s+fee",
            r"admission\s+fee",
            r"joining\s+fee",
        ],
    },
    "document_demand": {
        "weight": 0.30,
        "label":  "Document Demand",
        "patterns": [
            r"send\s+(your\s+)?aadhaar",
            r"aadhaar\s+(card|number|copy)",
            r"pan\s+card",
            r"bank\s+(details|account\s+number)",
            r"passport\s+cop(y|ies)",
            r"upload\s+documents",
            r"submit\s+(your\s+)?documents",
            r"share\s+personal\s+details",
        ],
    },
    "urgency": {
        "weight": 0.10,
        "label":  "Urgency Signal",
        "patterns": [
            r"urgent\s+hiring",
            r"urgently\s+required",
            r"immediate\s+(joining|hire|opening)",
            r"limited\s+(seats|openings|positions)",
            r"apply\s+(today|now|immediately|fast)",
            r"last\s+date\s+(is\s+)?today",
            r"offer\s+valid\s+for\s+\d+\s+(hours?|days?)",
        ],
    },
    "unrealistic_offer": {
        "weight": 0.25,
        "label":  "Unrealistic Offer",
        "patterns": [
            r"guaranteed\s+(salary|income|job|placement)",
            r"earn\s+(rs\.?\s*)?\d[\d,]+\s*(per\s*)?(day|week)",
            r"(no|zero)\s+experience\s+required.{0,40}\d+\s*lpa",
            r"work\s+from\s+home.{0,40}(rs\.?\s*)?\d[\d,]+",
            r"part\s+time.{0,40}(rs\.?\s*)?\d[\d,]+\s*per\s*(day|hour)",
            r"100\s*%\s+(job\s+)?guarantee",
            r"fixed\s+monthly\s+income",
        ],
    },
    "free_contact": {
        "weight": 0.20,
        "label":  "Suspicious Contact",
        "patterns": [
            r"contact\s+(us\s+)?on\s+whatsapp",
            r"whatsapp\s+(only|us|at|number)",
            r"call\s+(us\s+)?at\s+[6-9]\d{9}",
            r"[a-z0-9._%+\-]+@gmail\.com",
            r"[a-z0-9._%+\-]+@yahoo\.com",
            r"[a-z0-9._%+\-]+@hotmail\.com",
            r"[a-z0-9._%+\-]+@rediffmail\.com",
        ],
    },
    "vague_description": {
        "weight": 0.10,
        "label":  "Vague Description",
        "patterns": [
            r"good\s+communication\s+skills\s+required",
            r"attractive\s+salary",
            r"salary\s+negotiable",
            r"freshers?\s+can\s+apply.{0,20}(lakhs?|lpa)",
            r"earn\s+from\s+home",
        ],
    },
}

def check_salary_anomaly(description, salary_text):
    text = (description + " " + salary_text).lower()
    fresher_keywords = [
        "fresher", "fresh graduate", "0 experience",
        "no experience", "entry level", "entry-level",
    ]
    is_fresher = any(kw in text for kw in fresher_keywords)
    if not is_fresher:
        return {"anomaly": False, "score": 0.0, "reason": None}
    nums = re.findall(r"(\d+(?:\.\d+)?)\s*(?:lpa|lakhs?|l\.p\.a)", text)
    if nums:
        max_sal = max(float(n) for n in nums)
        if max_sal >= 15:
            return {"anomaly": True, "score": 0.55,
                    "reason": f"Unrealistically high salary ({max_sal} LPA) for fresher role"}
        elif max_sal >= 10:
            return {"anomaly": True, "score": 0.25,
                    "reason": f"Suspiciously high salary ({max_sal} LPA) for entry-level role"}
    return {"anomaly": False, "score": 0.0, "reason": None}

def check_description_quality(description):
    word_count = len(description.split())
    if word_count < 30:
        return {"score": 0.50, "reason": "Job description is suspiciously short"}
    elif word_count < 80:
        return {"score": 0.25, "reason": "Job description lacks sufficient detail"}
    return {"score": 0.0, "reason": None}

def run_nlp(title, description, salary, contact_email):
    text = f"{title} {description} {salary} {contact_email}".lower()

    total_score = 0.0
    reasons     = []
    flags       = {}
    highlighted = []

    for category, cfg in RED_FLAGS.items():
        hit_count   = 0
        hit_phrases = []

        for pattern in cfg["patterns"]:
            found = re.search(pattern, text)
            if found:
                hit_count += 1
                phrase = re.sub(r"\s+", " ", found.group()).strip()
                if phrase and phrase not in hit_phrases:
                    hit_phrases.append(phrase)

        flags[category] = hit_count

        if hit_phrases:
            contribution = min(cfg["weight"] * hit_count, cfg["weight"])
            total_score += contribution
            phrases_str = ", ".join(f"'{p}'" for p in hit_phrases[:2])
            reasons.append(f"{cfg['label']}: {phrases_str}")
            highlighted.extend(hit_phrases[:2])

    salary_result = check_salary_anomaly(description, salary or "")
    if salary_result["anomaly"]:
        total_score += salary_result["score"]
        reasons.append(salary_result["reason"])

    quality_result = check_description_quality(description)
    if quality_result["score"] > 0:
        total_score += quality_result["score"] * 0.3
        if quality_result["reason"]:
            reasons.append(quality_result["reason"])

    final_score = round(min(total_score, 1.0), 4)
    print(f"[NLP] Score: {final_score} | Flags: {flags} | Reasons: {len(reasons)}")

    return {
        "score":       final_score,
        "reasons":     reasons,
        "flags":       flags,
        "highlighted": highlighted[:6],
    }