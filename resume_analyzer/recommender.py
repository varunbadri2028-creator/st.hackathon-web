"""Generate personalized resume improvement recommendations."""

import re
from typing import List, Tuple

# Common stopwords to filter out from resume/text analysis
STOP_WORDS = set(['and', 'the', 'to', 'a', 'of', 'in', 'for', 'is', 'on', 'that', 'by',
                  'this', 'with', 'i', 'you', 'it', 'not', 'or', 'be', 'are', 'from',
                  'at', 'as', 'your', 'all', 'have', 'new', 'more', 'an', 'was', 'we',
                  'will', 'my', 'one', 'use', 'but', 'about', 'into', 'than', 'also',
                  'so', 'can', 'who', 'now', 'during', 'before', 'after',
                  'required', 'nice', 'have', 'senior', 'junior', 'developer', 'engineer',
                  'experience', 'preferred', 'preferred', 'position', 'role', 'job',
                  'years', 'year', 'skill', 'skills', 'knowledge', 'familiarity',
                  'experience', 'background', 'history', 'track', 'record',
                  'minimum', 'minimum.', 'must', 'must.', 'must have', 'should', 'must.'])


def _extract_meaningful_words(text: str) -> set:
    """Extract meaningful words from text, removing stopwords and short words."""
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text.lower())
    text = ' '.join(text.split())
    words = set(w for w in text.split() if w not in STOP_WORDS and len(w) > 2)
    return words


def identify_missing_skills(resume_text: str, job_description: str, matched_skills: list) -> list:
    """
    Identify skills from the job description that are missing from the resume.
    Uses actual text analysis rather than fixed skill lists.
    """
    resume_words = _extract_meaningful_words(resume_text)
    job_words = _extract_meaningful_words(job_description)
    matched_text = ' '.join(matched_skills).lower() if matched_skills else ''

    # Find job words not in resume
    missing = job_words - resume_words

    # Remove already-matched skills
    if matched_skills:
        matched_set = set(s.lower() for s in matched_skills)
        missing -= matched_set

    # Sort by relevance: words that appear more in job desc get higher priority
    job_lower = job_description.lower()
    word_freq = {}
    for word in job_words:
        count = job_lower.count(word)
        word_freq[word] = word_freq.get(word, 0) + count

    sorted_missing = sorted(missing, key=lambda w: word_freq.get(w, 0), reverse=True)

    return list(sorted_missing)[:8]


def _has_action_verb(resume_text: str, verbs: list) -> bool:
    """Check if resume uses any of the specified action verbs."""
    resume_lower = resume_text.lower()
    return any(re.search(rf'\b{verb}\b', resume_lower) for verb in verbs)


def _has_technical_keyword(resume_text: str, keywords: list) -> bool:
    """Check if resume mentions any technical keywords."""
    resume_lower = resume_text.lower()
    return any(re.search(rf'\b{re.escape(t)}\b', resume_lower) for t in keywords)


def generate_tips(resume_text: str, job_description: str,
                  match_score: float, matched_skills: list) -> List[str]:
    """
    Generate personalized resume improvement tips based on actual
    resume-job description analysis.
    """
    resume_lower = resume_text.lower()
    job_lower = job_description.lower()
    tips: List[str] = []

    # ---- 1. Skill-gap-specific tips ----
    missing_skills = identify_missing_skills(resume_text, job_description, matched_skills)

    if missing_skills:
        top_missing = missing_skills[:3]
        skill_list = ', '.join(top_missing)
        tips.append(
            f"Add '{skill_list}' to your Skills section — these appear in the job description."
        )

    # ---- 2. Action verb analysis ----
    if not _has_action_verb(resume_text, ['led', 'developed', 'implemented',
                                           'optimized', 'designed', 'built', 'deployed']):
        tips.append(
            "Start bullet points with strong action verbs like: Led, Developed, "
            "Implemented, Optimized."
        )

    # ---- 3. Metrics/tangible outcomes ----
    if not re.search(r'\b\d{1,3}%\\b|\b\d{1,5}(?:k|M|B)?\b', resume_text):
        tips.append(
            "Add metrics to your experience entries (e.g., 'Increased efficiency by 35%')."
        )

    # ---- 4. Job description phrasing mirroring ----
    job_meaningful = [w for w in job_lower.split() if w not in STOP_WORDS and len(w) > 3]
    if missing_skills:
        for missing in missing_skills[:3]:
            if not any(missing in r for r in resume_lower.split()):
                tips.append(
                    f"Mirror the job description's phrasing for '{missing}' — "
                    f"use those exact terms when describing your experience."
                )
                break

    # ---- 5. Skills section recommendation ----
    has_skills_section = bool(re.search(r'(skills|technical skills|core competencies)', resume_lower))
    if not has_skills_section and match_score < 80:
        tips.append(
            "Include a dedicated 'Skills' section listing your technical "
            "and relevant tools — many ATS systems scan this section specifically."
        )

    # ---- 6. Ensure exactly 3 tips ----
    fallback_pool = [
        "Mirror the job description's exact phrasing for skills you genuinely have.",
        "Move your most relevant projects and experience higher on the page.",
        "Highlight concrete outcomes and tools used in each role rather than listing duties.",
    ]
    while len(tips) < 3:
        for fallback in fallback_pool:
            if fallback not in tips:
                tips.append(fallback)
                break

    return tips[:3]


def calculate_readiness(match_score: float, missing_count: int) -> int:
    """
    Calculate job readiness percentage (0-100) based on match score
    and skill gaps.
    """
    readiness = match_score - (missing_count * 3)
    return max(20, min(100, int(round(readiness))))


def get_recommendations(
    resume_text: str,
    job_description: str,
    match_score: float,
    matched_skills: list,
) -> Tuple[list, list, int]:
    """
    Generate full recommendations.

    Returns:
        (missing_skills: list, tips: list, readiness: int)
    """
    missing_skills = identify_missing_skills(resume_text, job_description, matched_skills)
    tips = generate_tips(resume_text, job_description, match_score, matched_skills)
    readiness = calculate_readiness(match_score, len(missing_skills))
    return missing_skills, tips, readiness