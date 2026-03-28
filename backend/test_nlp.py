from pipeline.nlp import run_nlp

result = run_nlp(
    title="Data Entry Work From Home",
    description="""Urgent hiring! Earn Rs 50,000 per day from home. 
    No experience required. Send your Aadhaar card and PAN card to apply. 
    Registration fee of Rs 500 required. Contact on WhatsApp only. 
    Guaranteed salary. Limited seats available apply today.""",
    salary="50000 per day",
    contact_email="recruiter123@gmail.com"
)

print("Score   :", result["score"])
print("Reasons :", result["reasons"])
print("Flags   :", result["flags"])
print("Highlighted:", result["highlighted"])