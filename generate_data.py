import os
import random
from datetime import date, timedelta
import pandas as pd

from database import init_db, insert_complaint

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "data", "complaints.csv")

DEPARTMENTS = [
    "Water Supply",
    "Electricity",
    "Public Works",
    "Health",
    "Education",
    "Municipal Corporation",
    "Revenue",
    "Police",
    "Agriculture",
    "Women & Child Development",
]
DISTRICTS = [
    "Bhopal", "Indore", "Gwalior", "Jabalpur", "Ujjain",
    "Sagar", "Rewa", "Satna", "Betul", "Chhindwara",
]
CATEGORIES = [
    "Water", "Electricity", "Roads", "Sanitation", "Street Light",
    "Health", "School", "Land Record", "Law & Order", "Ration",
]
SERVICE_TYPES = [
    "New Connection", "Repair", "Billing", "Certificate", "Permit",
    "Inspection", "Grievance", "Other",
]
LANGUAGES = ["English", "Hindi"]
STATUSES = ["Pending", "Resolved", "Reopened", "Closed"]
QUALITY = ["Good", "Average", "Poor"]

TITLES = {
    "Water": [
        "No water supply in ward",
        "Dirty drinking water",
        "Water leakage on main road",
        "Low water pressure",
    ],
    "Electricity": [
        "Frequent power outage",
        "Street light not working",
        "Electricity bill error",
        "Transformer failure",
    ],
    "Roads": [
        "Potholes on main road",
        "Road damage after rain",
        "Broken footpath",
    ],
    "Sanitation": [
        "Garbage not collected",
        "Overflowing drain",
        "Public toilet not cleaned",
    ],
    "Street Light": [
        "Street light not working",
        "Dark street at night",
    ],
    "Health": [
        "Medicines unavailable at hospital",
        "Doctor not available",
    ],
    "School": [
        "Teacher absent in school",
        "School building repair needed",
    ],
    "Land Record": [
        "Land record correction",
        "Mutation delay",
    ],
    "Law & Order": [
        "Noise complaint",
        "Encroachment on public land",
    ],
    "Ration": [
        "Ration card not issued",
        "Fair shop grain shortage",
    ],
}

DESCRIPTIONS = {
    "English": "Residents of {district} are facing repeated {category} issues. {title}. Immediate action is requested.",
    "Hindi": "{district} के निवासी बार-बार {category} समस्या का सामना कर रहे हैं। {title}. तुरंत कार्रवाई का अनुरोध है।",
}


def random_date():
    start = date.today() - timedelta(days=180)
    return (start + timedelta(days=random.randint(0, 180))).isoformat()


def generate(n=700):
    random.seed(42)
    rows = []
    cid = 1
    for i in range(n):
        category = random.choice(CATEGORIES)
        district = random.choice(DISTRICTS)
        department = random.choice(DEPARTMENTS)
        lang = random.choice(LANGUAGES)
        title = random.choice(TITLES[category])
        desc = DESCRIPTIONS[lang].format(district=district, category=category, title=title)
        status = random.choice(STATUSES)
        resolution_date = ""
        resolution_quality = ""
        if status in ("Resolved", "Closed"):
            resolution_date = random_date()
            resolution_quality = random.choice(QUALITY)
        row = {
            "complaint_id": f"MP-2025-{cid:04d}",
            "title": title,
            "description": desc,
            "language": lang,
            "department": department,
            "category": category,
            "district": district,
            "service_type": random.choice(SERVICE_TYPES),
            "date": random_date(),
            "status": status,
            "resolution_date": resolution_date,
            "resolution_quality": resolution_quality,
        }
        rows.append(row)
        cid += 1

    # Inject deliberate repeat complaints (same category + district, similar titles)
    repeat_templates = [
        ("Water", "Bhopal", "No water supply in ward"),
        ("Electricity", "Indore", "Frequent power outage"),
        ("Roads", "Gwalior", "Potholes on main road"),
        ("Sanitation", "Jabalpur", "Garbage not collected"),
        ("Street Light", "Ujjain", "Street light not working"),
    ]
    for category, district, title in repeat_templates:
        for _ in range(6):
            lang = random.choice(LANGUAGES)
            desc = DESCRIPTIONS[lang].format(district=district, category=category, title=title)
            status = random.choice(["Pending", "Resolved", "Reopened"])
            resolution_date = random_date() if status in ("Resolved", "Closed") else ""
            resolution_quality = random.choice(QUALITY) if status in ("Resolved", "Closed") else ""
            rows.append(
                {
                    "complaint_id": f"MP-2025-{cid:04d}",
                    "title": title,
                    "description": desc,
                    "language": lang,
                    "department": random.choice(DEPARTMENTS),
                    "category": category,
                    "district": district,
                    "service_type": random.choice(SERVICE_TYPES),
                    "date": random_date(),
                    "status": status,
                    "resolution_date": resolution_date,
                    "resolution_quality": resolution_quality,
                }
            )
            cid += 1

    df = pd.DataFrame(rows)
    df.to_csv(CSV_PATH, index=False)
    init_db()
    for _, r in df.iterrows():
        insert_complaint(r.to_dict())
    print(f"Generated {len(df)} synthetic demo records -> {CSV_PATH}")
    print("All data is SYNTHETIC DEMO DATA for hackathon purposes only.")


if __name__ == "__main__":
    generate()