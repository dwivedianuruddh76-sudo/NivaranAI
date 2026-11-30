import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import (
    init_db,
    insert_complaint,
    load_complaints,
    save_dataframe,
    init_interventions_table,
    insert_intervention,
    load_interventions,
)
from analytics import compute_metrics, get_repeat_complaints
from ai_engine import preprocess_text, build_corpus, vectorize, find_similar, cluster_root_causes
from recommendations import generate_recommendations

st.set_page_config(page_title="NIVARANAI", page_icon="\U0001F6E1", layout="wide")

st.markdown(
    """
    <style>
    .main {background-color: #f5f7fa;}
    .block-container {padding-top: 1.2rem;}
    h1, h2, h3 {color: #1b2a4a;}
    .metric-card {
        background: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px;
        padding: 16px; text-align: center; box-shadow: 0 2px 6px rgba(0,0,0,0.04);
    }
    .metric-value {font-size: 26px; font-weight: 800; color: #1b2a4a;}
    .metric-label {font-size: 12px; color: #64748b; text-transform: uppercase; letter-spacing: .5px;}
    .header-band {
        background: #1b2a4a; color: #fff; padding: 20px 24px; border-radius: 12px;
        margin-bottom: 24px;
    }
    .header-band h1 {margin: 0; color: #fff; font-size: 30px;}
    .header-band p {margin: 4px 0 0; color: #cbd5e1; font-size: 15px;}
    .badge {display:inline-block; padding:2px 8px; border-radius:10px; font-size:11px;
            font-weight:700; color:#fff; background:#475569;}
    .warn {background:#ef4444;} .ok {background:#10b981;} .mild {background:#f59e0b;}
    div.stButton > button {background:#1b2a4a; color:#fff; border:none; border-radius:6px; padding:6px 16px;}
    div.stButton > button:hover {background:#33497a;}
    .footer {color:#64748b; font-size:12px; padding-top:16px; border-top:1px solid #e2e8f0;}
    .synthetic {color:#dc2626; font-weight:700; font-size:12px;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="header-band">
        <h1>\U0001F6E1 NIVARANAI</h1>
        <p>AI-Powered Grievance Intelligence &amp; Prevention Platform &nbsp;|&nbsp; Madhya Pradesh, India</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "data_ready" not in st.session_state:
    st.session_state.data_ready = False

init_db()
init_interventions_table()
df = load_complaints()
if df.empty:
    csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "complaints.csv")
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        save_dataframe(df)
    else:
        st.warning("No dataset found. Please run `python generate_data.py` first to create the demo dataset.")
        st.stop()

st.session_state.data_ready = True
st.markdown(
    '<p class="synthetic">\u26a0\ufe0f All records are SYNTHETIC DEMO DATA for hackathon demonstration only \u2014 not actual CM Helpline 181 records.</p>',
    unsafe_allow_html=True,
)

st.sidebar.markdown('<div class="sidebar-title">NIVARANAI</div>', unsafe_allow_html=True)
PAGES = [
    "Overview",
    "Register Complaint",
    "Complaint Explorer",
    "AI Analysis",
    "Root Cause Intelligence",
    "Geo Intelligence",
    "Prevention Recommendations",
    "Intervention Tracker",
    "About Project",
]
choice = st.sidebar.radio("Navigate", PAGES, index=0)
st.sidebar.markdown("---")
st.sidebar.markdown("**Dataset**")
st.sidebar.write(f"Total records: {len(df)}")
st.sidebar.markdown("**Filters**")
dept_filter = st.sidebar.multiselect("Department", sorted(df["department"].dropna().unique()), default=[])
district_filter = st.sidebar.multiselect("District", sorted(df["district"].dropna().unique()), default=[])
status_filter = st.sidebar.multiselect("Status", sorted(df["status"].dropna().unique()), default=[])

fdf = df.copy()
if dept_filter:
    fdf = fdf[fdf["department"].isin(dept_filter)]
if district_filter:
    fdf = fdf[fdf["district"].isin(district_filter)]
if status_filter:
    fdf = fdf[fdf["status"].isin(status_filter)]
# ---------- Overview ----------
if choice == "Overview":
    m = compute_metrics(fdf)
    c1, c2, c3, c4, c5 = st.columns(5)
    cards = [
        ("Total Complaints", m["total"], "#1b2a4a"),
        ("Pending", m["pending"], "#f59e0b"),
        ("Resolved", m["resolved"], "#10b981"),
        ("Reopened", m["reopened"], "#ef4444"),
        ("Repeat Complaints", m["repeat"], "#7c3aed"),
    ]
    for col, (label, val, color) in zip([c1, c2, c3, c4, c5], cards):
        with col:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value" style="color:{color}">{val:,}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    st.subheader("Department-wise Distribution")
    if not m["by_department"].empty:
        fig = px.bar(
            x=m["by_department"].index,
            y=m["by_department"].values,
            labels={"x": "Department", "y": "Complaints"},
            color_discrete_sequence=["#1b2a4a"],
        )
        fig.update_layout(height=340, showlegend=False, margin=dict(t=10, b=10))
        st.plotly_chart(fig, use_container_width=True)
    c_left, c_right = st.columns(2)
    with c_left:
        st.subheader("District-wise Distribution")
        if not m["by_district"].empty:
            fig = px.bar(
                x=m["by_district"].index,
                y=m["by_district"].values,
                labels={"x": "District", "y": "Complaints"},
                color_discrete_sequence=["#33497a"],
            )
            fig.update_layout(height=340, showlegend=False, margin=dict(t=10, b=10))
            st.plotly_chart(fig, use_container_width=True)
    with c_right:
        st.subheader("Monthly Complaint Trends")
        if not m["monthly"].empty:
            fig = px.line(
                m["monthly"], x="date", y="count", markers=True,
                labels={"date": "Month", "count": "Complaints"},
                color_discrete_sequence=["#1b2a4a"],
            )
            fig.update_layout(height=340, margin=dict(t=10, b=10))
            st.plotly_chart(fig, use_container_width=True)
    st.subheader("Top Recurring Problems (Category + District)")
    if not m["top_recurring"].empty:
        st.dataframe(m["top_recurring"], use_container_width=True, hide_index=True)
    else:
        st.info("No repeat patterns detected in current filter.")
# ---------- Register Complaint ----------
elif choice == "Register Complaint":
    st.subheader("Register a New Complaint")

    # Configurable duplicate detection threshold
    dup_threshold = st.slider(
        "Duplicate detection threshold",
        0.0,
        1.0,
        0.30,
        0.05,
        help="Existing complaints with similarity above this value trigger a review warning.",
    )

    # If a complaint is pending confirmation due to duplicate detection, show review UI
    pending = st.session_state.get("pending_complaint")
    if pending is not None:
        st.warning("⚠️ Potential duplicate complaint detected!")
        st.write(
            "The following existing complaints are similar to your new complaint. "
            "Saving anyway will create a new record — legitimate complaints may be repeated."
        )
        sim_df = pending["similar_matches"].copy()
        sim_df["similarity"] = (sim_df["similarity"] * 100).round(1).astype(str) + "%"
        st.dataframe(
            sim_df[["complaint_id", "title", "department", "district", "similarity"]],
            use_container_width=True,
            hide_index=True,
        )
        c1, c2 = st.columns(2)
        with c1:
            if st.button("Confirm and Save Anyway", type="primary"):
                rec = pending["record"]
                try:
                    insert_complaint(rec)
                    st.session_state.pending_complaint = None
                    st.success(f"Complaint {rec['complaint_id']} registered successfully.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to save complaint: {e}")
        with c2:
            if st.button("Cancel"):
                st.session_state.pending_complaint = None
                st.rerun()
    else:
        # Normal registration form
        with st.form("reg_form", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            with c1:
                title = st.text_input("Complaint Title *")
                language = st.selectbox("Language", ["English", "Hindi"])
                department = st.selectbox("Department", [
                    "Water Supply", "Electricity", "Public Works", "Health", "Education",
                    "Municipal Corporation", "Revenue", "Police", "Agriculture", "Women & Child Development",
                ])
                category = st.selectbox("Category", [
                    "Water", "Electricity", "Roads", "Sanitation", "Street Light",
                    "Health", "School", "Land Record", "Law & Order", "Ration",
                ])
            with c2:
                description = st.text_area("Complaint Description *", height=110)
                district = st.selectbox("District", [
                    "Bhopal", "Indore", "Gwalior", "Jabalpur", "Ujjain",
                    "Sagar", "Rewa", "Satna", "Betul", "Chhindwara",
                ])
                service_type = st.selectbox("Service Type", [
                    "New Connection", "Repair", "Billing", "Certificate", "Permit",
                    "Inspection", "Grievance", "Other",
                ])
                comp_date = st.date_input("Date", value=date.today())
            with c3:
                status = st.selectbox("Status", ["Pending", "Resolved", "Reopened", "Closed"], index=0)
                resolution_date = st.text_input("Resolution Date (YYYY-MM-DD, optional)")
                resolution_quality = st.selectbox("Resolution Quality", ["", "Good", "Average", "Poor"])
            submitted = st.form_submit_button("Submit Complaint")
            if submitted:
                if not title or not description:
                    st.error("Title and Description are required.")
                else:
                    import uuid
                    rec = {
                        "complaint_id": f"MP-{comp_date.year}-{uuid.uuid4().hex[:6].upper()}",
                        "title": title,
                        "description": description,
                        "language": language,
                        "department": department,
                        "category": category,
                        "district": district,
                        "service_type": service_type,
                        "date": comp_date.isoformat(),
                        "status": status,
                        "resolution_date": resolution_date,
                        "resolution_quality": resolution_quality,
                    }
                    # Run duplicate detection before saving
                    query_text = f"{title} {description}"
                    # Reload complaints from DB to include any newly saved records
                    df = load_complaints()
                    try:
                        sim_df = find_similar(query_text, df, threshold=dup_threshold, top_n=5)
                    except Exception as e:
                        st.error(f"Duplicate check failed: {e}")
                        sim_df = pd.DataFrame()

                    if not sim_df.empty:
                        # Store pending complaint and show review warning
                        st.session_state.pending_complaint = {
                            "record": rec,
                            "similar_matches": sim_df,
                        }
                        st.rerun()
                    else:
                        # No similar complaints — save directly
                        try:
                            insert_complaint(rec)
                            st.success(f"Complaint {rec['complaint_id']} registered successfully.")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Failed to save complaint: {e}")
# ---------- Complaint Explorer ----------
elif choice == "Complaint Explorer":
    st.subheader("Complaint Explorer")
    st.write(f"Showing {len(fdf)} complaint(s) after filters.")
    csv = fdf.to_csv(index=False).encode("utf-8")
    st.download_button("Download Filtered CSV", csv, "nivaranai_filtered.csv", "text/csv")
    st.dataframe(
        fdf[["complaint_id", "title", "department", "category", "district", "service_type", "date", "status", "resolution_quality"]],
        use_container_width=True, hide_index=True,
    )
    st.subheader("Upload Complaints (CSV)")
    up = st.file_uploader("Upload a CSV with complaint records", type=["csv"])
    if up is not None:
        try:
            udf = pd.read_csv(up)
            required = {"title", "description", "department", "category", "district"}
            if not required.issubset(set(udf.columns)):
                st.error(f"CSV must contain columns: {', '.join(required)}")
            else:
                for _, r in udf.iterrows():
                    insert_complaint(r.to_dict())
                st.success(f"Uploaded {len(udf)} records.")
                st.rerun()
        except Exception as e:
            st.error(f"Upload failed: {e}")

# ---------- AI Analysis ----------
elif choice == "AI Analysis":
    st.subheader("AI Complaint Analysis — Similarity Detection")
    query = st.text_area("Enter complaint text to find similar records", height=100,
                         placeholder="e.g. Frequent power outage in Indore")
    threshold = st.slider("Similarity threshold", 0.0, 1.0, 0.30, 0.05)
    if st.button("Find Similar"):
        sim_df = find_similar(query, df, threshold=threshold, top_n=10)
        if sim_df.empty:
            st.info("No similar complaints found.")
        else:
            st.write(f"Found {len(sim_df)} similar complaint(s):")
            st.dataframe(
                sim_df[["complaint_id", "title", "department", "category", "district", "date", "status", "similarity"]],
                use_container_width=True, hide_index=True,
            )
    st.markdown("---")
    st.subheader("Text Preprocessing Demo")
    sample = st.text_input("Sample text", "Frequent power outage in Indore ward no. 5")
    st.code(preprocess_text(sample))
# ---------- Root Cause Intelligence ----------
elif choice == "Root Cause Intelligence":
    st.subheader("Root Cause Intelligence — Clustering")
    n_clusters = st.slider("Number of clusters", 2, 10, 5)
    rdf, cluster_info = cluster_root_causes(fdf, n_clusters=n_clusters)
    if not cluster_info:
        st.info("Not enough text data to cluster.")
    else:
        cols = st.columns(len(cluster_info))
        for col, (cid, info) in zip(cols, cluster_info.items()):
            with col:
                st.markdown(
                    f"""
                    <div class="metric-card">
                        <div class="metric-label">Cluster {cid}</div>
                        <div class="metric-value">{info['count']}</div>
                        <div style="font-size:12px;color:#64748b;margin-top:6px">{info['label']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        st.subheader("Complaints by Cluster")
        st.dataframe(
            rdf[["complaint_id", "title", "department", "district", "root_cluster"]]
            .sort_values("root_cluster"),
            use_container_width=True, hide_index=True,
        )

# ---------- Geo Intelligence ----------
elif choice == "Geo Intelligence":
    st.subheader("Geo Intelligence — District Patterns")
    m = compute_metrics(fdf)
    dist_df = m["by_district"].reset_index()
    dist_df.columns = ["district", "count"]
    fig = px.bar(dist_df, x="district", y="count", labels={"district": "District", "count": "Complaints"},
                 color="count", color_continuous_scale="Blues")
    fig.update_layout(height=400, margin=dict(t=10, b=10))
    st.plotly_chart(fig, use_container_width=True)
    st.subheader("Repeat Complaints by District + Category")
    rep = get_repeat_complaints(fdf)
    if not rep.empty:
        rep_summary = rep.groupby(["district", "category"]).size().reset_index(name="count").sort_values("count", ascending=False)
        st.dataframe(rep_summary, use_container_width=True, hide_index=True)
    else:
        st.info("No geographic repeat patterns detected.")

# ---------- Prevention Recommendations ----------
elif choice == "Prevention Recommendations":
    st.subheader("Prevention Recommendations")
    _, cluster_info = cluster_root_causes(fdf, n_clusters=5)
    rep = get_repeat_complaints(fdf)
    recs = generate_recommendations(cluster_info, rep)
    if not recs:
        st.info("No recommendations generated yet.")
    for r in recs:
        priority_color = {"High": "warn", "Medium": "mild", "Low": "ok"}[r["priority"]]
        st.markdown(
            f"""
            <div class="metric-card">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px">
                    <div><strong>Cluster {r['cluster']}</strong> &nbsp; <span class="badge {priority_color}">{r['priority']} Priority</span></div>
                    <div>Affected: {r['affected_complaints']}</div>
                </div>
                <div><strong>Root-cause hint:</strong> {r['root_cause_hint']}</div>
                <div><strong>Intervention:</strong> {r['intervention']}</div>
                <div style="margin-top:6px"><strong>Impact tracking:</strong> {r['impact_tracking']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("")
# ---------- Intervention Tracker ----------
elif choice == "Intervention Tracker":
    st.subheader("Intervention Tracker")
    try:
        interventions_df = load_interventions()
    except Exception as e:
        st.error(f"Unable to load interventions: {e}")
        interventions_df = pd.DataFrame(
            columns=["id", "cluster", "action", "officer", "date", "status", "target"]
        )

    with st.form("int_form"):
        c1, c2 = st.columns(2)
        with c1:
            int_cluster = st.text_input("Cluster / Area")
            int_action = st.text_area("Preventive Action Taken")
            int_officer = st.text_input("Responsible Officer")
        with c2:
            int_date = st.date_input("Date", value=date.today())
            int_status = st.selectbox("Status", ["Planned", "In Progress", "Completed", "Verified"])
            int_target = st.number_input("Target Repeat Reduction (%)", min_value=0, max_value=100, value=30)
        submitted = st.form_submit_button("Add Intervention")
        if submitted:
            try:
                insert_intervention(
                    {
                        "cluster": int_cluster,
                        "action": int_action,
                        "officer": int_officer,
                        "date": int_date.isoformat(),
                        "status": int_status,
                        "target": int_target,
                    }
                )
                st.success("Intervention recorded.")
                st.rerun()
            except Exception as e:
                st.error(f"Failed to save intervention: {e}")

    st.subheader("Logged Interventions")
    if not interventions_df.empty:
        st.dataframe(interventions_df, use_container_width=True, hide_index=True)
    else:
        st.info("No interventions logged yet.")

# ---------- About Project ----------
elif choice == "About Project":
    st.subheader("About NIVARANAI")
    st.markdown(
        """
        **Full Name:** MP Grievance Root-Cause Intelligence and Repeat-Complaint Prevention Platform  
        **Tagline:** From Repeated Complaints to Permanent Solutions.  
        **Target Context:** Madhya Pradesh, India (Public Service Management Dept., CM Helpline 181, Line Departments)

        **Problem Statement:** Ordinary grievance management classifies and resolves complaints faster, but does not stop them from recurring. NIVARANAI builds an analytics layer that detects recurring grievance patterns, identifies likely service-delivery root causes, analyses resolution quality, recommends preventive interventions, and tracks whether those actions reduce repeat complaints.

        **Proposed Solution:** A local, free-tier Streamlit application that ingests grievance records into SQLite, applies TF-IDF + cosine similarity for duplicate detection, K-Means clustering for root-cause grouping, and generates preventive intervention recommendations with impact tracking.

        **System Architecture:** Complaint Registration → SQLite → Analytics Engine → AI Similarity & Clustering → Root-Cause Intelligence → Prevention Recommendations → Intervention Tracker.

        **Technology Stack:** Python, Streamlit, Pandas, NumPy, Scikit-learn, TF-IDF, Cosine Similarity, K-Means, Plotly, SQLite.

        **AI Methodology:**
        1. Text preprocessing (Hindi-English support)
        2. TF-IDF vectorization with bigrams
        3. Cosine similarity for near-duplicate detection
        4. K-Means clustering to surface root-cause themes

        **Innovation:**
        - Repeat complaint detection (category × district)
        - Root-cause clustering
        - Resolution quality signals
        - Geographic pattern analysis
        - Preventive intervention recommendations
        - Intervention impact tracking

        **Privacy & Governance:** All data is SYNTHETIC DEMO DATA. No real citizen personal information is used. Human officers must verify root-cause findings before action. No adverse action against citizens or officers is taken automatically.

        **Expected Impact:** Fewer repeat complaints, targeted preventive action, data-backed service improvement.

        **Future Scope:** Folium map integration, SMS/email alerts, officer dashboard, ML escalation prediction, mobile intake.

        **Limitations:** Prototype only; NLP is lightweight (no GPU/paid APIs); clustering labels require officer verification.
        """
    )

st.markdown(
    '<div class="footer">NIVARANAI — Hackathon Prototype &nbsp;|&nbsp; SYNTHETIC DEMO DATA &nbsp;|&nbsp; Free-tier, local-first stack</div>',
    unsafe_allow_html=True,
)