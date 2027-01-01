"""Aggregate live GitHub profile and system telemetry."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def collect_profile_telemetry(
    profile_cfg: dict[str, Any],
    user: dict[str, Any] | None,
    repos: list[dict[str, Any]],
    contributions: dict[str, Any],
) -> dict[str, Any]:
    """Build verified system information and analytics metrics from live GitHub data."""
    gh_cfg = profile_cfg.get("github") or {}
    dev_cfg = profile_cfg.get("developer") or {}
    username = gh_cfg.get("username") or "Adithyenkandasamy"

    public_repos = (
        int(user.get("public_repos"))
        if user and user.get("public_repos") is not None
        else len(repos)
    )
    followers = int(user.get("followers")) if user and user.get("followers") is not None else None
    following = int(user.get("following")) if user and user.get("following") is not None else None

    total_stars = sum(int(r.get("stars") or 0) for r in repos) if repos else None
    total_forks = sum(int(r.get("forks") or 0) for r in repos) if repos else None

    now = datetime.now(timezone.utc)
    active_repos_30d = 0
    for repo in repos:
        ts = repo.get("pushed_at") or repo.get("updated_at") or ""
        if not ts:
            continue
        try:
            dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
            if (now - dt).days <= 30:
                active_repos_30d += 1
        except ValueError:
            continue

    total_contributions = (
        contributions.get("total_contributions") if contributions.get("available") else None
    )
    commit_activity = contributions.get("total_commits") if contributions.get("available") else None

    open_source_contributions: int | None = None
    if contributions.get("available"):
        prs = contributions.get("total_prs")
        issues = contributions.get("total_issues")
        reviews = contributions.get("total_reviews")
        if prs is not None and issues is not None and reviews is not None:
            open_source_contributions = int(prs) + int(issues) + int(reviews)

    return {
        "username": username,
        "name": dev_cfg.get("name") or "Adithyen K",
        "role": dev_cfg.get("role") or "Software Developer | Backend & Full Stack",
        "github_account": (user or {}).get("html_url") or f"https://github.com/{username}",
        "public_repos": public_repos,
        "followers": followers,
        "following": following,
        "total_stars": total_stars,
        "total_forks": total_forks,
        "total_contributions": total_contributions,
        "commit_activity": commit_activity,
        "open_source_contributions": open_source_contributions,
        "active_repos_30d": active_repos_30d if repos else None,
        "original_repos": sum(1 for r in repos if not r.get("is_fork")) if repos else None,
        "current_status": "OPERATIONAL // SCHEDULED SYNC" if user else "OFFLINE FALLBACK",
        "last_updated_utc": now.strftime("%Y-%m-%d %H:%M UTC"),
        "user_found": user is not None,
    }
