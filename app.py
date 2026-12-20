"""AI Resume Intelligence — Clean Minimal SaaS Dashboard Entry Point."""

import time
import PyPDF2
import streamlit as st
from resume_analyzer.matcher import analyze_match
from resume_analyzer.recommender import get_recommendations

# Page Config
st.set_page_config(
    page_title="AI Resume Intelligence",
    page_icon="📄",
    layout="wide",
)

# Anthropic-inspired Clean Minimal SaaS Styling
STYCSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600;700&display=swap');

:root {
    --primary: #262624;
    --canvas: #FAF9F5;
    --ink: #141413;
    --body: #30302E;
    --muted: #5E5D59;
    --neutral-1: #E8E6DC;
    --neutral-2: #F5F4ED;
    --focus-ring: #154C92;
    --success: #2E7D32;
    --warning: #ED6C02;
    --error: #D9453F;
}

.stApp {
    background: var(--canvas);
    color: var(--body);
    font-family: 'Inter', sans-serif;
}

h1, h2, h3 {
    font-family: 'Inter', sans-serif;
    color: var(--ink);
}

.main-title {
    font-size: 36px;
    font-weight: 700;
    letter-spacing: -0.5px;
    color: var(--ink);
    margin-bottom: 4px;
}

.subtitle {
    font-size: 16px;
    color: var(--muted);
    margin-bottom: 32px;
}

.card {
    background: var(--neutral-2);
    border: 1px solid var(--neutral-1);
    border-radius: 12px;
    padding: 24px;
    margin-bottom: 20px;
}

.metric-card {
    background: var(--neutral-2);
    border: 1px solid var(--neutral-1);
    border-radius: 12px;
    padding: 20px;
    text-align: center;
}

.metric-value {
    font-size: 32px;
    font-weight: 700;
    color: var(--ink);
}

.metric-label {
    font-size: 14px;
    color: var(--muted);
    margin-top: 4px;
}

.pill-matched {
    background-color: #E8F5E9;
    color: #2E7D32;
    padding: 6px 12px;
    border-radius: 9999px;
    font-size: 13px;
    font-weight: 500;
    display: inline-block;
    margin: 4px;
    border: 1px solid #C8E6C9;
}

.pill-missing {
    background-color: #FFEBEE;
    color: #C62828;
    padding: 6px 12px;
    border-radius: 9999px;
    font-size: 13px;
    font-weight: 500;
    display: inline-block;
    margin: 4px;
    border: 1px solid #FFCDD2;
}

.stButton > button {
    background-color: var(--primary);
    color: #FFFFFF;
    border-radius: 9999px;
    padding: 8px 24px;
    font-weight: 500;
    border: none;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    opacity: 0.85;
    background-color: var(--primary);
    color: #FFFFFF;
}
</style>
"""

st.markdown(STYCSS, unsafe_allow_html=True)

# Header Section
st.markdown('<div class="main-title">AI Resume Intelligence</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Match candidate resumes against job descriptions, uncover skill gaps, and get actionable improvement recommendations instantly.</div>', unsafe_allow_html=True)

# Sample Data Presets
SAMPLE_RESUME = """Jane Doe
Software Engineer
jane.doe@email.com | github.com/jdoe

EXPERIENCE
Software Engineer • TechCorp Labs • 2022-Present
- Developed and maintained Python/Django web applications serving 10K+ daily users
- Optimized database queries and implemented caching with Redis, reducing API response time by 40%
- Built RESTful APIs using Django REST Framework; integrated with AWS S3 for media storage
- Deployed applications to AWS using Docker and Kubernetes

EDUCATION
BS Computer Science, UC Berkeley • 2018-2022"""

SAMPLE_JD = """Senior Software Engineer • AI-First Startup
Looking for a full-stack engineer to help ship our AI recruitment platform.

REQUIRED SKILLS
- Python, Django REST Framework
- AWS (EC2, S3) and Docker
- PostgreSQL, Redis
- Experience with machine learning model deployment

PREFERRED
- React experience
- Kubernetes + Helm
- CI/CD pipeline experience"""

# Main Layout: 2 Columns (Inputs vs Results)
col_input, col_results = st.columns([1, 1], gap="large")

with col_input:
    st.markdown("### 📥 Input Panel")

    # Sample Data Button
    if st.button("⚡ Load Sample Demo Data"):
        st.session_state["resume_text"] = SAMPLE_RESUME
        st.session_state["jd_text"] = SAMPLE_JD
        st.rerun()

    uploaded_file = st.file_uploader(
        "Upload Resume (PDF or TXT)",
        type=["pdf", "txt"],
    )

    resume_text = ""
    if uploaded_file is not None:
        if uploaded_file.type == "application/pdf":
            pdf_reader = PyPDF2.PdfReader(uploaded_file)
            for page in pdf_reader.pages:
                resume_text += page.extract_text() or ""
        else:
            resume_text = uploaded_file.read().decode("utf-8", errors="ignore")

    # Fallback to session state or text area
    if not resume_text and "resume_text" in st.session_state:
        resume_text = st.session_state["resume_text"]

    resume_input = st.text_area(
        "Resume Text",
        value=resume_text,
        height=220,
        placeholder="Upload a file or paste resume content here...",
    )

    default_jd = st.session_state.get("jd_text", "")
    jd_input = st.text_area(
        "Job Description",
        value=default_jd,
        height=220,
        placeholder="Paste the target job description here...",
    )

with col_results:
    st.markdown("### 📊 Analysis Dashboard")

    if resume_input.strip() and jd_input.strip():
        with st.spinner("Analyzing resume and computing match..."):
            time.sleep(0.4) # smooth transition
            match_score, matched_skills = analyze_match(resume_input, jd_input)
            missing_skills, tips, readiness = get_recommendations(
                resume_input, jd_input, match_score, matched_skills
            )

        # Metric Cards Row
        m1, m2 = st.columns(2)
        with m1:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value">{match_score:.1f}%</div>
                    <div class="metric-label">Match Score</div>
                </div>
            """, unsafe_allow_html=True)
        with m2:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value">{readiness}%</div>
                    <div class="metric-label">Job Readiness</div>
                </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("**Match Progress**")
        st.progress(min(max(match_score / 100.0, 0.0), 1.0))

        # Keyword Pills Card
        st.markdown("### 🔍 Keyword Alignment")
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("**Matched Skills / Keywords:**")
        if matched_skills:
            for skill in matched_skills[:10]:
                st.markdown(f'<span class="pill-matched">✓ {skill}</span>', unsafe_allow_html=True)
        else:
            st.info("No strong keyword matches found.")

        st.markdown("<br><strong>Missing / Gaps to Highlight:</strong>", unsafe_allow_html=True)
        if missing_skills:
            for skill in missing_skills[:6]:
                st.markdown(f'<span class="pill-missing">✗ {skill}</span>', unsafe_allow_html=True)
        else:
            st.success("No major skill gaps detected!")
        st.markdown('</div>', unsafe_allow_html=True)

        # Recommendations Card
        st.markdown("### 💡 Actionable Improvements")
        st.markdown('<div class="card">', unsafe_allow_html=True)
        for i, tip in enumerate(tips, 1):
            st.markdown(f"**{i}.** {tip}")
        st.markdown('</div>', unsafe_allow_html=True)

    else:
        st.markdown("""
            <div class="card" style="text-align: center; padding: 60px 20px; color: #5E5D59;">
                <h3>Ready to Analyze</h3>
                <p>Upload a resume and enter a job description on the left, or click <b>"Load Sample Demo Data"</b> to see the dashboard in action.</p>
            </div>
        """, unsafe_allow_html=True)
