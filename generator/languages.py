"""Aggregate proportional language byte statistics into data/languages.json."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from typing import Any

from generator.github_client import GitHubClient


def collect_languages_dataset(
    client: GitHubClient,
    repos: list[dict[str, Any]],
    max_items: int = 6,
    include_forks: bool = False,
    exclude_languages: list[str] | None = None,
) -> dict[str, Any]:
    excluded = {lang.lower() for lang in (exclude_languages or [])}
    totals: dict[str, int] = defaultdict(int)
    candidates = [r for r in repos if include_forks or not r.get("is_fork")]
    rest_fetched = 0

    for repo in candidates:
        lang_map = repo.get("languages")
        if lang_map is None:
            if rest_fetched >= 25:
                continue
            full_name = repo.get("name_with_owner")
            if not full_name:
                continue
            lang_map = client.get_repo_languages(full_name)
            rest_fetched += 1
        for lang_name, byte_count in (lang_map or {}).items():
            if lang_name.lower() in excluded:
                continue
            if int(byte_count) > 0:
                totals[lang_name] += int(byte_count)

    grand_total = sum(totals.values())
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    if grand_total <= 0:
        return {
            "available": False,
            "total_bytes": 0,
            "repo_count": len(candidates),
            "languages": [],
            "synced_at": now_str,
        }

    sorted_langs = sorted(totals.items(), key=lambda x: x[1], reverse=True)
    max_named = max(1, max_items - 1) if len(sorted_langs) > max_items else max_items
    items = [
        {"name": name, "bytes": b, "percent": round((b / grand_total) * 100.0, 1)}
        for name, b in sorted_langs[:max_named]
    ]
    rem = sum(b for _, b in sorted_langs[max_named:])
    if rem > 0:
        items.append({"name": "Other", "bytes": rem, "percent": round((rem / grand_total) * 100.0, 1)})

    return {
        "available": True,
        "total_bytes": grand_total,
        "repo_count": len(candidates),
        "languages": items,
        "synced_at": now_str,
    }
