"""AI Resume Intelligence — Streamlit app entry point.

Anthropic design system:
- Primary: #262624 (pill-shaped CTA buttons)
- Canvas: #FAF9F5 (warm off-white page background)
- Ink: #141413 (dark text)
- Body: #30302E
- Muted: #5E5D59
- Neutral-1: #E8E6DC (card backgrounds)
- Focus ring: #154C92
- Fonts: anthropicSerif (display) + anthropicSans (UI)
- Grid: 4 columns, spacing scale 4px base
"""
import PyPDF2
import streamlit as st
from resume_analyzer.matcher import analyze_match
from resume_analyzer.recommender import get_recommendations

# Anthropic design tokens
COLORS = {
    "primary": "#262624",
    "canvas": "#FAF9F5",
    "ink": "#141413",
    "body": "#30302E",
    "muted": "#5E5D59",
    "neutral_1": "#E8E6DC",
    "focus_ring": "#154C92",
}

FONT = {
    "display": "anthropicSerif",
    "ui": "anthropicSans",
}

STYCSS = f"""
/* Anthropic-inspired styling */
:root {{
    --primary: {COLORS["primary"]};
    --canvas: {COLORS["canvas"]};
    --ink: {COLORS["ink"]};
    --body: {COLORS["body"]};
    --muted: {COLORS["muted"]};
    --neutral-1: {COLORS["neutral_1"]};
    --focus-ring: {COLORS["focus_ring"]};
}}

.stApp {{
    background: var(--canvas);
    color: var(--body);
}}

.stTitle {{
    font-family: {FONT["display"]};
    font-size: 48px;
    font-weight: 350;
    line-height: 1.16;
    letter-spacing: 9.6px;
    text-transform: uppercase;
    color: var(--ink);
    margin-bottom: 4px;
}}

.stHeader {{
    font-family: {FONT["ui"]};
    font-size: 21px;
    font-weight: 700;
    line-height: 1.25;
    color: var(--ink);
}}

.stTextInput > label,
.stTextArea > label {{
    font-family: {FONT["ui"]};
    font-size: 16px;
    font-weight: 400;
    color: var(--body);
}}

.stFileUploader {{
    background: var(--neutral-1);
    border-radius: 16px;
    padding: 24px;
    margin: 16px 0;
}}

.stButton > button {{
    font-family: {FONT["ui"]};
    font-size: 13px;
    font-weight: 400;
    line-height: 1.54;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    width: 100%;
    height: 28px;
    padding: 8px 20px 8px 24px;
    border-radius: 9999px;
    border: 1px solid {COLORS["hairline"] if False else "var(--hairline)"};
    background: var(--primary);
    color: #FFFFFF;
    margin: 8px 0;
    transition: opacity 0.2s;
}}

.stButton > button:hover {{
    opacity: 0.6;
}}

.stButton > button:focus:focus-visible {{
    outline: 2px solid var(--focus-ring);
    outline-offset: 2px;
}}

.stMetric {{
    background: var(--neutral-1);
    border-radius: 16px;
    padding: 16px;
}}

.stProgress > div > div {{
    background: var(--primary);
}}

.stSuccess {{
    background: var(--neutral-1);
    border-radius: 16px;
    padding: 16px;
    margin: 16px 0;
}}

.stWarning {{
    background: var(--neutral-1);
    border-radius: 16px;
    padding: 16px;
    margin: 16px 0;
}}

.stExpanderHeader {{
    font-family: {FONT["ui"]};
    font-size: 16px;
    font-weight: 500;
    color: var(--ink);
}}

.stSidebar {{
    background: var(--canvas);
    padding: 24px;
}}

.stSidebar > h1,
.stSidebar > h2,
.stSidebar > h3 {{
    color: var(--ink);
    margin-top: 0;
    margin-bottom: 24px;
}}

.stTextArea > div > div {{
    border-radius: 8px;
    border: 1px solid var(--hairline);
    background: var(--canvas);
}}

.stSelectbox > div > div {{
    border-radius: 8px;
}}
"""

st.set_page_config(
    page_title="AI Resume Intelligence",
    page_icon="📄",
    layout="centered",
)

st.markdown(STYCSS, unsafe_allow_html=True)

st.title("AI Resume Intelligence")

with st.sidebar:
    st.header("Inputs")
    st.markdown("### Upload or paste your resume below")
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

    if not resume_text:
        resume_text = st.text_area(
            "Or paste your resume text",
            height=150,
            placeholder="Paste your resume content here...",
        )

    st.markdown("### Job Description")
    job_description = st.text_area(
        "Job Description",
        height=200,
        placeholder="Paste the job description here...",
    )
    # Run analysis automatically when both inputs are present
    if resume_text.strip() and job_description.strip():
        match_score, matched_skills = analyze_match(resume_text, job_description)
        missing_skills, tips, readiness = get_recommendations(
            resume_text, job_description, match_score, matched_skills
        )

        col1, col2 = st.columns(2)
        with col1:
            st.metric(label="Match Score", value=f"{match_score:.1f}%")
        with col2:
            st.metric(label="Job Readiness", value=f"{readiness}%")

        st.progress(min(max(match_score / 100.0, 0.0), 1.0))

        if missing_skills:
            st.warning("Skills to highlight or learn:")
            for skill in missing_skills:
                st.markdown(f"- **{skill}**")

        st.markdown("#### Resume Improvements")
        for i, tip in enumerate(tips, 1):
            st.markdown(f"{i}. {tip}")

        with st.expander("Matched Keywords", expanded=True):
            if matched_skills:
                st.write(", ".join(matched_skills))
            else:
                st.info("No strong keyword matches found.")