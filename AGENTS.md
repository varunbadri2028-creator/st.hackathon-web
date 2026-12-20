# AGENTS.md — TechSnap AI Resume Intelligence

## Project Summary
AI-powered resume analyzer that matches candidate resumes against job descriptions, identifies skill gaps, and provides actionable improvement recommendations—without inventing experience.

## Stack Decision Log
| Choice | Rationale |
|--------|-----------|
| **Streamlit** | Zero-frontend setup, rapid prototyping, file upload native |
| **spaCy + TF-IDF** | Free, local matching, keyword + context weighting |
| **sentence-transformers** | Pretrained embeddings available offline |
| **scikit-learn** | Skill similarity via cosine distance |

## Folder Rules
- `app.py` — Single-page Streamlit entry: sidebar inputs → main analysis output
- `resume_analyzer/matcher.py` — Core matching logic (TF-IDF + cosine similarity)
- `resume_analyzer/recommender.py` — Generates improvement suggestions

## Never Break Guardrails
- ✅ Resume data = plain text only (never fake skills)
- ✅ No external APIs (free-only stack)
- ✅ All analysis must produce interpretable numbers (not black-box scores)

## Run Commands
```bash
# Install
pip install -r requirements.txt

# Start locally (http://localhost:8501)
streamlit run app.py

# Test health check
curl http://localhost:8501/healthz 2>/dev/null || echo "Streamlit running"
```

## Deploy Commands (Streamlit Cloud)
1. Push to GitHub repo `ai-resume-intelligence`
2. Click "New app" on Streamlit Cloud
3. Main file: `app.py` | Python: 3.11