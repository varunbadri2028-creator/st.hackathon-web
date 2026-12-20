"""Live public job fetcher (Remotive & Arbeitnow — free, no API key required)."""

from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Set

from resume_analyzer.version_builder import build_linkedin_url

USER_AGENT = "AI-Resume-Intelligence/1.0"


def _fetch_json(url: str, timeout: int = 8) -> Dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _fetch_remotive(query: str, limit: int = 20) -> List[Dict[str, Any]]:
    encoded = urllib.parse.quote_plus(query.strip() or "software")
    url = f"https://remotive.com/api/remote-jobs?search={encoded}&limit={limit}"
    data = _fetch_json(url)
    jobs: List[Dict[str, Any]] = []
    for item in data.get("jobs", []):
        title = str(item.get("title", "")).strip()
        apply_url = str(item.get("url", "")).strip()
        if not title or not apply_url:
            continue
        blob = " ".join([
            title,
            str(item.get("category", "")),
            " ".join(str(t) for t in item.get("tags", [])),
            str(item.get("description", ""))[:1500],
        ]).lower()
        jobs.append({
            "role_title": title,
            "company": str(item.get("company_name", "Unknown Company")).strip(),
            "location": str(item.get("candidate_required_location", "Remote")).strip() or "Remote",
            "source": "Remotive",
            "apply_url": apply_url,
            "linkedin_url": build_linkedin_url(title),
            "_search_blob": blob,
        })
    return jobs


def _fetch_arbeitnow() -> List[Dict[str, Any]]:
    url = "https://www.arbeitnow.com/api/job-board-api"
    data = _fetch_json(url)
    jobs: List[Dict[str, Any]] = []
    for item in data.get("data", []):
        title = str(item.get("title", "")).strip()
        apply_url = str(item.get("url", "")).strip()
        if not title or not apply_url:
            continue
        location = str(item.get("location", "")).strip()
        if item.get("remote"):
            location = f"{location} (Remote)".strip() if location else "Remote"
        blob = " ".join([
            title,
            " ".join(str(t) for t in item.get("tags", [])),
            str(item.get("description", ""))[:1500],
        ]).lower()
        jobs.append({
            "role_title": title,
            "company": str(item.get("company_name", "Unknown Company")).strip(),
            "location": location or "Remote / Various",
            "source": "Arbeitnow",
            "apply_url": apply_url,
            "linkedin_url": build_linkedin_url(title),
            "_search_blob": blob,
        })
    return jobs


def _skill_matches(skill: str, blob: str) -> bool:
    pattern = rf"(?<![a-zA-Z0-9]){re.escape(skill.lower())}(?![a-zA-Z0-9])"
    return bool(re.search(pattern, blob))


def fetch_real_jobs(
    skills: List[str],
    limit: int = 4,
    exclude_urls: Set[str] | None = None,
    prefer_skills: List[str] | None = None,
) -> List[Dict[str, Any]]:
    """
    Fetch and rank real live job listings from Remotive & Arbeitnow by skill match.

    Returns up to `limit` clean job dicts with:
      role_title, company, location, source, fit_reason, matched_skills, apply_url, linkedin_url
    """
    clean_skills = [s.strip().lower() for s in skills if s.strip()]
    excluded = exclude_urls or set()
    preferred = {s.strip().lower() for s in (prefer_skills or []) if s.strip()}

    query_terms = clean_skills[:2] or ["software"]
    raw_jobs: List[Dict[str, Any]] = []

    for term in query_terms:
        try:
            raw_jobs.extend(_fetch_remotive(term, limit=15))
        except Exception:
            pass

    try:
        raw_jobs.extend(_fetch_arbeitnow())
    except Exception:
        pass

    seen_urls: Set[str] = set()
    ranked: List[tuple[int, int, Dict[str, Any]]] = []

    for job in raw_jobs:
        url = job["apply_url"]
        if url in seen_urls or url in excluded:
            continue
        seen_urls.add(url)

        blob = job["_search_blob"]
        matched = [s for s in clean_skills if _skill_matches(s, blob)]
        pref_hits = sum(1 for s in preferred if _skill_matches(s, blob))
        if clean_skills and not matched:
            continue

        reason = (
            f"Matches your skills: {', '.join(matched[:5])}"
            if matched
            else "Live tech role matching your search."
        )
        clean_job = {
            "role_title": job["role_title"],
            "company": job["company"],
            "location": job["location"],
            "source": job["source"],
            "fit_reason": reason,
            "matched_skills": matched[:6],
            "apply_url": url,
            "linkedin_url": job["linkedin_url"],
        }
        ranked.append((len(matched) + (pref_hits * 2), pref_hits, clean_job))

    ranked.sort(key=lambda item: (item[0], item[1]), reverse=True)
    return [item[2] for item in ranked[:limit]]
