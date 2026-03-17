import os
import streamlit as st
import pandas as pd
from dotenv import load_dotenv

from services.db_service import load_json, save_json
from services.scoring_service import score_resume
from utils.helpers import generate_id, current_timestamp

load_dotenv()

JOBS_FILE = "data/jobs.json"
APPLICANTS_FILE = "data/applicants.json"
SCORES_FILE = "data/scores.json"

st.set_page_config(
    page_title="Admin Dashboard",
    page_icon="🧠",
    layout="wide",
)

# -------------------- STYLES --------------------
st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1200px;
}

h1, h2, h3 {
    letter-spacing: -0.5px;
}

.section-card {
    background: #111827;
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 18px;
    padding: 22px 22px 18px 22px;
    margin-bottom: 18px;
    box-shadow: 0 8px 24px rgba(0,0,0,0.18);
}

.metric-card {
    background: linear-gradient(135deg, #111827, #0f172a);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 18px;
    text-align: center;
}

.metric-label {
    font-size: 0.95rem;
    color: #9ca3af;
    margin-bottom: 4px;
}

.metric-value {
    font-size: 1.7rem;
    font-weight: 700;
    color: white;
}

.candidate-card {
    background: #0f172a;
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 16px;
    margin-bottom: 12px;
}

.top-pick {
    background: linear-gradient(135deg, #052e16, #064e3b);
    border: 1px solid rgba(16,185,129,0.35);
    border-radius: 18px;
    padding: 20px;
    margin-top: 8px;
}

.small-muted {
    color: #9ca3af;
    font-size: 0.9rem;
}

div[data-testid="stDataFrame"] {
    border-radius: 14px;
    overflow: hidden;
    border: 1px solid rgba(255,255,255,0.08);
}
</style>
""", unsafe_allow_html=True)

# -------------------- SESSION --------------------
if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False

# -------------------- HELPERS --------------------
def render_metric(label, value):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)

def normalize_score_records(job_scores):
    rows = []
    for s in job_scores:
        rows.append({
            "Name": s.get("name", ""),
            "Email": s.get("email", ""),
            "Score": float(s.get("score", 0)),
            "Shortlisted": "Yes" if s.get("shortlisted") else "No",
            "Evaluated At": s.get("evaluated_at", "")
        })
    return rows

# -------------------- HEADER --------------------
st.title("🧠 Admin Dashboard")
st.caption("Manage job postings, review applicants, and run AI shortlisting.")

# -------------------- LOGIN --------------------
if not st.session_state.admin_logged_in:
    with st.container():
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("Admin Login")

        col1, col2 = st.columns(2)
        with col1:
            username = st.text_input("Username")
        with col2:
            password = st.text_input("Password", type="password")

        login_btn = st.button("Login", use_container_width=False)

        if login_btn:
            if username == os.getenv("ADMIN_USERNAME") and password == os.getenv("ADMIN_PASSWORD"):
                st.session_state.admin_logged_in = True
                st.success("Login successful")
                st.rerun()
            else:
                st.error("Invalid username or password")

        st.markdown('</div>', unsafe_allow_html=True)

    st.stop()

# -------------------- LOGOUT --------------------
top_right_col1, top_right_col2 = st.columns([6, 1])
with top_right_col2:
    if st.button("Logout"):
        st.session_state.admin_logged_in = False
        st.rerun()

# -------------------- LOAD DATA --------------------
jobs = load_json(JOBS_FILE)
applicants = load_json(APPLICANTS_FILE)
scores = load_json(SCORES_FILE)

# -------------------- OVERVIEW --------------------
st.markdown("### Overview")
m1, m2, m3 = st.columns(3)
with m1:
    render_metric("Total Jobs", len(jobs))
with m2:
    render_metric("Total Applicants", len(applicants))
with m3:
    total_shortlisted = len([s for s in scores if s.get("shortlisted")])
    render_metric("Total Shortlisted", total_shortlisted)

st.markdown("<br>", unsafe_allow_html=True)

# -------------------- JOB CREATION + REVIEW LAYOUT --------------------
left_col, right_col = st.columns([1, 1.2], gap="large")

# -------------------- CREATE JOB --------------------
with left_col:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Create Job Posting")

    job_title = st.text_input("Job Title", placeholder="e.g. Python Developer")
    job_description = st.text_area(
        "Job Description",
        placeholder="Paste the full job description here...",
        height=180
    )
    threshold = st.slider("Shortlist Threshold", 0, 100, 70)

    if st.button("Create Job", use_container_width=True):
        if not job_title.strip() or not job_description.strip():
            st.error("Please enter both job title and job description.")
        else:
            jobs.append({
                "id": generate_id(),
                "title": job_title.strip(),
                "description": job_description.strip(),
                "threshold": int(threshold),
                "created_at": current_timestamp()
            })
            save_json(JOBS_FILE, jobs)
            st.success("Job created successfully.")
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

# -------------------- APPLICANTS / SHORTLIST --------------------
with right_col:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Applicants by Job")

    if not jobs:
        st.info("No jobs created yet.")
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        selected_job_title = st.selectbox(
            "Select Job",
            [job["title"] for job in jobs]
        )
        selected_job = next(job for job in jobs if job["title"] == selected_job_title)
        matching_applicants = [a for a in applicants if a["job_id"] == selected_job["id"]]

        c1, c2, c3 = st.columns(3)
        with c1:
            render_metric("Applicants", len(matching_applicants))
        with c2:
            render_metric("Threshold", selected_job.get("threshold", 70))
        with c3:
            existing_job_scores = [s for s in scores if s["job_id"] == selected_job["id"]]
            render_metric("Shortlisted", len([s for s in existing_job_scores if s.get("shortlisted")]))

        st.markdown("<br>", unsafe_allow_html=True)

        if st.button("Run AI Shortlisting", use_container_width=True):
            if not matching_applicants:
                st.warning("No applicants found for this job.")
            else:
                new_scores = []
                for applicant in matching_applicants:
                    resume_text = applicant.get("resume_text", "") or ""
                    score = score_resume(selected_job["description"], resume_text)

                    new_scores.append({
                        "applicant_id": applicant["id"],
                        "job_id": selected_job["id"],
                        "name": applicant["name"],
                        "email": applicant["email"],
                        "score": float(score),
                        "shortlisted": bool(float(score) >= float(selected_job["threshold"])),
                        "evaluated_at": current_timestamp()
                    })

                # remove old scores for this job, keep others
                scores = [s for s in scores if s["job_id"] != selected_job["id"]]
                scores.extend(sorted(new_scores, key=lambda x: x["score"], reverse=True))
                save_json(SCORES_FILE, scores)
                st.success("AI ranking completed.")
                st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

# -------------------- RESULTS --------------------
if jobs:
    selected_job_title = st.selectbox(
        "Review Results For",
        [job["title"] for job in jobs],
        key="review_job"
    )
    selected_job = next(job for job in jobs if job["title"] == selected_job_title)
    job_scores = [s for s in load_json(SCORES_FILE) if s["job_id"] == selected_job["id"]]
    job_scores = sorted(job_scores, key=lambda x: x["score"], reverse=True)

    st.markdown("### Ranked Candidates")
    if job_scores:
        df = pd.DataFrame(normalize_score_records(job_scores))
        st.dataframe(df, use_container_width=True, hide_index=True)

        shortlisted = [s for s in job_scores if s.get("shortlisted")]

        st.markdown("### Shortlisted Candidates")
        if shortlisted:
            for s in shortlisted:
                st.markdown(f"""
                <div class="candidate-card">
                    <h4 style="margin:0;">{s['name']}</h4>
                    <div class="small-muted">{s['email']}</div>
                    <div style="margin-top:10px;"><strong>Score:</strong> {float(s['score']):.2f}</div>
                    <div><strong>Status:</strong> Shortlisted</div>
                    <div><strong>Evaluated:</strong> {s['evaluated_at']}</div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No candidates met the shortlist threshold yet.")

        st.markdown("### Top Recommended Candidate")
        top_candidate = job_scores[0]

        st.markdown(f"""
        <div class="top-pick">
            <h3 style="margin-top:0;">🏆 {top_candidate['name']}</h3>
            <p style="margin-bottom:6px;"><strong>Email:</strong> {top_candidate['email']}</p>
            <p style="margin-bottom:6px;"><strong>AI Score:</strong> {float(top_candidate['score']):.2f}</p>
            <p style="margin-bottom:6px;"><strong>Shortlisted:</strong> {"Yes" if top_candidate['shortlisted'] else "No"}</p>
            <p style="margin-bottom:0;"><strong>Evaluated At:</strong> {top_candidate['evaluated_at']}</p>
        </div>
        """, unsafe_allow_html=True)

    else:
        st.info("No scoring results yet. Run AI shortlisting for a job first.")