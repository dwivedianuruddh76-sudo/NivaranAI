# NIVARANAI

**MP Grievance Root-Cause Intelligence and Repeat-Complaint Prevention Platform**  
Tagline: *From Repeated Complaints to Permanent Solutions.*  
Target Context: Madhya Pradesh, India (Public Service Management Dept., CM Helpline 181, Line Departments)

> ⚠️ Hackathon prototype. All data is **SYNTHETIC DEMO DATA** — not actual CM Helpline 181 records.

## What it does
NIVARANAI is an analytics layer for grievance management that goes beyond faster classification to actually **reduce repeat complaints**:
- Detects recurring grievance patterns (category × district)
- Identifies likely service-delivery root causes (TF-IDF + K-Means clustering)
- Detects near-duplicate/repeat complaints (TF-IDF + cosine similarity)
- Analyses resolution quality
- Recommends preventive interventions to department officers
- Tracks whether preventive actions reduce repeat complaints

## Features
1. Overview — KPI cards, department/district/monthly charts, top recurring problems
2. Register Complaint — submit grievances (saved to SQLite)
3. Complaint Explorer — browse, filter, download/upload CSV
4. AI Analysis — similarity search on complaint text
5. Root Cause Intelligence — clustering of complaints into root-cause themes
6. Geo Intelligence — district patterns and repeat complaints by area
7. Prevention Recommendations — preventive interventions with impact tracking
8. Intervention Tracker — log and monitor officer interventions
9. About Project — problem, solution, stack, methodology, governance

## Tech Stack (free / local, no paid APIs)
Python, Streamlit, Pandas, NumPy, Scikit-learn, TF-IDF, Cosine Similarity, K-Means, Plotly, SQLite.

## Project Files
- `app.py` — Streamlit application (all pages)
- `database.py` — SQLite initialization and CRUD
- `ai_engine.py` — text preprocessing, TF-IDF, similarity, K-Means clustering
- `analytics.py` — metrics and repeat-pattern computation
- `recommendations.py` — preventive intervention recommendations
- `generate_data.py` — synthetic demo data generator
- `requirements.txt` — Python dependencies
- `data/complaints.csv` — generated synthetic dataset
- `data/complaints.db` — SQLite database (generated)

## Run locally (Windows)

1. Open the folder in VS Code:
   ```
   cd NivaranAI
   ```

2. Install dependencies (one time):
   ```
   pip install -r requirements.txt
   ```

3. Generate the synthetic demo dataset and initialize the database:
   ```
   python generate_data.py
   ```

4. Launch the application:
   ```
   streamlit run app.py
   ```

## Demo credentials / data
No login required. All complaint records are synthetic. Use the sidebar filters to explore departments, districts, and statuses.

## Privacy & Governance
- No real citizen personal information is collected or used.
- Human officers must verify root-cause findings before action.
- No automatic adverse action against citizens or officers.
- Recommendations and interventions are recorded for review.