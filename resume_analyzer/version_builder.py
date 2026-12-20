"""Local structured builders for Two-Version Resume & Dual Job Recommendations."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, Dict, List
from urllib.parse import quote_plus

from resume_analyzer.recommender import _extract_meaningful_words


def _now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def build_linkedin_url(role_title: str) -> str:
    """Build a LinkedIn recent Easy Apply job search URL for a role title."""
    encoded = quote_plus(role_title.strip())
    return (
        f"https://www.linkedin.com/jobs/search/"
        f"?keywords={encoded}&f_TPR=r604800&f_AL=true"
    )


def extract_jd_target_skills(job_description: str, max_skills: int = 12) -> List[str]:
    """Extract canonical target skills/keywords from the JD sorted by frequency."""
    jd_lower = job_description.lower()
    words = _extract_meaningful_words(job_description)
    sorted_words = sorted(words, key=lambda w: jd_lower.count(w), reverse=True)
    return sorted_words[:max_skills]


def compute_jd_skill_coverage(
    matched_skills: List[str],
    learned_skills: List[str],
    jd_target_skills: List[str],
) -> float:
    """Return interpretable JD Skill Coverage (%) in 0.0-100.0."""
    target_set = {s.strip().lower() for s in jd_target_skills if s.strip()}
    if not target_set:
        return 0.0
    covered_set = {
        s.strip().lower() for s in [*matched_skills, *learned_skills] if s.strip()
    }
    covered_count = len(target_set & covered_set)
    return round((covered_count / len(target_set)) * 100.0, 1)


def merge_skill_lists(*lists: List[str]) -> List[str]:
    """Deduplicate and lowercase skills while preserving order."""
    merged: List[str] = []
    seen = set()
    for items in lists:
        for item in items:
            s = item.strip().lower()
            if s and s not in seen:
                seen.add(s)
                merged.append(s)
    return merged


def _extract_experience_lines(resume_text: str, matched_skills: List[str]) -> List[str]:
    """Pull real lines from the uploaded/pasted resume aligned to matched skills."""
    raw_lines = [
        line.strip(" -•*\t")
        for line in resume_text.splitlines()
        if len(line.strip()) > 12
    ]
    if not raw_lines:
        return []

    matched_lower = [s.lower() for s in matched_skills if s.strip()]
    prioritized: List[str] = []
    others: List[str] = []
    for line in raw_lines:
        line_lower = line.lower()
        if any(re.search(rf"\b{re.escape(s)}\b", line_lower) for s in matched_lower):
            prioritized.append(line)
        else:
            others.append(line)

    selected = (prioritized + others)[:6]
    return selected


def _suggest_roles_from_skills(skills: List[str], count: int = 4) -> List[str]:
    """Map verified skills to realistic current-fit role titles."""
    skill_set = {s.lower() for s in skills}
    candidates: List[str] = []

    if {"python", "sql"} & skill_set and {"ml", "ai", "tensorflow", "pytorch", "data science", "pandas"} & skill_set:
        candidates.append("Junior Machine Learning Engineer")
    if {"python", "sql", "pandas", "analytics", "etl", "data science", "big data"} & skill_set:
        candidates.append("Data Analyst")
    if {"python", "java", "sql", "docker", "database"} & skill_set:
        candidates.append("Backend Software Engineer")
    if {"javascript", "react"} & skill_set:
        candidates.append("Frontend Developer")
    if {"aws", "azure", "gcp", "cloud", "docker", "kubernetes", "serverless"} & skill_set:
        candidates.append("Cloud Support Engineer")
    if "python" in skill_set:
        candidates.append("Python Developer")
    if "sql" in skill_set:
        candidates.append("SQL Developer")

    fallbacks = [
        "Software Developer",
        "Technical Associate",
        "QA Automation Engineer",
        "Junior Full-Stack Developer",
    ]
    result: List[str] = []
    for role in candidates + fallbacks:
        if role not in result:
            result.append(role)
        if len(result) >= count:
            break
    return result


def generate_v1_bundle(
    resume_text: str,
    matched_skills: List[str],
) -> Dict[str, Any]:
    """
    Single batched local call producing Resume v1 and 4 Past/Current-Fit Jobs.
    Strictly uses ONLY currently matched skills and real resume lines.
    """
    clean_skills = []
    seen = set()
    for s in matched_skills:
        s_clean = s.strip().lower()
        if s_clean and s_clean not in seen:
            seen.add(s_clean)
            clean_skills.append(s_clean)

    skills_display = ", ".join(clean_skills[:6]) if clean_skills else "core experience"
    summary = (
        f"Candidate resume tailored strictly to currently verified skills: {skills_display}. "
        f"No unverified or missing job description skills have been added."
    )

    experience_bullets = _extract_experience_lines(resume_text, clean_skills)

    role_titles = _suggest_roles_from_skills(clean_skills, count=4)
    past_jobs = [
        {
            "role_title": title,
            "fit_reason": f"Fits your currently matched skills ({skills_display}).",
            "matched_skills": clean_skills[:6],
            "linkedin_url": build_linkedin_url(title),
        }
        for title in role_titles
    ]

    resume_v1 = {
        "version": "v1",
        "title": "Resume v1 — Current Skills",
        "generated_at": _now_iso(),
        "summary": summary,
        "skills": clean_skills,
        "experience_bullets": experience_bullets,
        "projects": [],
    }

    return {
        "resume_v1": resume_v1,
        "past_jobs": past_jobs,
    }


def _suggest_unlocked_roles(
    combined_skills: List[str],
    past_role_titles: List[str],
    count: int = 4,
) -> List[str]:
    """Map full post-upskill set to 4 target/adjacent roles distinct from past roles."""
    skill_set = {s.lower() for s in combined_skills}
    past_set = {t.lower() for t in past_role_titles}
    candidates: List[str] = []

    if {"kubernetes", "docker", "aws"} & skill_set or {"cloud", "azure", "gcp"} & skill_set:
        candidates.extend([
            "Senior Cloud Engineer",
            "DevOps & Platform Engineer",
            "Site Reliability Engineer",
        ])
    if {"ml", "ai", "tensorflow", "pytorch", "machine", "learning"} & skill_set:
        candidates.extend([
            "Machine Learning Engineer",
            "Applied AI Engineer",
            "MLOps Engineer",
        ])
    if {"python", "sql", "pandas", "etl", "analytics", "data"} & skill_set:
        candidates.extend([
            "Senior Data Engineer",
            "Analytics Engineer",
        ])
    if {"react", "javascript", "node", "frontend"} & skill_set:
        candidates.extend([
            "Full-Stack Software Engineer",
            "Senior Frontend Engineer",
        ])

    fallbacks = [
        "Senior Backend Engineer",
        "Full-Stack Software Engineer",
        "Cloud Solutions Architect",
        "Platform Software Engineer",
        "Technical Lead Engineer",
        "AI Systems Engineer",
    ]

    result: List[str] = []
    for role in candidates + fallbacks:
        if role.lower() not in past_set and role not in result:
            result.append(role)
        if len(result) >= count:
            break
    # Backfill if past_set excluded too many
    if len(result) < count:
        for role in fallbacks:
            if role not in result:
                result.append(role)
            if len(result) >= count:
                break
    return result


def generate_v2_bundle(
    resume_text: str,
    matched_skills: List[str],
    learned_skills: List[str],
    past_jobs: List[Dict[str, Any]] | None = None,
) -> Dict[str, Any]:
    """
    Single batched local call producing Resume v2 and 4 New/Unlocked Jobs.
    Combines original matched skills + confirmed learned skills with [add metric] placeholders.
    """
    base_skills = merge_skill_lists(matched_skills)
    newly_learned = merge_skill_lists(learned_skills)
    combined_skills = merge_skill_lists(base_skills, newly_learned)

    base_display = ", ".join(base_skills[:6]) if base_skills else "core experience"
    learned_display = ", ".join(newly_learned) if newly_learned else "target JD skills"

    summary = (
        f"Versatile engineer building on verified experience ({base_display}) "
        f"and newly upskilled in {learned_display}. "
        f"Delivered measurable impact in relevant projects [add metric]."
    )

    raw_bullets = _extract_experience_lines(resume_text, base_skills)
    experience_bullets: List[str] = []
    for line in raw_bullets[:4]:
        if "[add metric]" in line.lower():
            experience_bullets.append(line)
        else:
            experience_bullets.append(f"{line.rstrip('.')} — [add metric].")

    for skill in newly_learned[:3]:
        experience_bullets.append(
            f"Applied newly learned {skill} in a hands-on project or workflow [add metric]."
        )

    past_titles = [j.get("role_title", "") for j in (past_jobs or [])]
    new_role_titles = _suggest_unlocked_roles(combined_skills, past_titles, count=4)
    new_jobs = [
        {
            "role_title": title,
            "fit_reason": (
                f"Unlocked by combining your core skills with newly learned: {learned_display}."
            ),
            "matched_skills": combined_skills[:8],
            "linkedin_url": build_linkedin_url(title),
        }
        for title in new_role_titles
    ]

    resume_v2 = {
        "version": "v2",
        "title": "Resume v2 — Post-Upskill",
        "generated_at": _now_iso(),
        "summary": summary,
        "skills": combined_skills,
        "original_skills": base_skills,
        "newly_learned_skills": newly_learned,
        "experience_bullets": experience_bullets,
        "projects": [],
    }

    return {
        "resume_v2": resume_v2,
        "new_jobs": new_jobs,
    }
