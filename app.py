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

# Anthropic Official Typography Pairing (Newsreader Serif for Headings + Inter for UI/Body)
STYCSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Newsreader:ital,opsz,wght@0,6..72,300;0,6..72,400;0,6..72,500;1,6..72,300&display=swap');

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

/* Global Font Application matching Anthropic's editorial design system */
.stApp, p, span, div, label, input, button, .stMarkdown {
    font-family: 'Inter', -apple-system, sans-serif !important;
    color: var(--body);
}

h1, h2, h3, h4, h5, h6, .main-title {
    font-family: 'Newsreader', Georgia, serif !important;
    color: var(--ink) !important;
    font-weight: 400 !important;
}

.stApp {
    background: var(--canvas);
}

.main-title {
    font-size: 46px !important;
    letter-spacing: -0.5px;
    margin-bottom: 2px;
    line-height: 1.15;
}

.subtitle {
    font-family: 'Inter', sans-serif !important;
    font-size: 15px;
    color: var(--muted);
    margin-bottom: 28px;
}

.card {
    background: var(--neutral-2);
    border: 1px solid var(--neutral-1);
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 16px;
}

.metric-card {
    background: var(--neutral-2);
    border: 1px solid var(--neutral-1);
    border-radius: 12px;
    padding: 16px;
    text-align: center;
}

.metric-value {
    font-family: 'Newsreader', Georgia, serif !important;
    font-size: 32px !important;
    font-weight: 500;
    color: var(--ink);
}

.metric-label {
    font-size: 13px;
    color: var(--muted);
    margin-top: 4px;
}

.pill-matched {
    background-color: #E8F5E9;
    color: #2E7D32;
    padding: 4px 10px;
    border-radius: 9999px;
    font-size: 12px;
    font-weight: 500;
    display: inline-block;
    margin: 3px;
    border: 1px solid #C8E6C9;
}

.pill-missing {
    background-color: #FFEBEE;
    color: #C62828;
    padding: 4px 10px;
    border-radius: 9999px;
    font-size: 12px;
    font-weight: 500;
    display: inline-block;
    margin: 3px;
    border: 1px solid #FFCDD2;
}

.stTextArea textarea {
    border-radius: 8px !important;
    border: 1px solid var(--neutral-1) !important;
    background-color: #FFFFFF !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 13px !important;
}

.stFileUploader {
    background: var(--neutral-2);
    border: 1px dashed var(--neutral-1);
    border-radius: 12px;
    padding: 16px;
}
</style>
"""

st.markdown(STYCSS, unsafe_allow_html=True)

# Header Section
st.markdown('<div class="main-title">AI Resume Intelligence</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Match candidate resumes against job descriptions, uncover skill gaps, and get actionable improvement recommendations.</div>', unsafe_allow_html=True)

# Main Layout: Exactly 2 Equal Columns (Left: Inputs, Right: Results)
col_input, col_results = st.columns(2, gap="large")

with col_input:
    st.markdown("### 📥 Input Panel")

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

    if not resume_text and "resume_text" in st.session_state:
        resume_text = st.session_state["resume_text"]

    resume_input = st.text_area(
        "Resume Text",
        value=resume_text,
        height=180,
        placeholder="Paste resume content here...",
    )

    default_jd = st.session_state.get("jd_text", "")
    jd_input = st.text_area(
        "Job Description",
        value=default_jd,
        height=180,
        placeholder="Paste job description here...",
    )

with col_results:
    st.markdown("### 📊 Analysis Dashboard")

    if resume_input.strip() and jd_input.strip():
        with st.spinner("Analyzing resume and computing match..."):
            time.sleep(0.3)
            match_score, matched_skills = analyze_match(resume_input, jd_input)
            missing_skills, tips, readiness = get_recommendations(
                resume_input, jd_input, match_score, matched_skills
            )

        # Balanced Metric Cards Row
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

        # Keyword Alignment Card
        st.markdown("### 🔍 Keyword Alignment")
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("<strong>Matched Skills:</strong>", unsafe_allow_html=True)
        if matched_skills:
            for skill in matched_skills[:8]:
                st.markdown(f'<span class="pill-matched">✓ {skill}</span>', unsafe_allow_html=True)
        else:
            st.info("No strong keyword matches found.")

        st.markdown("<br><strong>Missing Skills / Gaps:</strong>", unsafe_allow_html=True)
        if missing_skills:
            for skill in missing_skills[:5]:
                st.markdown(f'<span class="pill-missing">✗ {skill}</span>', unsafe_allow_html=True)
        else:
            st.success("No major skill gaps detected!")
        st.markdown('</div>', unsafe_allow_html=True)

        # Recommendations Card
        st.markdown("### 💡 Actionable Improvements")
        st.markdown('<div class="card">', unsafe_allow_html=True)
        for i, tip in enumerate(tips[:3], 1):
            st.markdown(f"**{i}.** {tip}")
        st.markdown('</div>', unsafe_allow_html=True)

    else:
        st.markdown("""
            <div class="card" style="text-align: center; padding: 75px 20px; color: #5E5D59;">
                <h3 style="margin-bottom: 8px;">Awaiting Inputs</h3>
                <p style="font-size: 14px; margin: 0;">Upload or paste your resume and job description on the left to instantly generate your analysis dashboard.</p>
            </div>
        """, unsafe_allow_html=True)
