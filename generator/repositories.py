"""Collect featured project showcase data and recent repository updates into data/repositories.json."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from generator.github_client import GitHubClient


def _fmt_date(iso_ts: str | None) -> str | None:
    return iso_ts[:10] if iso_ts else None


def collect_repositories_dataset(
    client: GitHubClient,
    configured_projects: list[dict[str, Any]],
    fetched_repos: list[dict[str, Any]],
) -> dict[str, Any]:
    by_full = {(r.get("name_with_owner") or "").lower(): r for r in fetched_repos if r.get("name_with_owner")}
    by_name = {(r.get("name") or "").lower(): r for r in fetched_repos if r.get("name")}

    featured: list[dict[str, Any]] = []
    for proj in configured_projects:
        repo_slug = (proj.get("repo") or "").strip() or None
        live_repo: dict[str, Any] | None = None
        if repo_slug:
            live_repo = by_full.get(repo_slug.lower()) or by_name.get(repo_slug.split("/")[-1].lower())
            if live_repo is None and "/" in repo_slug:
                raw = client.get_repository(repo_slug)
                if raw and not raw.get("private"):
                    live_repo = {
                        "name": raw.get("name"),
                        "name_with_owner": raw.get("full_name"),
                        "description": raw.get("description"),
                        "url": raw.get("html_url"),
                        "stars": int(raw.get("stargazers_count") or 0),
                        "forks": int(raw.get("forks_count") or 0),
                        "primary_language": raw.get("language"),
                        "updated_at": raw.get("updated_at"),
                        "pushed_at": raw.get("pushed_at"),
                    }

        url = (live_repo or {}).get("url") or (proj.get("url") or "").strip() or None
        updated_at = _fmt_date((live_repo or {}).get("pushed_at") or (live_repo or {}).get("updated_at"))
        featured.append(
            {
                "name": proj.get("name") or (live_repo or {}).get("name") or "Project",
                "repo": (live_repo or {}).get("name_with_owner") or repo_slug,
                "url": url,
                "accent": proj.get("accent") or "cobalt",
                "sticker": proj.get("sticker") or "anime-dev-hero.png",
                "description": (live_repo or {}).get("description") or proj.get("description") or "",
                "primary_language": (live_repo or {}).get("primary_language") or proj.get("primary_language") or "N/A",
                "stars": (live_repo or {}).get("stars"),
                "forks": (live_repo or {}).get("forks"),
                "updated_at": updated_at,
                "technologies": list(proj.get("technologies") or []),
                "verified_features": list(proj.get("verified_features") or []),
                "architecture_nodes": list(proj.get("architecture_nodes") or []),
                "is_live": live_repo is not None,
            }
        )

    recent_updates: list[dict[str, Any]] = []
    sorted_repos = sorted(
        (r for r in fetched_repos if not r.get("is_fork")),
        key=lambda r: r.get("pushed_at") or r.get("updated_at") or "",
        reverse=True,
    )
    for r in sorted_repos[:8]:
        recent_updates.append(
            {
                "name": r.get("name"),
                "full_name": r.get("name_with_owner"),
                "description": r.get("description") or "",
                "language": r.get("primary_language") or "Multi",
                "stars": int(r.get("stars") or 0),
                "forks": int(r.get("forks") or 0),
                "updated_at": _fmt_date(r.get("pushed_at") or r.get("updated_at")) or "—",
                "url": r.get("url"),
            }
        )

    return {
        "featured_projects": featured,
        "recent_repositories": recent_updates,
        "synced_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }
