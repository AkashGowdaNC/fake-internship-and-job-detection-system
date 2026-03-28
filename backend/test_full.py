import requests

# Simulate a fake job posting
fake_job = {
    "platform": "naukri",
    "url": "https://www.naukri.com/job-listings-fake-123",
    "job_id": "fake-test-001",
    "title": "Data Entry Work From Home",
    "company": "QuickEarn India Pvt Ltd",
    "location": "Work From Home",
    "description": """Urgent hiring! Earn Rs 50,000 per day working from home. 
    No experience required. Send your Aadhaar card and PAN card to apply. 
    Registration fee of Rs 500 required. Contact on WhatsApp only. 
    Guaranteed salary every month. Limited seats available apply today.
    Freshers can apply. Attractive salary package offered.""",
    "salary": "50000 per day",
    "contact_email": "quickearn.jobs@gmail.com",
    "company_signals": {
        "staff_count": 3,
        "founded_year": 2024,
        "is_claimed": False,
        "is_active": True,
        "page_age_days": 45,
        "hq_country": "India",
        "hq_city": "Delhi",
        "website": "",
        "email_domains": [],
    }
}

print("Sending fake job to backend...")
resp = requests.post("http://localhost:5000/analyze", json=fake_job)
result = resp.json()

print("\n========== RESULT ==========")
print(f"Verdict  : {result['verdict'].upper()}")
print(f"Score    : {result['score']} ({round(result['score']*100)}% risk)")
print(f"Top reason: {result['top_reason']}")
print("\nAll reasons:")
for r in result.get('reasons', []):
    print(f"  • {r}")
print("\nSignal breakdown:")
print(f"  NLP     : {result['signals']['nlp']}")
print(f"  Company : {result['signals']['company']}")
print(f"  Review  : {result['signals']['review']}")