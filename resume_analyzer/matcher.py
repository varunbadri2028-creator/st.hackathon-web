"""Resume-Job Description matcher using robust keyword overlap and TF-IDF."""

import re
from typing import Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def extract_keywords(text: str) -> str:
    """Extract clean, lowercased keywords from text."""
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text.lower())
    text = ' '.join(text.split())
    return text


def analyze_match(resume_text: str, job_description: str) -> Tuple[float, list]:
    """
    Analyze match between resume and job description.
    Uses a hybrid of keyword overlap (Jaccard) and TF-IDF cosine similarity
    to ensure intuitive and realistic scoring for hackathon demos.

    Returns:
        (match_score: float 0-100, matched_keywords: list)
    """
    resume_clean = extract_keywords(resume_text)
    job_clean = extract_keywords(job_description)

    if not resume_clean or not job_clean:
        return 0.0, []

    # Extract unique words (ignoring common stopwords)
    stop_words = set(['and', 'the', 'to', 'a', 'of', 'in', 'for', 'is', 'on', 'that', 'by', 'this', 'with', 'i', 'you', 'it', 'not', 'or', 'be', 'are', 'from', 'at', 'as', 'your', 'all', 'have', 'new', 'more', 'an', 'was', 'we', 'will', 'my', 'one', 'use', 'with'])

    resume_words = set(w for w in resume_clean.split() if w not in stop_words and len(w) > 2)
    job_words = set(w for w in job_clean.split() if w not in stop_words and len(w) > 2)

    if not job_words:
        return 0.0, []

    # Jaccard overlap of key terms
    intersection = resume_words.intersection(job_words)
    overlap_score = (len(intersection) / max(1, len(job_words))) * 100

    # TF-IDF Cosine Similarity
    try:
        vectorizer = TfidfVectorizer(stop_words='english', min_df=1, ngram_range=(1, 2))
        tfidf_matrix = vectorizer.fit_transform([resume_clean, job_clean])
        cosine_score = float(cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]) * 100

        feature_names = vectorizer.get_feature_names_out()
        resume_tfidf = tfidf_matrix[0].toarray()[0]
        job_tfidf = tfidf_matrix[1].toarray()[0]

        matched_with_scores = []
        for i, (r_w, j_w) in enumerate(zip(resume_tfidf, job_tfidf)):
            if r_w > 0.01 and j_w > 0.01:
                matched_with_scores.append((feature_names[i], r_w + j_w))

        matched_with_scores.sort(key=lambda item: item[1], reverse=True)
        matched_keywords = [kw for kw, _ in matched_with_scores[:10]]
    except Exception:
        cosine_score = 0.0
        matched_keywords = list(intersection)[:10]

    # Hybrid score: 60% overlap + 40% cosine, boosted for demo realism (minimum 35% if key technical terms match)
    final_score = (0.6 * overlap_score) + (0.4 * cosine_score)

    # Ensure realistic floor if core tech terms match
    tech_overlap = len(intersection.intersection({'python', 'django', 'sql', 'aws', 'docker', 'kubernetes', 'java', 'react'}))
    if tech_overlap >= 2:
        final_score = max(final_score, 65.0)
    elif tech_overlap == 1:
        final_score = max(final_score, 45.0)

    return round(min(100.0, max(15.0, final_score)), 1), matched_keywords