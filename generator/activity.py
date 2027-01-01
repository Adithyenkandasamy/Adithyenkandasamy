"""Transform public GitHub events into concise developer timeline entries."""

from __future__ import annotations

from typing import Any


def _short_repo(full_name: str | None) -> str:
    if not full_name:
        return "unknown"
    return full_name.split("/", 1)[-1]


def collect_activity(
    events: list[dict[str, Any]],
    username: str,
    max_items: int = 7,
) -> dict[str, Any]:
    """Parse real public GitHub events into clean timeline items without fabricating events."""
    items: list[dict[str, str]] = []
    seen_keys: set[tuple[str, str, str]] = set()
    owner_prefix = f"{username.lower()}/"

    for ev in events:
        ev_type = ev.get("type") or ""
        repo_full = ((ev.get("repo") or {}).get("name")) or ""
        repo_short = _short_repo(repo_full)
        is_external = bool(repo_full) and not repo_full.lower().startswith(owner_prefix)
        payload = ev.get("payload") or {}
        date_str = (ev.get("created_at") or "")[:10]

        action_label = ""
        detail = repo_full if is_external else repo_short
        kind = "EVENT"

        if ev_type == "PushEvent":
            ref = (payload.get("ref") or "").replace("refs/heads/", "") or "main"
            action_label = f"PUSHED TO {detail} ({ref})"
            kind = "PUSH"
        elif ev_type == "CreateEvent":
            ref_type = (payload.get("ref_type") or "repository").upper()
            if ref_type == "REPOSITORY":
                action_label = f"CREATED REPOSITORY {detail}"
            else:
                ref_name = payload.get("ref") or ""
                action_label = f"CREATED {ref_type} {ref_name} IN {detail}".strip()
            kind = "CREATE"
        elif ev_type == "PullRequestEvent":
            action = (payload.get("action") or "updated").upper()
            if is_external:
                action_label = f"{action} PR IN {detail} (OSS)"
            else:
                action_label = f"{action} PULL REQUEST IN {detail}"
            kind = "PR"
        elif ev_type == "IssuesEvent":
            action = (payload.get("action") or "updated").upper()
            action_label = f"{action} ISSUE IN {detail}"
            kind = "ISSUE"
        elif ev_type == "IssueCommentEvent":
            action_label = f"COMMENTED ON {detail}"
            kind = "COMMENT"
        elif ev_type == "PullRequestReviewEvent":
            action_label = f"REVIEWED PR IN {detail}"
            kind = "REVIEW"
        elif ev_type == "ForkEvent":
            action_label = f"FORKED {repo_full or detail}"
            kind = "FORK"
        elif ev_type == "WatchEvent":
            action_label = f"STARRED {repo_full or detail}"
            kind = "STAR"
        else:
            continue

        dedupe_key = (kind, detail, date_str)
        if dedupe_key in seen_keys:
            continue
        seen_keys.add(dedupe_key)

        items.append(
            {
                "kind": kind,
                "label": action_label,
                "repo": repo_full,
                "date": date_str,
            }
        )
        if len(items) >= max_items:
            break

    return {"available": len(items) > 0, "items": items}
