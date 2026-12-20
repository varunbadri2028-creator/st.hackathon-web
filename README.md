# AI Resume Intelligence — TechSnap Hackahlon Solution

Rapid AI-powered resume-to-job matching with skill gap analysis and personalized recommendations.

## Quick Setup (2 min)
```bash
git clone [this-repo]
cd AI\ Resume\ Intelligence
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
App opens at http://localhost:8501

## 60-Second Demo Flow
1. **Upload Resume** — sidebar: drag/drop PDF or paste text
2. **Enter Job Description** — paste JD from any listing
3. **Click "Analyze"** — watch magic happen
4. **Read Results** — see match %, missing skills, 3 actionable tips
5. **Explain Gap** — understand why fit is 73% not 100%

## What Makes This Demo Win
- Context-aware matching (not just keywords)
- Actionable, truthful recommendations ("Add metrics to X experience")
- Clean, honest output showing candidate's actual strengths

## Folder Layout
```
app.py                    # Single Streamlit page
resume_analyzer/          # Core analysis logic
requirements.txt          # 6 packages total
```

## Next Steps (Antigravity Prompts)
After confirming this doc, paste M1 prompt from PLAN.md → M2 prompt → M3 prompt.