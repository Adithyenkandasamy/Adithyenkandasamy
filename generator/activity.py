"""Collect recent public GitHub events into data/activity.json."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def _short_repo(full_name: str | None) -> str:
    return (full_name or "unknown").split("/", 1)[-1]


def collect_activity_dataset(
    events: list[dict[str, Any]],
    username: str,
    max_items: int = 7,
) -> dict[str, Any]:
    items: list[dict[str, str]] = []
    seen: set[tuple[str, str, str]] = set()
    owner_prefix = f"{username.lower()}/"

    for ev in events:
        ev_type = ev.get("type") or ""
        repo_full = ((ev.get("repo") or {}).get("name")) or ""
        is_external = bool(repo_full) and not repo_full.lower().startswith(owner_prefix)
        detail = repo_full if is_external else _short_repo(repo_full)
        payload = ev.get("payload") or {}
        date_str = (ev.get("created_at") or "")[:10]

        kind = "EVENT"
        label = ""
        if ev_type == "PushEvent":
            ref = (payload.get("ref") or "").replace("refs/heads/", "") or "main"
            kind, label = "PUSH", f"Pushed to {detail} ({ref})"
        elif ev_type == "CreateEvent":
            ref_type = (payload.get("ref_type") or "repository").lower()
            kind = "CREATE"
            label = f"Created {ref_type} in {detail}" if ref_type != "repository" else f"Created repository {detail}"
        elif ev_type == "PullRequestEvent":
            action = (payload.get("action") or "updated").capitalize()
            kind, label = "PR", f"{action} pull request in {detail}"
        elif ev_type == "IssuesEvent":
            action = (payload.get("action") or "updated").capitalize()
            kind, label = "ISSUE", f"{action} issue in {detail}"
        elif ev_type == "IssueCommentEvent":
            kind, label = "COMMENT", f"Commented on {detail}"
        elif ev_type == "PullRequestReviewEvent":
            kind, label = "REVIEW", f"Reviewed PR in {detail}"
        elif ev_type == "ForkEvent":
            kind, label = "FORK", f"Forked {repo_full or detail}"
        elif ev_type == "WatchEvent":
            kind, label = "STAR", f"Starred {repo_full or detail}"
        else:
            continue

        key = (kind, detail, date_str)
        if key in seen:
            continue
        seen.add(key)
        items.append({"kind": kind, "label": label, "repo": repo_full, "date": date_str})
        if len(items) >= max_items:
            break

    return {
        "available": len(items) > 0,
        "items": items,
        "synced_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }
