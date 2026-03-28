# pipeline/mca21.py — MCA21 India company registration check
import re
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en-US,en;q=0.9",
}
TIMEOUT = 10

STRIP_SUFFIXES = [
    "private limited", "pvt ltd", "pvt. ltd", "pvt. ltd.",
    "limited", "ltd", "llp", "inc", "corp", "corporation",
    "solutions", "services", "technologies", "tech", "systems",
    "india", "group", "enterprises", "global", "international",
]

INDIAN_SIGNALS = [
    "india", "indian", "pvt", "private", "ltd", "llp",
    "bengaluru", "bangalore", "mumbai", "delhi", "chennai",
    "hyderabad", "pune", "kolkata", "ahmedabad",
]

CIN_PATTERN = re.compile(r'[UL]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}')


def normalize(name):
    n = name.lower().strip()
    for s in STRIP_SUFFIXES:
        n = re.sub(r'\b' + re.escape(s) + r'\b', '', n)
    return re.sub(r'\s+', ' ', re.sub(r'[^\w\s]', ' ', n)).strip()


def looks_indian(name):
    return any(s in name.lower() for s in INDIAN_SIGNALS)


def check_via_google(company_name, normalized):
    """Search Google for CIN number — most reliable public signal."""
    try:
        query  = f"{company_name} CIN number MCA india"
        url    = f"https://www.google.com/search?q={requests.utils.quote(query)}&num=5"
        resp   = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        text   = resp.text

        # Look for CIN pattern in Google results
        cin = CIN_PATTERN.search(text.upper())
        if cin:
            print(f"[MCA21] ✅ CIN found via Google: {cin.group()}")
            return {
                "registered": True,
                "score":      0.0,
                "reason":     None,
                "details":    {"source": "google", "cin": cin.group()},
            }

        # Look for MCA or ROC mentions
        lower = text.lower()
        if "registrar of companies" in lower or "mca.gov.in" in lower:
            if normalized in lower or company_name.lower() in lower:
                print(f"[MCA21] ✅ Found MCA reference for {company_name}")
                return {
                    "registered": True,
                    "score":      0.0,
                    "reason":     None,
                    "details":    {"source": "google-mca-ref"},
                }

    except Exception as e:
        print(f"[MCA21] Google check failed: {e}")
    return None


def check_via_indiafilings(normalized):
    """Check indiafilings.com company search."""
    try:
        resp = requests.get(
            f"https://www.indiafilings.com/learn/company-search/?q={normalized}",
            headers=HEADERS,
            timeout=TIMEOUT,
        )
        if resp.status_code == 200:
            cin = CIN_PATTERN.search(resp.text.upper())
            if cin or normalized in resp.text.lower():
                print(f"[MCA21] ✅ Found via IndiaFilings")
                return {
                    "registered": True,
                    "score":      0.0,
                    "reason":     None,
                    "details":    {"source": "indiafilings", "cin": cin.group() if cin else ""},
                }
    except Exception as e:
        print(f"[MCA21] IndiaFilings failed: {e}")
    return None


def check_mca21(company_name, linkedin_signals=None):
    """
    Check India company registration using multiple sources.
    Also uses LinkedIn signals as a strong proxy for legitimacy.
    """
    if not company_name:
        return {"registered": None, "score": 0.1, "reason": None, "details": {}}

    normalized = normalize(company_name)
    print(f"[MCA21] Checking: '{company_name}' → '{normalized}'")

    # ── Fast path: LinkedIn signals as legitimacy proxy ──────────────────────
    # A company with 1000+ staff, founded 5+ years ago, claimed page
    # is almost certainly legitimate — skip expensive MCA check
    if linkedin_signals:
        staff    = linkedin_signals.get("staff_count", 0) or 0
        founded  = linkedin_signals.get("founded_year") or 0
        claimed  = linkedin_signals.get("is_claimed", False)
        age_yrs  = (2026 - founded) if founded else 0

        if staff > 500 and age_yrs > 5 and claimed:
            print(f"[MCA21] ✅ Strong LinkedIn signals — skipping MCA check")
            return {
                "registered": True,
                "score":      0.0,
                "reason":     None,
                "details":    {
                    "source":  "linkedin-proxy",
                    "note":    f"{staff} staff, {age_yrs} yrs old, claimed page",
                },
            }

        # Moderate signals — still probably legit
        if staff > 100 and age_yrs > 2:
            print(f"[MCA21] ✅ Moderate LinkedIn signals — likely legit")
            return {
                "registered": None,
                "score":      0.05,
                "reason":     None,
                "details":    {"source": "linkedin-proxy", "note": "Moderate signals"},
            }

    # ── For clearly Indian companies — run full check ─────────────────────────
    if looks_indian(company_name):

        # Try Google CIN search
        result = check_via_google(company_name, normalized)
        if result:
            return result

        # Try IndiaFilings
        result2 = check_via_indiafilings(normalized)
        if result2:
            return result2

        # Not found — Indian company not registered
        print(f"[MCA21] ❌ Indian company not found in any register")
        return {
            "registered": False,
            "score":      0.65,
            "reason":     f"'{company_name}' not found in India company register",
            "details":    {"source": "exhausted"},
        }

    # ── Foreign company — low penalty ────────────────────────────────────────
    print(f"[MCA21] Foreign/unknown company — no MCA check")
    return {
        "registered": None,
        "score":      0.05,
        "reason":     None,
        "details":    {"source": "not-applicable", "note": "Non-Indian company"},
    }