# pipeline/company.py — company verification signals
import re
import requests
from datetime import datetime, timezone
from urllib.parse import urlparse
from bs4 import BeautifulSoup
from pipeline.mca21 import check_mca21

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; ShieldJobBot/1.0)"}
TIMEOUT = 4
TRUST_PAGES = ["/about", "/team", "/careers", "/contact", "/blog", "/press"]

FREE_EMAIL_DOMAINS = {
    "gmail.com", "yahoo.com", "hotmail.com", "outlook.com",
    "rediffmail.com", "ymail.com", "protonmail.com"
}


def check_domain_age(website_url):
    if not website_url:
        return {"age_days": None, "score": 0.2, "reason": None}
    try:
        import whois
        domain = urlparse(website_url).netloc.replace("www.", "").strip()
        if not domain:
            return {"age_days": None, "score": 0.2, "reason": None}
        w = whois.whois(domain)
        creation = w.creation_date
        if isinstance(creation, list):
            creation = creation[0]
        if not creation:
            return {"age_days": None, "score": 0.15, "reason": None}
        if creation.tzinfo is None:
            creation = creation.replace(tzinfo=timezone.utc)
        age_days = (datetime.now(timezone.utc) - creation).days
        if age_days < 30:
            score  = 0.90
            reason = f"Company website only {age_days} days old"
        elif age_days < 90:
            score  = 0.65
            reason = f"Company website only {age_days} days old"
        elif age_days < 365:
            score  = 0.25
            reason = None
        else:
            score  = 0.0
            reason = None
        return {"age_days": age_days, "score": score, "reason": reason, "domain": domain}
    except Exception as e:
        print(f"[Company] WHOIS failed: {e}")
        return {"age_days": None, "score": 0.1, "reason": None}


def check_website_depth(website_url):
    if not website_url:
        return {"pages_found": 0, "trust_pages": [], "score": 0.25, "reason": None}
    try:
        resp = requests.get(website_url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=True)
        soup = BeautifulSoup(resp.text, "html.parser")
        base_domain = urlparse(website_url).netloc
        internal_links = set()
        trust_pages_found = []
        for a in soup.find_all("a", href=True):
            href = a["href"].lower()
            for tp in TRUST_PAGES:
                if tp in href and tp not in trust_pages_found:
                    trust_pages_found.append(tp)
            if href.startswith("/") or base_domain in href:
                internal_links.add(href.split("?")[0])
        pages     = len(internal_links)
        has_trust = len(trust_pages_found) >= 2
        if pages < 3 and not has_trust:
            score  = 0.80
            reason = "Company website has very few pages — possible fake site"
        elif not has_trust:
            score  = 0.40
            reason = "Company website lacks About/Team/Contact pages"
        else:
            score  = 0.0
            reason = None
        return {"pages_found": pages, "trust_pages": trust_pages_found, "has_trust": has_trust, "score": score, "reason": reason}
    except Exception:
        print(f"[Company] Website crawl skipped for {website_url}")
        return {"pages_found": None, "trust_pages": [], "score": 0.0, "reason": None}


def score_linkedin_signals(signals):
    if not signals:
        return {"score": 0.3, "reasons": []}
    score   = 0.0
    reasons = []
    staff = signals.get("staff_count", 0)
    if staff == 0:
        score += 0.35
        reasons.append("Company has 0 employees listed on LinkedIn")
    elif staff < 10:
        score += 0.20
        reasons.append(f"Company has only {staff} employees on LinkedIn")
    founded = signals.get("founded_year")
    if founded:
        age = datetime.now().year - founded
        if age < 1:
            score += 0.30
            reasons.append("Company founded less than 1 year ago")
        elif age < 2:
            score += 0.15
            reasons.append("Company founded less than 2 years ago")
    page_age = signals.get("page_age_days")
    if page_age is not None and page_age < 90:
        score += 0.20
        reasons.append(f"LinkedIn company page only {page_age} days old")
    if not signals.get("is_claimed"):
        score += 0.15
        reasons.append("LinkedIn company page is unclaimed/unverified")
    if not signals.get("is_active"):
        score += 0.10
        reasons.append("LinkedIn company page is inactive")
    return {"score": min(score, 1.0), "reasons": reasons}


def check_email_domain(contact_email, company_website):
    if not contact_email:
        return {"score": 0.0, "reason": None}
    email_domain = contact_email.split("@")[-1].lower() if "@" in contact_email else ""
    if email_domain in FREE_EMAIL_DOMAINS:
        return {"score": 0.65, "reason": f"Recruiter uses free email ({email_domain}) instead of company email"}
    if company_website:
        site_domain = urlparse(company_website).netloc.replace("www.", "").lower()
        if email_domain and site_domain and email_domain != site_domain:
            return {"score": 0.35, "reason": f"Recruiter email domain doesn't match company website"}
    return {"score": 0.0, "reason": None}


def verify_company(company_name, website_url, contact_email, linkedin_signals):
    print(f"\n[Company] Verifying: {company_name} | {website_url}")

    domain_result   = check_domain_age(website_url)
    website_result  = check_website_depth(website_url)
    linkedin_result = score_linkedin_signals(linkedin_signals)
    email_result    = check_email_domain(contact_email, website_url)
    mca_result      = check_mca21(company_name, linkedin_signals)

    print(f"[Company] Domain age : {domain_result.get('age_days')} days | score: {domain_result['score']}")
    print(f"[Company] Website    : {website_result.get('pages_found')} pages | score: {website_result['score']}")
    print(f"[Company] LinkedIn   : score: {linkedin_result['score']}")
    print(f"[Company] Email      : score: {email_result['score']}")
    print(f"[Company] MCA21      : registered={mca_result['registered']} | score: {mca_result['score']}")

    # If company is confirmed legit via LinkedIn proxy — ignore website crawl
    # Large companies block scrapers so website score would be unfairly high
    website_score = website_result["score"]
    if mca_result.get("details", {}).get("source") == "linkedin-proxy":
        website_score = 0.0

    score = (
        0.35 * domain_result["score"] +
        0.10 * website_score +
        0.25 * linkedin_result["score"] +
        0.10 * email_result["score"] +
        0.20 * mca_result["score"]
    )

    age = domain_result.get("age_days")
    if age is not None and age < 30:
        score = max(score, 0.60)
    if mca_result.get("registered") is False:
        score = max(score, 0.55)

    reasons = []
    for r in [domain_result.get("reason"), website_result.get("reason"),
              email_result.get("reason"), mca_result.get("reason")]:
        if r:
            reasons.append(r)
    reasons.extend(linkedin_result.get("reasons", []))

    return {
        "score":   round(min(score, 1.0), 4),
        "reasons": reasons,
        "details": {
            "domain":   domain_result,
            "website":  website_result,
            "linkedin": linkedin_result,
            "email":    email_result,
            "mca21":    mca_result,
        },
    }