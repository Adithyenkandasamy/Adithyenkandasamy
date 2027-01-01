"""Aggregate live GitHub profile statistics safely."""

from __future__ import annotations

from typing import Any


def collect_statistics(
    user: dict[str, Any] | None,
    repos: list[dict[str, Any]],
    contributions: dict[str, Any],
) -> dict[str, Any]:
    """Compute live profile metrics from GitHub user, repos, and contribution collection."""
    public_repos = (
        int(user.get("public_repos"))
        if user and user.get("public_repos") is not None
        else len(repos)
    )
    followers = int(user.get("followers")) if user and user.get("followers") is not None else None
    following = int(user.get("following")) if user and user.get("following") is not None else None

    total_stars = sum(int(r.get("stars") or 0) for r in repos) if repos else None
    total_forks = sum(int(r.get("forks") or 0) for r in repos) if repos else None

    total_contributions = contributions.get("total_contributions") if contributions.get("available") else None
    commit_activity = contributions.get("total_commits") if contributions.get("available") else None

    open_source_contributions: int | None = None
    if contributions.get("available"):
        prs = contributions.get("total_prs")
        issues = contributions.get("total_issues")
        reviews = contributions.get("total_reviews")
        if prs is not None and issues is not None and reviews is not None:
            open_source_contributions = int(prs) + int(issues) + int(reviews)

    return {
        "public_repos": public_repos,
        "followers": followers,
        "following": following,
        "total_stars": total_stars,
        "total_forks": total_forks,
        "total_contributions": total_contributions,
        "commit_activity": commit_activity,
        "open_source_contributions": open_source_contributions,
        "original_repos": sum(1 for r in repos if not r.get("is_fork")) if repos else None,
        "user_found": user is not None,
    }
