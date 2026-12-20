# PLAN.md — Ordered Milestones

## M1: Basic Streamlit App + Health Check
**Timebox:** 30 min
**Files touched:** `requirements.txt`, `app.py`
**API/Data contracts:** None (local only)
**Definition of Done:**
- [ ] `pip install -r requirements.txt` succeeds
- [ ] `streamlit run app.py` starts without error
- [ ] Page shows "AI Resume Intelligence" title and sidebar with file uploader

## M2: Resume + Job Description Analysis Engine
**Timebox:** 45 min
**Files touched:** `resume_analyzer/__init__.py`, `resume_analyzer/matcher.py`, modify `app.py`
**API/Data contracts:** 
- Input: `resume_text: str`, `job_desc: str`
- Output: `match_score: float` (0-100)
**Definition of Done:**
- [ ] Resume file upload parses to plain text
- [ ] Job description textarea input works
- [ ] Match score displays as progress bar + percentage
- [ ] Skill matching uses TF-IDF + cosine similarity

## M3: Skill Gap Identification + Recommendations
**Timebox:** 45 min
**Files touched:** `resume_analyzer/recommender.py`, modify `app.py`
**API/Data contracts:**
- Input: `resume_text`, `job_desc`, `matched_skills`
- Output: `missing_skills: list[str]`, `tips: list[str]`, `readiness: int`
**Definition of Done:**
- [ ] Top 3 missing skills identified by keyword gap analysis
- [ ] 3 resume improvement suggestions appear
- [ ] Job readiness percentage (0-100) calculated
- [ ] Results show in clean, scrollable section

---
**Total timebox: ~2 hours (leaves 1 hour buffer for testing)**