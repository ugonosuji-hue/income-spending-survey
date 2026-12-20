"""
Fill the survey with sample responses for testing and demonstration.

Submits generated responses through the real web form (Flask test client),
so they pass the same validation and are stored in MongoDB the same way as
real participants' answers. Replace them with real responses before using
the analysis for a client.

Usage:
    python seed_sample_data.py          # 80 responses
    python seed_sample_data.py 200      # custom number
"""
import random
import sys

from application import application
from user import EXPENSE_CATEGORIES

random.seed(7)

# Typical share of income spent on each category, and how often it is ticked
CATEGORY_PROFILE = {
    "utilities":     (0.10, 0.95),
    "entertainment": (0.07, 0.75),
    "school_fees":   (0.12, 0.40),
    "shopping":      (0.12, 0.85),
    "healthcare":    (0.08, 0.70),
}


def sample_response():
    age = random.randint(18, 70)
    gender = random.choices(["Male", "Female", "Other"], weights=[47, 47, 6])[0]
    # Income rises with age to a peak around 45-55, then eases off
    peak = 1 - ((age - 50) / 35) ** 2
    income = round(max(1800, random.gauss(3000 + 6000 * peak, 1200)), 2)

    form = {"age": age, "gender": gender, "total_income": income}
    for cat in EXPENSE_CATEGORIES:
        share, chance = CATEGORY_PROFILE[cat]
        if cat == "school_fees":
            chance = 0.65 if 28 <= age <= 55 else 0.15
        if cat == "healthcare" and age > 50:
            share *= 1.6
        if random.random() < chance:
            amount = income * share * random.uniform(0.5, 1.5)
            form[f"{cat}_check"] = "on"
            form[f"{cat}_amount"] = f"{amount:.2f}"
    return form


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 80
    client = application.test_client()
    saved = 0
    for _ in range(count):
        response = client.post("/", data=sample_response())
        saved += response.status_code == 302   # redirect = saved
    print(f"Submitted {saved} of {count} sample responses")


if __name__ == "__main__":
    main()
