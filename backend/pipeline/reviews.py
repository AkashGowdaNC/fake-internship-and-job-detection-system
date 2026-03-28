# pipeline/reviews.py — review authenticator
import re
import requests
import numpy as np
from datetime import datetime
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; ShieldJobBot/1.0)"}
TIMEOUT = 8

# Lazy load sentence transformer
_model = None

def get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        print("[Reviews] Loading sentence transformer model...")
        _model = SentenceTransformer("paraphrase-MiniLM-L6-v2")
        print("[Reviews] Model loaded.")
    return _model


# ── Scrape AmbitionBox ───────────────────────────────────────────────────────

def scrape_ambitionbox(company_name):
    slug = re.sub(r'[^a-z0-9]+', '-', company_name.lower()).strip('-')
    url  = f"https://www.ambitionbox.com/reviews/{slug}-reviews"
    reviews = []
    try:
        resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        if resp.status_code != 200:
            return []
        soup = BeautifulSoup(resp.text, "html.parser")

        # Extract review text blocks
        for card in soup.select("[class*='review'], [class*='Review']")[:20]:
            text = card.get_text(separator=" ", strip=True)
            if len(text) > 30:
                # Try to find date
                date_el = card.select_one("time, [class*='date'], [class*='Date']")
                date_str = None
                if date_el:
                    date_str = date_el.get("datetime") or date_el.get_text(strip=True)
                reviews.append({"text": text[:400], "date_str": date_str})

        print(f"[Reviews] AmbitionBox: {len(reviews)} reviews found")
    except Exception as e:
        print(f"[Reviews] AmbitionBox scrape failed: {e}")
    return reviews


# ── Parse dates ──────────────────────────────────────────────────────────────

def parse_dates(reviews):
    dates = []
    formats = [
        "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d", "%d %b %Y",
        "%b %Y", "%d/%m/%Y", "%B %Y",
    ]
    for r in reviews:
        ds = r.get("date_str", "") or ""
        ds = ds.strip()[:16]
        for fmt in formats:
            try:
                dates.append(datetime.strptime(ds, fmt[:len(ds)]))
                break
            except (ValueError, TypeError):
                continue
    return dates


# ── Temporal clustering ──────────────────────────────────────────────────────

def temporal_score(dates):
    if len(dates) < 3:
        return {"score": 0.0, "reason": None, "std_days": None}

    timestamps = [(d - datetime(2020, 1, 1)).days for d in dates]
    std = float(np.std(timestamps))

    if std < 3 and len(dates) >= 5:
        return {
            "score":    0.85,
            "reason":   f"All {len(dates)} reviews posted within {std:.0f} days — artificial seeding",
            "std_days": round(std, 1),
        }
    elif std < 7 and len(dates) >= 4:
        return {
            "score":    0.55,
            "reason":   f"Reviews clustered tightly (σ={std:.1f} days) — possible fake reviews",
            "std_days": round(std, 1),
        }
    return {"score": 0.0, "reason": None, "std_days": round(std, 1)}


# ── Semantic similarity ──────────────────────────────────────────────────────

def semantic_score(reviews):
    texts = [r["text"] for r in reviews if len(r.get("text", "")) > 20]
    if len(texts) < 3:
        return {"score": 0.0, "reason": None, "mean_sim": None}

    try:
        model      = get_model()
        embeddings = model.encode(texts, normalize_embeddings=True)
        sim_matrix = np.dot(embeddings, embeddings.T)
        np.fill_diagonal(sim_matrix, 0)
        n        = len(texts)
        mean_sim = float(sim_matrix.sum() / (n * (n - 1))) if n > 1 else 0

        print(f"[Reviews] Mean similarity: {mean_sim:.3f}")

        if mean_sim > 0.75:
            return {
                "score":    0.90,
                "reason":   f"Reviews highly similar (sim={mean_sim:.2f}) — likely AI-generated",
                "mean_sim": round(mean_sim, 3),
            }
        elif mean_sim > 0.65:
            return {
                "score":    0.60,
                "reason":   f"Reviews unusually similar (sim={mean_sim:.2f})",
                "mean_sim": round(mean_sim, 3),
            }
        return {"score": 0.0, "reason": None, "mean_sim": round(mean_sim, 3)}

    except Exception as e:
        print(f"[Reviews] Semantic check failed: {e}")
        return {"score": 0.0, "reason": None, "mean_sim": None}


# ── No reviews signal ────────────────────────────────────────────────────────

def no_review_score(reviews):
    if not reviews:
        return {"score": 0.20, "reason": "No reviews found for this company"}
    return {"score": 0.0, "reason": None}


# ── Main ─────────────────────────────────────────────────────────────────────

def check_reviews(company_name, linkedin_signals=None):
    """
    Returns:
        score    float [0,1]
        reasons  list[str]
        details  dict
    """
    print(f"[Reviews] Checking: {company_name}")

    # Fast path — large established companies don't need review check
    if linkedin_signals:
        staff   = linkedin_signals.get("staff_count", 0) or 0
        founded = linkedin_signals.get("founded_year") or 0
        age_yrs = (2026 - founded) if founded else 0
        if staff > 500 and age_yrs > 5:
            print(f"[Reviews] Large established company — skipping review check")
            return {
                "score":   0.0,
                "reasons": [],
                "details": {"source": "skipped", "note": "Large established company"},
            }

    reviews = scrape_ambitionbox(company_name)
    dates   = parse_dates(reviews)

    t_result  = temporal_score(dates)
    s_result  = semantic_score(reviews)
    nr_result = no_review_score(reviews)

    if not reviews:
        score = nr_result["score"]
    else:
        score = max(t_result["score"], s_result["score"])
        if t_result["score"] > 0.4 and s_result["score"] > 0.4:
            score = min(score + 0.15, 1.0)

    reasons = [
        r for r in [t_result["reason"], s_result["reason"], nr_result["reason"]]
        if r
    ]

    print(f"[Reviews] Score: {score} | Reviews: {len(reviews)} | Dates parsed: {len(dates)}")

    return {
        "score":   round(score, 4),
        "reasons": reasons,
        "details": {
            "total_reviews": len(reviews),
            "dates_parsed":  len(dates),
            "temporal":      t_result,
            "semantic":      s_result,
        },
    }