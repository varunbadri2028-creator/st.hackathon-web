"""AI Resume Intelligence — iOS-Inspired Streamlit Entry Point."""

import time
import PyPDF2
import streamlit as st

from resume_analyzer.job_fetcher import fetch_real_jobs
from resume_analyzer.matcher import analyze_match, extract_skills
from resume_analyzer.pdf_export import render_resume_html, render_resume_pdf
from resume_analyzer.recommender import get_recommendations
from resume_analyzer.state_store import default_state
from resume_analyzer.ui_components import (
    compute_category_scores,
    get_ios_css,
    render_before_after_chart,
    render_category_bar_chart,
    render_coverage_ring,
    render_gauge_card,
    render_nav_html,
    render_score_bar_graph,
    render_skill_distribution_bar,
)
from resume_analyzer.version_builder import (
    compute_jd_skill_coverage,
    generate_v1_bundle,
    generate_v2_bundle,
    merge_skill_lists,
)

# Start fresh from the beginning on every page refresh (session-only state)
if "two_version_state" not in st.session_state:
    st.session_state["two_version_state"] = default_state()

state = st.session_state["two_version_state"]

st.set_page_config(
    page_title="AI Resume Intelligence",
    page_icon="📄",
    layout="wide",
)

# Top Navigation + Subtle Light/Dark Mode Toggle
nav_col, toggle_col = st.columns([6, 1], vertical_alignment="center")
with toggle_col:
    dark_mode = st.toggle("🌙 Dark", value=False, key="ios_dark_mode")

st.markdown(get_ios_css(dark_mode=dark_mode), unsafe_allow_html=True)

with nav_col:
    st.markdown(
        render_nav_html(
            has_v1=bool(state.get("resume_v1")),
            has_v2=bool(state.get("resume_v2")),
            has_jobs=bool(state.get("past_jobs") or state.get("new_jobs")),
        ),
        unsafe_allow_html=True,
    )

# Header Section
st.markdown('<div id="analyzer"></div><div class="main-title">AI Resume Intelligence</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Match your resume against job descriptions, track skill gaps live, '
    'and build tailored v1 &amp; v2 resumes with real job recommendations.</div>',
    unsafe_allow_html=True,
)

# Main Layout: 2 Equal Bento Columns (Left: Inputs, Right: Live Analysis)
col_input, col_results = st.columns(2, gap="large")

with col_input:
    st.markdown("### 📥 Input Panel")

    uploaded_file = st.file_uploader(
        "Upload Resume (PDF or TXT)",
        type=["pdf", "txt"],
    )

    if uploaded_file is not None:
        extracted = ""
        if uploaded_file.type == "application/pdf":
            pdf_reader = PyPDF2.PdfReader(uploaded_file)
            for page in pdf_reader.pages:
                extracted += page.extract_text() or ""
        else:
            extracted = uploaded_file.read().decode("utf-8", errors="ignore")
        if extracted.strip() and st.session_state.get("_last_uploaded_name") != uploaded_file.name:
            st.session_state["resume_textarea"] = extracted
            st.session_state["_last_uploaded_name"] = uploaded_file.name

    resume_input = st.text_area(
        "Resume Text",
        height=180,
        placeholder="Paste resume content here or upload a PDF/TXT above...",
        key="resume_textarea",
    )

    jd_input = st.text_area(
        "Job Description",
        height=180,
        placeholder="Paste job description here...",
        key="jd_textarea",
    )

with col_results:
    st.markdown("### 📊 Analysis Dashboard")

    if resume_input.strip() and jd_input.strip():
        with st.spinner("Analyzing resume and computing match..."):
            time.sleep(0.15)
            match_score, matched_skills = analyze_match(resume_input, jd_input)
            missing_skills, tips, readiness = get_recommendations(
                resume_input, jd_input, match_score, matched_skills
            )

        # Animated iOS Health-Style Radial Gauge Graphs
        m1, m2 = st.columns(2)
        with m1:
            match_sub = (
                "Strong Fit"
                if match_score >= 75
                else ("Partial Fit" if match_score >= 45 else "Needs Work")
            )
            st.markdown(
                render_gauge_card("Match Score", match_score, match_sub, dark_mode=dark_mode),
                unsafe_allow_html=True,
            )
        with m2:
            ready_sub = (
                "Ready"
                if readiness >= 75
                else ("Almost" if readiness >= 45 else "Upskill")
            )
            st.markdown(
                render_gauge_card("Job Readiness", readiness, ready_sub, dark_mode=dark_mode),
                unsafe_allow_html=True,
            )

        # Horizontal Rounded Bar Comparison Graph
        st.markdown(
            render_score_bar_graph(match_score, readiness, dark_mode=dark_mode),
            unsafe_allow_html=True,
        )

        # Graph 2: Skill Distribution Segmented Bar (Matched | Learned | Gaps)
        _jd_c = extract_skills(jd_input)
        _res_c = set(extract_skills(resume_input))
        _matched_c = [s for s in _jd_c if s in _res_c] if _jd_c else matched_skills
        _learned_live = [s.lower() for s in state.get("learned_skills", [])]
        _remaining_gaps = [s for s in missing_skills if s.lower() not in set(_learned_live)]
        st.markdown(
            render_skill_distribution_bar(
                matched_count=len(_matched_c),
                learned_count=len([s for s in _learned_live if s in {m.lower() for m in missing_skills}]),
                gap_count=len(_remaining_gaps),
                dark_mode=dark_mode,
            ),
            unsafe_allow_html=True,
        )

        # Graph 3: Category Match Horizontal Bar Chart
        _cat_scores = compute_category_scores(
            resume_text=resume_input,
            jd_skills=_jd_c if _jd_c else matched_skills + missing_skills,
            matched_skills=_matched_c,
            learned_skills=_learned_live,
        )
        st.markdown(
            render_category_bar_chart(_cat_scores, dark_mode=dark_mode),
            unsafe_allow_html=True,
        )

        # Keyword Alignment Card
        st.markdown('<div class="ios-section-label">Keyword Alignment</div>', unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown("**Matched Skills**")
            if matched_skills:
                pills_ok = "".join(
                    f'<span class="pill-matched">✓ {s}</span>' for s in matched_skills[:10]
                )
                st.markdown(pills_ok, unsafe_allow_html=True)
            else:
                st.info("No strong keyword matches found.")

            st.markdown("**Missing Skills / Gaps**")
            if missing_skills:
                pills_gap = "".join(
                    f'<span class="pill-missing">✗ {s}</span>' for s in missing_skills[:8]
                )
                st.markdown(pills_gap, unsafe_allow_html=True)
            else:
                st.success("No major skill gaps detected!")

        # Recommendations Card
        st.markdown('<div class="ios-section-label">Actionable Improvements</div>', unsafe_allow_html=True)
        with st.container(border=True):
            for i, tip in enumerate(tips[:3], 1):
                st.markdown(f"**{i}.** {tip}")

        # Batched Resume v1 + Real Live Current-Fit Jobs trigger
        if st.button("💾 Generate Resume v1 & Past Jobs", type="primary", use_container_width=True):
            with st.spinner("Building Resume v1 and fetching real live jobs for your current skills..."):
                resume_canonical = set(extract_skills(resume_input))
                jd_canonical = extract_skills(jd_input)
                verified_matched = [s for s in jd_canonical if s in resume_canonical]
                v1_skills = verified_matched if verified_matched else matched_skills

                jd_target_skills = merge_skill_lists(
                    jd_canonical if jd_canonical else matched_skills,
                    missing_skills,
                )
                initial_cov = compute_jd_skill_coverage(v1_skills, [], jd_target_skills)
                bundle_v1 = generate_v1_bundle(resume_input, v1_skills)

                live_past_jobs = fetch_real_jobs(
                    skills=list(resume_canonical) if resume_canonical else v1_skills,
                    limit=4,
                )
                past_jobs = live_past_jobs if live_past_jobs else bundle_v1["past_jobs"]

            state["inputs"] = {
                "resume_raw": resume_input,
                "job_description": jd_input,
                "jd_target_skills": jd_target_skills,
                "matched_skills": merge_skill_lists(v1_skills),
                "missing_skills": merge_skill_lists(missing_skills),
            }
            state["coverage"] = {
                "initial_pct": initial_cov,
                "current_pct": compute_jd_skill_coverage(
                    v1_skills, state.get("learned_skills", []), jd_target_skills
                ),
                "label": "JD Skill Coverage (%)",
            }
            state["resume_v1"] = bundle_v1["resume_v1"]
            state["past_jobs"] = past_jobs
            st.session_state["two_version_state"] = state
            src_msg = (
                f"Fetched {len(live_past_jobs)} real live jobs"
                if live_past_jobs
                else "Generated 4 LinkedIn role redirects"
            )
            st.success(f"Generated Resume v1 and {src_msg} for this session.")

    else:
        st.markdown(
            """
            <div class="card" style="text-align: center; padding: 80px 24px;">
                <h3 style="margin-bottom: 8px;">Awaiting Inputs</h3>
                <p style="font-size: 14px; color: var(--ios-secondary); margin: 0;">
                    Upload or paste your resume and job description on the left to instantly generate your analysis dashboard.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def _render_job_card(job: dict) -> None:
    with st.container(border=True):
        st.markdown(f"**{job['role_title']}**")
        if job.get("company"):
            st.caption(
                f"{job['company']} · {job.get('location', 'Remote')} · {job.get('source', 'Live')}"
            )
        st.caption(job.get("fit_reason", ""))
        links = []
        if job.get("apply_url"):
            links.append(f"[Apply Now (Live Job)]({job['apply_url']})")
        links.append(f"[Similar on LinkedIn (Recent · Easy Apply)]({job['linkedin_url']})")
        st.markdown(" &nbsp;|&nbsp; ".join(links), unsafe_allow_html=True)


# Version 1 Snapshot & Live Past Jobs
if state.get("resume_v1"):
    st.markdown("---")
    st.markdown('<div id="live-jobs"></div>', unsafe_allow_html=True)
    st.markdown("## Version 1 — Current Skills Snapshot")

    v1_col, jobs_col = st.columns(2, gap="large")

    with v1_col:
        r1 = state["resume_v1"]
        st.markdown(f"### 📄 {r1['title']}")
        st.caption(f"Saved at: {r1.get('generated_at', '')}")
        st.write(r1.get("summary", ""))
        st.markdown("**Verified Matched Skills Only:**")
        if r1.get("skills"):
            st.markdown(
                "".join(f'<span class="pill-matched">✓ {s}</span>' for s in r1["skills"]),
                unsafe_allow_html=True,
            )
        else:
            st.info("No matched skills recorded.")

        st.markdown("**Experience Highlights (from original resume):**")
        for bullet in r1.get("experience_bullets", []):
            st.markdown(f"- {bullet}")

        with st.expander("🖨️ Clean Printable Preview (v1)"):
            st.iframe(render_resume_html(r1), height=320)
        st.download_button(
            "⬇️ Download Resume v1 PDF",
            data=render_resume_pdf(r1),
            file_name="resume_v1_current_skills.pdf",
            mime="application/pdf",
            key="dl_v1_snapshot",
        )

    with jobs_col:
        st.markdown("### 💼 Past Jobs (Before Upskill)")
        for job in state.get("past_jobs", []):
            _render_job_card(job)

    # Gap Bridge — Interactive Upskill Tracker
    st.markdown("---")
    st.markdown('<div id="gap-bridge"></div>', unsafe_allow_html=True)
    st.markdown("## Gap Bridge — Interactive Upskill Tracker")

    saved_inputs = state.get("inputs", {})
    gap_missing = saved_inputs.get("missing_skills", [])
    gap_matched = saved_inputs.get("matched_skills", [])
    gap_targets = saved_inputs.get("jd_target_skills", [])
    prev_learned = [s.lower() for s in state.get("learned_skills", [])]

    bridge_left, bridge_right = st.columns([3, 2], gap="large")

    with bridge_left:
        st.markdown('<div class="ios-section-label">Mark Missing Skills as Learned</div>', unsafe_allow_html=True)
        new_learned = []
        if gap_missing:
            for skill in gap_missing:
                checked = st.checkbox(
                    f"Mark as Learned: {skill}",
                    value=(skill.lower() in prev_learned),
                    key=f"learn_{skill.lower()}",
                )
                if checked:
                    new_learned.append(skill.lower())
        else:
            st.success("No missing JD skills left in your gap list.")

        new_learned = merge_skill_lists(new_learned)
        current_cov = compute_jd_skill_coverage(gap_matched, new_learned, gap_targets)
        if new_learned != prev_learned or current_cov != state.get("coverage", {}).get("current_pct"):
            state["learned_skills"] = new_learned
            state["coverage"] = {
                "initial_pct": state.get("coverage", {}).get("initial_pct", current_cov),
                "current_pct": current_cov,
                "label": "JD Skill Coverage (%)",
            }
            st.session_state["two_version_state"] = state

        st.markdown('<div class="ios-section-label">Optional: Re-upload Updated Resume</div>', unsafe_allow_html=True)
        reupload = st.file_uploader(
            "Re-upload Updated Resume (PDF or TXT)",
            type=["pdf", "txt"],
            key="reupload_updated_resume",
        )
        if reupload is not None:
            updated_text = ""
            if reupload.type == "application/pdf":
                pdf_reader = PyPDF2.PdfReader(reupload)
                for page in pdf_reader.pages:
                    updated_text += page.extract_text() or ""
            else:
                updated_text = reupload.read().decode("utf-8", errors="ignore")
            if updated_text.strip():
                updated_lower = updated_text.lower()
                detected = [s for s in gap_missing if s.lower() in updated_lower]
                st.info(
                    f"Updated resume loaded. Newly detected JD skills: "
                    f"{', '.join(detected) if detected else 'none yet'}."
                )
                if st.button("Apply Detected Skills from Updated Resume"):
                    jd_saved = state["inputs"].get("job_description", "")
                    new_score, new_matched = analyze_match(updated_text, jd_saved)
                    new_missing, _, new_readiness = get_recommendations(
                        updated_text, jd_saved, new_score, new_matched
                    )
                    merged_learned = merge_skill_lists(new_learned, detected)
                    state["inputs"]["resume_raw"] = updated_text
                    state["learned_skills"] = merged_learned
                    state["updated_metrics"] = {
                        "match_score": new_score,
                        "readiness": new_readiness,
                        "missing_count": len(new_missing),
                    }
                    state["coverage"]["current_pct"] = compute_jd_skill_coverage(
                        gap_matched, merged_learned, gap_targets
                    )
                    st.session_state["two_version_state"] = state
                    st.rerun()

    with bridge_right:
        initial_cov = state.get("coverage", {}).get("initial_pct", 0.0)
        current_cov = state.get("coverage", {}).get("current_pct", initial_cov)
        delta_cov = round(current_cov - initial_cov, 1)

        covered_total = len(set(gap_matched) | set(new_learned))
        tracked_total = len(set(gap_targets))
        remaining_total = max(0, tracked_total - covered_total)

        st.markdown(
            render_coverage_ring(
                coverage_pct=current_cov,
                covered_count=covered_total,
                total_count=tracked_total,
                delta_pct=delta_cov,
                dark_mode=dark_mode,
            ),
            unsafe_allow_html=True,
        )
        st.markdown(
            render_skill_distribution_bar(
                matched_count=len(set(gap_matched)),
                learned_count=len(set(new_learned) - set(gap_matched)),
                gap_count=remaining_total,
                dark_mode=dark_mode,
            ),
            unsafe_allow_html=True,
        )

        if state.get("updated_metrics"):
            um = state["updated_metrics"]
            st.success(
                f"Updated Resume Re-scored — Match Score: **{um['match_score']:.1f}%** · "
                f"Job Readiness: **{um['readiness']}%**"
            )

        unlocked = len(new_learned) > 0 or current_cov >= 100.0
        if st.button(
            "🚀 Generate Resume v2 & New Roles",
            disabled=not unlocked,
            type="primary",
            use_container_width=True,
            help="Mark at least one missing skill as learned (or reach 100% coverage) to unlock.",
        ):
            with st.spinner("Building Resume v2 and fetching real unlocked & related jobs..."):
                bundle_v2 = generate_v2_bundle(
                    resume_text=saved_inputs.get("resume_raw", ""),
                    matched_skills=gap_matched,
                    learned_skills=new_learned,
                    past_jobs=state.get("past_jobs", []),
                )
                exclude = {
                    j["apply_url"]
                    for j in state.get("past_jobs", [])
                    if j.get("apply_url")
                }
                live_new_jobs = fetch_real_jobs(
                    skills=merge_skill_lists(gap_matched, new_learned),
                    limit=4,
                    exclude_urls=exclude,
                    prefer_skills=new_learned,
                )
                new_jobs = live_new_jobs if live_new_jobs else bundle_v2["new_jobs"]

            state["resume_v2"] = bundle_v2["resume_v2"]
            state["new_jobs"] = new_jobs
            st.session_state["two_version_state"] = state
            st.success("Generated Resume v2 and 4 New Unlocked Jobs!")
            st.rerun()
        if not unlocked:
            st.caption("Mark at least one missing skill as learned to unlock Resume v2.")

    # Two-Version Comparison Tabs (Resumes & Jobs)
    if state.get("resume_v2"):
        st.markdown("---")
        st.markdown('<div id="compare-versions"></div>', unsafe_allow_html=True)
        st.markdown("## Compare Versions — Before vs. After Upskill")

        # Graph 4: Before vs. After Comparison Chart (Resume v1 vs. Resume v2)
        v1_cats = compute_category_scores(
            resume_text=saved_inputs.get("resume_raw", ""),
            jd_skills=gap_targets,
            matched_skills=gap_matched,
            learned_skills=[],
        )
        v2_cats = compute_category_scores(
            resume_text=saved_inputs.get("resume_raw", ""),
            jd_skills=gap_targets,
            matched_skills=gap_matched,
            learned_skills=new_learned,
        )
        v1_compare = {
            "JD Skill Coverage": float(state.get("coverage", {}).get("initial_pct", 0.0)),
            **v1_cats,
        }
        v2_compare = {
            "JD Skill Coverage": float(state.get("coverage", {}).get("current_pct", 0.0)),
            **v2_cats,
        }
        st.markdown(
            render_before_after_chart(v1_compare, v2_compare, dark_mode=dark_mode),
            unsafe_allow_html=True,
        )

        cmp_left, cmp_right = st.columns(2, gap="large")

        with cmp_left:
            st.markdown("### 📄 Resumes")
            tab_r1, tab_r2 = st.tabs(
                ["Resume v1 — Current Skills", "Resume v2 — Post-Upskill"]
            )

            with tab_r1:
                r1 = state["resume_v1"]
                st.caption(f"Saved at: {r1.get('generated_at', '')}")
                st.write(r1.get("summary", ""))
                if r1.get("skills"):
                    st.markdown(
                        "".join(f'<span class="pill-matched">✓ {s}</span>' for s in r1["skills"]),
                        unsafe_allow_html=True,
                    )
                st.markdown("**Experience Highlights:**")
                for bullet in r1.get("experience_bullets", []):
                    st.markdown(f"- {bullet}")

                with st.expander("🖨️ Clean Preview (Resume v1)"):
                    st.iframe(render_resume_html(r1), height=320)
                st.download_button(
                    "⬇️ Download Resume v1 PDF",
                    data=render_resume_pdf(r1),
                    file_name="resume_v1_current_skills.pdf",
                    mime="application/pdf",
                    key="dl_v1_tab",
                )

            with tab_r2:
                r2 = state["resume_v2"]
                st.caption(f"Saved at: {r2.get('generated_at', '')}")
                if r2.get("skills"):
                    st.markdown(
                        "".join(f'<span class="pill-matched">✓ {s}</span>' for s in r2["skills"]),
                        unsafe_allow_html=True,
                    )

                edited_summary = st.text_area(
                    "Editable Summary (replace [add metric] with real numbers)",
                    value=r2.get("summary", ""),
                    height=110,
                    key="v2_summary_editor",
                )
                bullets_text = "\n".join(r2.get("experience_bullets", []))
                edited_bullets = st.text_area(
                    "Editable Experience Bullets (one per line)",
                    value=bullets_text,
                    height=170,
                    key="v2_bullets_editor",
                )
                if st.button("💾 Save Resume v2 Edits", key="save_v2_edits"):
                    state["resume_v2"]["summary"] = edited_summary.strip()
                    state["resume_v2"]["experience_bullets"] = [
                        line.strip(" -•*\t")
                        for line in edited_bullets.splitlines()
                        if line.strip()
                    ]
                    st.session_state["two_version_state"] = state
                    st.success("Saved Resume v2 edits for this session.")

                with st.expander("🖨️ Clean Preview (Resume v2)"):
                    st.iframe(render_resume_html(state["resume_v2"]), height=340)
                st.download_button(
                    "⬇️ Download Resume v2 PDF",
                    data=render_resume_pdf(state["resume_v2"]),
                    file_name="resume_v2_post_upskill.pdf",
                    mime="application/pdf",
                    key="dl_v2_tab",
                )

        with cmp_right:
            st.markdown("### 💼 Job Recommendations")
            tab_j1, tab_j2 = st.tabs(
                ["Past Jobs (Before Upskill)", "New Jobs (After Upskill)"]
            )

            with tab_j1:
                for job in state.get("past_jobs", []):
                    _render_job_card(job)

            with tab_j2:
                for job in state.get("new_jobs", []):
                    _render_job_card(job)
