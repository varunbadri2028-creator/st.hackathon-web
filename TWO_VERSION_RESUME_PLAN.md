# Two-Version Resume & Dual Job Recommendations — Implementation Plan

## 1. Current Workspace vs. Planned Additions

- **Existing app (`app.py`)**: Single-page Streamlit dashboard with a 2-column layout (PDF/TXT upload + resume/JD text areas on the left; Match Score, Job Readiness, progress bar, matched/missing skill pills, and 3 improvement tips on the right).
- **Existing analyzer (`resume_analyzer/`)**:
  - `matcher.py` — `extract_keywords()` and `analyze_match()` using Jaccard keyword overlap + TF-IDF cosine similarity (`ngram_range=(1, 2)`).
  - `recommender.py` — `identify_missing_skips()`, `generate_tips()`, `calculate_readiness()`, and `get_recommendations()`.
- **Existing config**: `.env` is already listed in `.gitignore`. No external API keys are required (`AGENTS.md` mandates a free-only, local stack with no fabricated skills).
- **What will be added** (layered cleanly on top of the existing upload, parsing, and matching logic):
  - Local JSON persistence (`resume_analyzer/state_store.py` → `data/two_version_state.json`) synced with `st.session_state`.
  - Structured two-version resume & dual job recommendation generator (`resume_analyzer/version_builder.py`) using **1 batched local call** for `(resume_v1, past_jobs)` and **1 batched local call** for `(resume_v2, new_jobs)` when triggered — zero external APIs, zero fabricated metrics (`[add metric]` placeholders).
  - Dynamic LinkedIn search URL builder (`keywords`, `f_TPR=r604800`, `f_AL=true`).
  - Interactive `"Mark as Learned"` gap bridge + live **"JD Skill Coverage (%)"** recalculation + optional `"Re-upload Updated Resume"` path.
  - Clean toggle tabs for **Resumes** (`Resume v1 — Current Skills` vs. `Resume v2 — Post-Upskill`) and **Jobs** (`Past Jobs (Before Upskill)` vs. `New Jobs (After Upskill)`).
  - Preview + PDF download (`fpdf2` + printable HTML preview) for both Resume v1 and Resume v2.

---

## 2. Two-Version JSON State Schema

Stored in `data/two_version_state.json` and mirrored in `st.session_state["two_version_state"]`:

```json
{
  "schema_version": "1.0",
  "updated_at": "2026-12-20T13:50:00+05:30",
  "inputs": {
    "resume_raw": "",
    "job_description": "",
    "jd_target_skills": ["python", "sql", "docker", "kubernetes", "aws"],
    "matched_skills": ["python", "sql", "docker"],
    "missing_skills": ["kubernetes", "aws"]
  },
  "coverage": {
    "initial_pct": 60.0,
    "current_pct": 60.0,
    "label": "JD Skill Coverage (%)"
  },
  "learned_skills": [],
  "resume_v1": {
    "version": "v1",
    "title": "Resume v1 — Current Skills",
    "generated_at": "2026-12-20T13:50:00+05:30",
    "summary": "Strictly summarizes original experience using matched skills only.",
    "skills": ["python", "sql", "docker"],
    "experience_bullets": [
      "Original experience line aligned to matched skills — [add metric]."
    ],
    "projects": []
  },
  "past_jobs": [
    {
      "role_title": "Python Backend Developer",
      "fit_reason": "Matches current skills: python, sql, docker",
      "matched_skills": ["python", "sql", "docker"],
      "linkedin_url": "https://www.linkedin.com/jobs/search/?keywords=Python%20Backend%20Developer&f_TPR=r604800&f_AL=true"
    }
  ],
  "resume_v2": null,
  "new_jobs": []
}
```

When `resume_v2` and `new_jobs` are generated after upskilling, they follow the same structure as `resume_v1` and `past_jobs`, with `resume_v2.skills` equal to `matched_skills + learned_skills`, editable `summary` and `experience_bullets` containing `[add metric]` placeholders, and 4 adjacent/target roles in `new_jobs`.

---

## 3. Milestones

### M1: Two-version JSON state + Resume v1 generator + Past Jobs list
- **Files touched**:
  - `resume_analyzer/state_store.py` *(new)* — load/save/reset `data/two_version_state.json`.
  - `resume_analyzer/version_builder.py` *(new)* — `build_linkedin_url()`, `generate_v1_bundle()` returning `{resume_v1, past_jobs}` (4 current-fit roles, strictly matched skills only).
  - `app.py` *(update)* — persist inputs and trigger `generate_v1_bundle()` alongside existing matching results; render `Resume v1 — Current Skills` and `Past Jobs (Before Upskill)` section.
  - `.gitignore` *(update)* — ignore `data/*.json` so local resume data isn't committed.
- **1-line manual test**: Run `streamlit run app.py`, paste a resume & JD, refresh the browser, and verify `Resume v1` + 4 `Past Jobs` with `f_TPR=r604800&f_AL=true` LinkedIn links persist from `data/two_version_state.json`.

### M2: Interactive "Mark as Learned" gap bridge + live JD Skill Coverage score
- **Files touched**:
  - `resume_analyzer/version_builder.py` *(update)* — add `compute_jd_skill_coverage(matched_skills, learned_skills, jd_target_skills)` returning interpretable percentage `(len(matched ∪ learned) / len(jd_target_skills)) * 100`.
  - `app.py` *(update)* — add checkboxes (`"Mark as Learned"`) for each missing JD skill, live `"JD Skill Coverage (%)"` metric & progress bar, optional `"Re-upload Updated Resume"` uploader, and unlock `"Generate Resume v2 & New Roles"` when at least one skill is learned or coverage reaches target.
- **1-line manual test**: Check 2 missing skills in the Gap Bridge and verify `"JD Skill Coverage (%)"` rises immediately and persists after a page refresh.

### M3: Resume v2 generator + New Jobs list + Past vs. New comparison UI
- **Files touched**:
  - `resume_analyzer/version_builder.py` *(update)* — add `generate_v2_bundle()` returning `{resume_v2, new_jobs}` (original matched + confirmed learned skills, `[add metric]` placeholders, 4 unlocked/adjacent roles with LinkedIn links).
  - `app.py` *(update)* — wire `"Generate Resume v2 & New Roles"` button, add editable text areas for Resume v2 summary/bullets (saved to JSON), and add clean toggle tabs:
    - Resumes: `[Resume v1 — Current Skills]` vs `[Resume v2 — Post-Upskill]`
    - Jobs: `[Past Jobs (Before Upskill)]` vs `[New Jobs (After Upskill)]`
- **1-line manual test**: Click `"Generate Resume v2 & New Roles"`, switch between both Resume tabs and both Job tabs, refresh the page, and confirm both versions remain intact side by side.

### M4: Clean Preview & PDF export for BOTH Resume v1 and Resume v2
- **Files touched**:
  - `requirements.txt` *(update)* — add `fpdf2>=2.7.0`.
  - `resume_analyzer/pdf_export.py` *(new)* — pure-Python `render_resume_html(resume)` (with `@media print` CSS for clean printing) and `render_resume_pdf(resume)` returning PDF bytes via `fpdf2`.
  - `app.py` *(update)* — add Preview + `st.download_button` PDF export inside both Resume v1 and Resume v2 tabs.
- **1-line manual test**: Open both Resume tabs, verify clean HTML preview, and click **Download PDF** for both Resume v1 and Resume v2 to confirm valid non-empty `.pdf` files open cleanly.

---

**Next step:** Approve Milestone 1 to begin implementation.
