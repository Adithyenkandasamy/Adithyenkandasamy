"""Resolve featured project metadata against live GitHub repository data."""

from __future__ import annotations

from typing import Any

from generator.github_client import GitHubClient


def _format_updated_date(iso_ts: str | None) -> str | None:
    if not iso_ts:
        return None
    return iso_ts[:10]


def collect_projects(
    client: GitHubClient,
    configured_projects: list[dict[str, Any]],
    fetched_repos: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Merge configured showcase projects with live GitHub metadata without inventing URLs."""
    by_full_name = {
        (r.get("name_with_owner") or "").lower(): r
        for r in fetched_repos
        if r.get("name_with_owner")
    }
    by_name = {(r.get("name") or "").lower(): r for r in fetched_repos if r.get("name")}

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
                        "updated_at": raw.get("pushed_at") or raw.get("updated_at"),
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

        resolved.append(
            {
                "name": proj.get("name") or (live_repo or {}).get("name") or "Project",
                "repo": (live_repo or {}).get("name_with_owner") or repo_slug,
                "url": url,
                "description": description,
                "primary_language": primary_language,
                "stars": (live_repo or {}).get("stars"),
                "forks": (live_repo or {}).get("forks"),
                "updated_at": updated_at,
                "technologies": list(proj.get("technologies") or []),
                "is_live": live_repo is not None,
            }
        )

    return resolved
