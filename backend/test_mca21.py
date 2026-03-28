from pipeline.mca21 import check_mca21

print("=== Test 1: Infosys (large Indian company) ===")
r = check_mca21("Infosys Limited", linkedin_signals={
    "staff_count": 300000, "founded_year": 1981, "is_claimed": True
})
print("Registered:", r["registered"], "| Score:", r["score"])
print("Details:", r["details"])

print("\n=== Test 2: QuickEarn India (fake) ===")
r2 = check_mca21("QuickEarn India Pvt Ltd", linkedin_signals={
    "staff_count": 0, "founded_year": 2025, "is_claimed": False
})
print("Registered:", r2["registered"], "| Score:", r2["score"])
print("Reason:", r2["reason"])

print("\n=== Test 3: ShopBack (foreign) ===")
r3 = check_mca21("ShopBack", linkedin_signals={
    "staff_count": 1056, "founded_year": 2014, "is_claimed": True
})
print("Registered:", r3["registered"], "| Score:", r3["score"])

print("\n=== Test 4: Small Indian startup (suspicious) ===")
r4 = check_mca21("TechRise India Pvt Ltd", linkedin_signals={
    "staff_count": 5, "founded_year": 2024, "is_claimed": False
})
print("Registered:", r4["registered"], "| Score:", r4["score"])
print("Reason:", r4["reason"])