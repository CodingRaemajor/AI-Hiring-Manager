import streamlit as st
from services.db_service import load_json, save_json
from services.resume_parser import extract_resume_text
from services.email_service import send_confirmation_email
from utils.file_handler import save_uploaded_file
from utils.validators import is_valid_email, is_valid_phone
from utils.helpers import generate_id, current_timestamp

JOBS_FILE = "data/jobs.json"
APPLICANTS_FILE = "data/applicants.json"

st.set_page_config(
    page_title="AI Hiring Manager",
    page_icon="📄",
    layout="wide"
)

# -------------------- STYLES --------------------
st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1100px;
}

.hero-card {
    background: linear-gradient(135deg, #0f172a, #111827);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 22px;
    padding: 28px;
    margin-bottom: 22px;
    box-shadow: 0 10px 28px rgba(0,0,0,0.18);
}

.section-card {
    background: #111827;
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 20px;
    padding: 24px;
    box-shadow: 0 8px 24px rgba(0,0,0,0.16);
}

.job-card {
    background: #0f172a;
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 18px;
    padding: 18px;
    margin-bottom: 16px;
}

.info-pill {
    display: inline-block;
    padding: 6px 12px;
    border-radius: 999px;
    background: rgba(59,130,246,0.15);
    border: 1px solid rgba(59,130,246,0.3);
    color: #bfdbfe;
    font-size: 0.85rem;
    margin-right: 8px;
    margin-bottom: 8px;
}

.small-muted {
    color: #9ca3af;
    font-size: 0.95rem;
}

.success-card {
    background: linear-gradient(135deg, #052e16, #064e3b);
    border: 1px solid rgba(16,185,129,0.35);
    border-radius: 18px;
    padding: 18px;
    margin-top: 16px;
}

div[data-testid="stFileUploader"] {
    border-radius: 14px;
}

.stButton > button {
    border-radius: 12px;
    font-weight: 600;
    padding-top: 0.6rem;
    padding-bottom: 0.6rem;
}
</style>
""", unsafe_allow_html=True)

# -------------------- SESSION --------------------
if "application_submitted" not in st.session_state:
    st.session_state.application_submitted = False

if "submitted_candidate_name" not in st.session_state:
    st.session_state.submitted_candidate_name = ""

if "submitted_job_title" not in st.session_state:
    st.session_state.submitted_job_title = ""

# -------------------- LOAD DATA --------------------
jobs = load_json(JOBS_FILE)

# -------------------- HERO --------------------
st.markdown("""
<div class="hero-card">
    <h1 style="margin-bottom:8px;">AI Hiring Manager</h1>
    <p class="small-muted" style="margin-bottom:16px;">
        Apply for an open position by selecting a job, filling in your details, and uploading your resume.
    </p>
    <span class="info-pill">Simple Application Flow</span>
    <span class="info-pill">Resume Upload</span>
    <span class="info-pill">Confirmation Email</span>
</div>
""", unsafe_allow_html=True)

# -------------------- NO JOBS --------------------
if not jobs:
    st.warning("No job postings are available right now.")
    st.stop()

# -------------------- MAIN LAYOUT --------------------
left_col, right_col = st.columns([1.1, 1], gap="large")

with left_col:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Open Positions")

    job_titles = [job["title"] for job in jobs]
    selected_title = st.selectbox("Select Job Position", job_titles)
    selected_job = next(job for job in jobs if job["title"] == selected_title)

    st.markdown(f"""
    <div class="job-card">
        <h3 style="margin-top:0;">{selected_job['title']}</h3>
        <div class="small-muted" style="margin-bottom:12px;">
            Review the role details before submitting your application.
        </div>
        <div class="info-pill">Threshold: {selected_job.get('threshold', 70)}</div>
        <div class="info-pill">Job ID Available</div>
        <hr style="border: none; border-top: 1px solid rgba(255,255,255,0.08); margin: 14px 0;">
        <p style="white-space: pre-wrap; line-height:1.65;">{selected_job['description']}</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

with right_col:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Application Form")
    st.caption(f"You are applying for: {selected_job['title']}")

    with st.form("application_form", clear_on_submit=True):
        name = st.text_input("Full Name", placeholder="Enter your full name")
        email = st.text_input("Email", placeholder="Enter your email address")
        phone = st.text_input("Phone", placeholder="Enter your phone number")
        uploaded_file = st.file_uploader(
            "Upload Resume",
            type=["pdf", "docx"],
            help="Accepted formats: PDF, DOCX"
        )

        submitted = st.form_submit_button("Apply Now", use_container_width=True)

        if submitted:
            if not name.strip() or not email.strip() or not phone.strip() or not uploaded_file:
                st.error("Please fill in all fields and upload your resume.")
            elif not is_valid_email(email.strip()):
                st.error("Invalid email address.")
            elif not is_valid_phone(phone.strip()):
                st.error("Invalid phone number.")
            else:
                file_path = save_uploaded_file(uploaded_file)
                resume_text = extract_resume_text(file_path)

                if not resume_text or not resume_text.strip():
                    st.error("Resume text could not be extracted. Please upload a clearer PDF or DOCX file.")
                else:
                    applicants = load_json(APPLICANTS_FILE)

                    applicants.append({
                        "id": generate_id(),
                        "job_id": selected_job["id"],
                        "job_title": selected_job["title"],
                        "name": name.strip(),
                        "email": email.strip(),
                        "phone": phone.strip(),
                        "resume_file": file_path,
                        "resume_text": resume_text,
                        "applied_at": current_timestamp(),
                        "status": "Applied"
                    })

                    save_json(APPLICANTS_FILE, applicants)

                    email_sent = send_confirmation_email(
                        email.strip(),
                        name.strip(),
                        selected_job["title"]
                    )

                    st.session_state.application_submitted = True
                    st.session_state.submitted_candidate_name = name.strip()
                    st.session_state.submitted_job_title = selected_job["title"]
                    st.session_state.email_sent = email_sent
                    st.rerun()

    if st.session_state.application_submitted:
        email_status = "A confirmation email has been sent." if st.session_state.get("email_sent") else "Your application was saved, but the confirmation email could not be sent."

        st.markdown(f"""
        <div class="success-card">
            <h3 style="margin-top:0;">Application Submitted</h3>
            <p style="margin-bottom:8px;">
                Thank you, <strong>{st.session_state.submitted_candidate_name}</strong>.
            </p>
            <p style="margin-bottom:8px;">
                Your application for <strong>{st.session_state.submitted_job_title}</strong> has been received successfully.
            </p>
            <p style="margin-bottom:0;">{email_status}</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Submit Another Application"):
            st.session_state.application_submitted = False
            st.session_state.submitted_candidate_name = ""
            st.session_state.submitted_job_title = ""
            st.session_state.email_sent = False
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)