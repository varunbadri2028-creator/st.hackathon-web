"""Generate personalized resume improvement recommendations with accurate readiness scoring."""

import re
from typing import List, Tuple

from resume_analyzer.matcher import extract_skills

# Common stopwords to filter out from fallback keyword analysis
STOP_WORDS = {
    "and", "the", "to", "a", "of", "in", "for", "is", "on", "that", "by",
    "this", "with", "i", "you", "it", "not", "or", "be", "are", "from",
    "at", "as", "your", "all", "have", "new", "more", "an", "was", "we",
    "will", "my", "one", "use", "but", "about", "into", "than", "also",
    "so", "can", "who", "now", "during", "before", "after", "looking",
    "seeking", "strong", "good", "great", "work", "working", "team",
    "required", "nice", "senior", "junior", "developer", "engineer",
    "experience", "preferred", "position", "role", "job", "years", "year",
    "skill", "skills", "knowledge", "familiarity", "background", "history",
    "track", "record", "minimum", "must", "should", "ability", "using",
}


def _extract_meaningful_words(text: str) -> set:
    """Extract meaningful words from text, removing stopwords and short words."""
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text.lower())
    text = " ".join(text.split())
    return {w for w in text.split() if w not in STOP_WORDS and len(w) > 2}


def identify_missing_skills(
    resume_text: str,
    job_description: str,
    matched_skills: list,
) -> list:
    """
    Identify real skills present in the job description but missing from the resume.
    Prioritizes canonical technical/domain skills before falling back to JD keywords.
    """
    resume_skills = set(extract_skills(resume_text))
    jd_skills = extract_skills(job_description)
    matched_set = {s.strip().lower() for s in matched_skills} if matched_skills else set()

    missing_canonical = [
        s for s in jd_skills if s not in resume_skills and s not in matched_set
    ]

    if missing_canonical:
        return missing_canonical[:8]

    # Fallback only if JD had no recognizable canonical skills
    resume_words = _extract_meaningful_words(resume_text)
    job_words = _extract_meaningful_words(job_description)
    missing_words = (job_words - resume_words) - matched_set
    job_lower = job_description.lower()
    sorted_missing = sorted(missing_words, key=lambda w: job_lower.count(w), reverse=True)
    return sorted_missing[:8]


def _has_action_verb(resume_text: str, verbs: list) -> bool:
    resume_lower = resume_text.lower()
    return any(re.search(rf"\b{verb}\b", resume_lower) for verb in verbs)


def generate_tips(
    resume_text: str,
    job_description: str,
    match_score: float,
    matched_skills: list,
) -> List[str]:
    """Generate 3 actionable, non-fabricating resume improvement tips."""
    resume_lower = resume_text.lower()
    tips: List[str] = []

    missing_skills = identify_missing_skills(resume_text, job_description, matched_skills)
    if missing_skills:
        skill_list = ", ".join(missing_skills[:3])
        tips.append(
            f"Once you have hands-on experience with {skill_list}, add them to your Skills and project bullets."
        )

    if not _has_action_verb(
        resume_text,
        ["led", "developed", "implemented", "optimized", "designed", "built", "deployed"],
    ):
        tips.append(
            "Start bullet points with strong action verbs: Led, Developed, Implemented, Optimized."
        )

    if not re.search(r"\b\d{1,3}%|\b\d{1,5}(?:k|m|b)\b", resume_lower):
        tips.append(
            "Add real metrics to your experience entries (e.g., 'Reduced latency by 30%' or 'Served 10k users')."
        )

    has_skills_section = bool(
        re.search(r"(skills|technical skills|core competencies)", resume_lower)
    )
    if not has_skills_section and match_score < 80:
        tips.append(
            "Include a dedicated 'Skills' section listing your verified tools and technologies."
        )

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


def calculate_readiness(
    match_score: float,
    matched_count: int = 0,
    missing_count: int = 0,
) -> int:
    """
    Calculate honest job readiness percentage (0-100) with NO artificial floor.
    Combines match score (70%) with direct skill ratio (30%) when skills are present.
    """
    total_skills = matched_count + missing_count
    if total_skills > 0:
        skill_ratio = (matched_count / total_skills) * 100.0
        readiness = (0.70 * match_score) + (0.30 * skill_ratio)
    else:
        readiness = match_score
    return max(0, min(100, int(round(readiness))))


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
    matched_canonical = [s for s in extract_skills(resume_text) if s in set(extract_skills(job_description))]
    readiness = calculate_readiness(
        match_score,
        matched_count=len(matched_canonical),
        missing_count=len(missing_skills),
    )
    return missing_skills, tips, readiness
