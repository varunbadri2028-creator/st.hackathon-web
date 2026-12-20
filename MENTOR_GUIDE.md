# MENTOR_GUIDE.md — Build Your First AI Resume Analyzer

## Environment Setup (3 commands)
```bash
# 1. Clone / create project
cd /Users/varunnnn/Desktop/AI\ Resume\ Intelligence

# 2. Create virtual env and install
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 3. Run
streamlit run app.py
```

## Key Concepts You Need

### 1. Streamlit Reactive Programming
- App reruns from top on **any** widget change
- Use `st.session_state` to persist data between runs
- `@st.cache_data` prevents expensive recomputation

### 2. TF-IDF Matching
- Term Frequency = how often skill appears in resume
- Inverse Document Frequency = rarity across documents
- Cosine similarity = angle between vectors (0-1 match score)

### 3. Common Pitfalls

| Mistake | Fix |
|---------|-----|
| App re-downloads models every run | Add `@st.cache_resource` to model loading |
| Skills show as "missing" but are in experience | Check for synonyms (e.g., "React" vs "ReactJS") |
| Low match score even for good fit | Lower `min_df` in TfidfVectorizer, add skill synonyms |

## Verification Commands

```bash
# Test app health
python -c "from resume_analyzer.matcher import analyze; print('OK')"

# Test model loading (should be instant after first run)
python -c "from sentence_transformers import SentenceTransformer; \
  SentenceTransformer('all-MiniLM-L6-v2')"

# Check dependencies
pip list | grep -E "streamlit|spacy|scikit-learn"
```

## Debug Mode
If app hangs or errors:
1. Open terminal: `streamlit run app.py --server.headless false`
2. Check sidebar for error messages
3. Use `st.exception(e)` for tracebacks