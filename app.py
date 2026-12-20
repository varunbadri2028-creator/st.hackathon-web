"""AI Resume Intelligence — Streamlit app entry point."""

import PyPDF2
import streamlit as st
from resume_analyzer.matcher import analyze_match
from resume_analyzer.recommender import get_recommendations

st.set_page_config(
    page_title="AI Resume Intelligence",
    page_icon="📄",
    layout="centered",
)

st.title("AI Resume Intelligence")

with st.sidebar:
    st.header("Inputs")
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

        st.success("Resume Improvements")
        for i, tip in enumerate(tips, 1):
            st.markdown(f"{i}. {tip}")

        with st.expander("Matched Keywords", expanded=True):
            if matched_skills:
                st.write(", ".join(matched_skills))
            else:
                st.info("No strong keyword matches found.")
