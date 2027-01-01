"""Resolve featured project showcase cards and live Repository Radar entries."""

from __future__ import annotations

from typing import Any

from generator.github_client import GitHubClient


def _format_updated_date(iso_ts: str | None) -> str | None:
    if not iso_ts:
        return None
    return iso_ts[:10]


def _recent_event_for_repo(events: list[dict[str, Any]], repo_full_name: str | None) -> str | None:
    if not repo_full_name:
        return None
    target = repo_full_name.lower()
    for ev in events:
        name = ((ev.get("repo") or {}).get("name") or "").lower()
        if name == target:
            ev_type = (ev.get("type") or "Event").replace("Event", "")
            dt = (ev.get("created_at") or "")[:10]
            return f"{ev_type} on {dt}" if dt else ev_type
    return None


def collect_projects(
    client: GitHubClient,
    configured_projects: list[dict[str, Any]],
    fetched_repos: list[dict[str, Any]],
    events: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Merge configured showcase projects with live GitHub metadata without inventing URLs."""
    by_full_name = {
        (r.get("name_with_owner") or "").lower(): r
        for r in fetched_repos
        if r.get("name_with_owner")
    }
    by_name = {(r.get("name") or "").lower(): r for r in fetched_repos if r.get("name")}
    ev_list = events or []

    resolved: list[dict[str, Any]] = []
    for proj in configured_projects:
        repo_slug = (proj.get("repo") or "").strip() or None
        live_repo: dict[str, Any] | None = None

        if repo_slug:
            live_repo = by_full_name.get(repo_slug.lower()) or by_name.get(
                repo_slug.split("/")[-1].lower()
            )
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

        configured_url = (proj.get("url") or "").strip() or None
        url = (live_repo or {}).get("url") or configured_url
        description = (live_repo or {}).get("description") or proj.get("description") or ""
        primary_language = (
            (live_repo or {}).get("primary_language")
            or proj.get("primary_language")
            or "N/A"
        )
        updated_at = _format_updated_date(
            (live_repo or {}).get("pushed_at") or (live_repo or {}).get("updated_at")
        )
        full_slug = (live_repo or {}).get("name_with_owner") or repo_slug
        recent_act = _recent_event_for_repo(ev_list, full_slug)
        if not recent_act and updated_at:
            recent_act = f"Last push {updated_at}"

        resolved.append(
            {
                "name": proj.get("name") or (live_repo or {}).get("name") or "Project",
                "repo": full_slug,
                "url": url,
                "description": description,
                "primary_language": primary_language,
                "stars": (live_repo or {}).get("stars"),
                "forks": (live_repo or {}).get("forks"),
                "updated_at": updated_at,
                "technologies": list(proj.get("technologies") or []),
                "verified_features": list(proj.get("verified_features") or []),
                "recent_activity": recent_act or "Configured module",
                "is_live": live_repo is not None,
            }
        )

    return resolved


def collect_repository_radar(
    fetched_repos: list[dict[str, Any]],
    featured_projects: list[dict[str, Any]],
    limit: int = 6,
) -> list[dict[str, Any]]:
    """Select live GitHub repositories for the Repository Radar, prioritizing live featured repos."""
    radar: list[dict[str, Any]] = []
    seen: set[str] = set()

    # 1. Prioritize live featured repositories first
    for proj in featured_projects:
        slug = (proj.get("repo") or "").lower()
        if proj.get("is_live") and slug and slug not in seen:
            seen.add(slug)
            radar.append(
                {
                    "name": (proj.get("repo") or "").split("/")[-1] or proj["name"],
                    "full_name": proj.get("repo"),
                    "description": proj.get("description") or "No repository description provided.",
                    "language": proj.get("primary_language") or "N/A",
                    "stars": int(proj.get("stars") or 0),
                    "forks": int(proj.get("forks") or 0),
                    "updated_at": proj.get("updated_at") or "—",
                    "url": proj.get("url"),
                    "featured": True,
                }
            )

    # 2. Fill remaining slots with most recently pushed non-fork public repositories
    sorted_repos = sorted(
        (r for r in fetched_repos if not r.get("is_fork")),
        key=lambda r: r.get("pushed_at") or r.get("updated_at") or "",
        reverse=True,
    )
    for repo in sorted_repos:
        if len(radar) >= limit:
            break
        slug = (repo.get("name_with_owner") or "").lower()
        if not slug or slug in seen:
            continue
        seen.add(slug)
        radar.append(
            {
                "name": repo.get("name") or slug.split("/")[-1],
                "full_name": repo.get("name_with_owner"),
                "description": repo.get("description") or "Public repository on GitHub.",
                "language": repo.get("primary_language") or "Multi",
                "stars": int(repo.get("stars") or 0),
                "forks": int(repo.get("forks") or 0),
                "updated_at": _format_updated_date(repo.get("pushed_at") or repo.get("updated_at")) or "—",
                "url": repo.get("url"),
                "featured": False,
            }
        )

    return radar[:limit]
