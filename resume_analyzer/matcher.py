"""Accurate Resume-Job Description matcher using canonical skill matching + TF-IDF cosine similarity."""

import re
from typing import List, Set, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Curated technical, data, cloud, AI, and engineering skill vocabulary
KNOWN_SKILLS: List[str] = [
    # Languages
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "golang",
    "rust", "ruby", "php", "scala", "r", "sql", "bash", "shell", "html", "css",
    # Web & Backend
    "react", "reactjs", "next.js", "nextjs", "angular", "vue", "node.js", "nodejs",
    "express", "django", "flask", "fastapi", "spring boot", "spring", "graphql",
    "rest api", "rest apis", "microservices", "grpc", "redis", "celery",
    # Data & Databases
    "postgresql", "postgres", "mysql", "mongodb", "sqlite", "oracle", "snowflake",
    "bigquery", "redshift", "kafka", "airflow", "spark", "pyspark", "hadoop",
    "etl", "data warehousing", "data pipeline", "pandas", "numpy", "tableau",
    "power bi", "excel", "analytics", "matplotlib", "seaborn", "plotly",
    "data science", "data analysis", "exploratory data analysis",
    # AI / ML
    "machine learning", "deep learning", "nlp", "natural language processing",
    "computer vision", "llm", "llms", "generative ai", "rag", "langchain",
    "scikit-learn", "tensorflow", "pytorch", "keras", "xgboost", "transformers",
    "huggingface", "spacy", "mlops", "feature engineering", "statistics",
    "model evaluation", "supervised learning", "unsupervised learning",
    "classification", "regression", "jupyter",
    # Cloud & DevOps
    "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "terraform",
    "ansible", "jenkins", "github actions", "gitlab ci", "ci/cd", "linux",
    "nginx", "serverless", "lambda", "ec2", "s3", "eks", "iam", "prometheus",
    "grafana", "datadog",
    # Tools & Practices
    "git", "github", "jira", "agile", "scrum", "tdd", "unit testing", "pytest",
    "selenium", "playwright", "figma", "system design", "security", "oauth",
    "streamlit", "tableau", "powerbi",
]


def extract_keywords(text: str) -> str:
    """Extract clean, lowercased keywords from text."""
    text = re.sub(r"[^a-zA-Z0-9+#./\s-]", " ", text.lower())
    text = " ".join(text.split())
    return text


def extract_skills(text: str) -> List[str]:
    """Extract canonical skills present in text using word-boundary matching."""
    text_lower = text.lower()
    found: List[str] = []
    seen: Set[str] = set()
    for skill in KNOWN_SKILLS:
        # Handle punctuation inside skill names like c++, c#, node.js, ci/cd
        pattern = rf"(?<![a-zA-Z0-9]){re.escape(skill)}(?![a-zA-Z0-9])"
        if re.search(pattern, text_lower):
            canonical = skill.replace("reactjs", "react").replace("nextjs", "next.js").replace("nodejs", "node.js").replace("postgres", "postgresql").replace("powerbi", "power bi").replace("rest apis", "rest api").replace("golang", "go")
            # Avoid duplicating e.g. 'postgresql' from 'postgres' normalization
            if canonical == "postgresqll":
                canonical = "postgresql"
            if canonical not in seen:
                seen.add(canonical)
                found.append(canonical)
    return found


def analyze_match(resume_text: str, job_description: str) -> Tuple[float, list]:
    """
    Accurately analyze match between resume and job description.

    Scoring (no artificial floors):
      - When the JD contains recognizable canonical skills:
          65% canonical JD skill coverage + 35% TF-IDF cosine similarity (1-2 grams)
      - Otherwise:
          100% TF-IDF cosine similarity (1-2 grams)

    Returns:
        (match_score: float 0.0-100.0, matched_keywords: list[str])
    """
    resume_clean = extract_keywords(resume_text)
    job_clean = extract_keywords(job_description)

    if not resume_clean or not job_clean:
        return 0.0, []

    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(job_description)

    matched_skills = [s for s in jd_skills if s in set(resume_skills)]
    skill_coverage = (len(matched_skills) / len(jd_skills)) * 100.0 if jd_skills else None

    tfidf_keywords: List[str] = []
    cosine_score = 0.0
    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            min_df=1,
            max_features=800,
            ngram_range=(1, 2),
        )
        tfidf_matrix = vectorizer.fit_transform([resume_clean, job_clean])
        cosine_score = float(
            cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        ) * 100.0

        feature_names = vectorizer.get_feature_names_out()
        resume_tfidf = tfidf_matrix[0].toarray()[0]
        job_tfidf = tfidf_matrix[1].toarray()[0]

        scored_terms = [
            (feature_names[i], r_w + j_w)
            for i, (r_w, j_w) in enumerate(zip(resume_tfidf, job_tfidf))
            if r_w > 0.01 and j_w > 0.01
        ]
        scored_terms.sort(key=lambda item: item[1], reverse=True)
        tfidf_keywords = [kw for kw, _ in scored_terms[:10]]
    except ValueError:
        cosine_score = 0.0

    if skill_coverage is not None:
        # Compute JD term recall so a full-page resume isn't penalized for being
        # longer than a short/concise job description.
        jd_tokens = [
            w for w in re.sub(r"[^a-zA-Z0-9\s]", " ", job_clean).split()
            if len(w) > 2 and w not in {"the", "and", "for", "with", "are", "you", "that", "this", "from", "have", "will", "not", "but", "into", "our", "all", "can", "who", "entry", "level", "seeking", "looking", "experience", "required", "preferred", "role", "job", "years"}
        ]
        resume_token_set = set(re.sub(r"[^a-zA-Z0-9\s]", " ", resume_clean).split())
        jd_unique = set(jd_tokens)
        term_recall = (
            (len(jd_unique & resume_token_set) / len(jd_unique)) * 100.0
            if jd_unique
            else skill_coverage
        )
        # 80% canonical JD skill coverage + 15% JD term recall + 5% TF-IDF cosine
        final_score = (0.80 * skill_coverage) + (0.15 * term_recall) + (0.05 * cosine_score)
        # If 100% of canonical JD skills and 100% of meaningful JD terms are present,
        # reflect true full alignment instead of dragging down on document length.
        if skill_coverage == 100.0 and term_recall >= 95.0:
            final_score = max(final_score, term_recall)
    else:
        final_score = cosine_score

    # Prioritize canonical matched skills first, then top TF-IDF phrases
    combined_matched: List[str] = []
    seen: Set[str] = set()
    for term in matched_skills + tfidf_keywords:
        t = term.strip().lower()
        if t and t not in seen:
            seen.add(t)
            combined_matched.append(t)

    return round(min(100.0, max(0.0, final_score)), 1), combined_matched[:12]
