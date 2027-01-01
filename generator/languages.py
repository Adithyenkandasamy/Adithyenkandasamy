"""Calculate programming language distribution from actual GitHub repository byte counts."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from generator.github_client import GitHubClient


def collect_languages(
    client: GitHubClient,
    repos: list[dict[str, Any]],
    max_items: int = 6,
    include_forks: bool = False,
    exclude_languages: list[str] | None = None,
) -> dict[str, Any]:
    """Aggregate repository language byte counts and compute exact percentages."""
    excluded = {lang.lower() for lang in (exclude_languages or [])}
    totals: dict[str, int] = defaultdict(int)

    candidates = [r for r in repos if include_forks or not r.get("is_fork")]
    rest_fetched = 0

    for repo in candidates:
        lang_map = repo.get("languages")
        if lang_map is None:
            # Unauthenticated REST fallback: cap per-repo /languages calls to stay well within rate limits.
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
    if grand_total <= 0:
        return {"available": False, "total_bytes": 0, "languages": []}

    sorted_langs = sorted(totals.items(), key=lambda item: item[1], reverse=True)
    max_named = max(1, max_items - 1) if len(sorted_langs) > max_items else max_items

    items: list[dict[str, Any]] = []
    for name, byte_count in sorted_langs[:max_named]:
        items.append(
            {
                "name": name,
                "bytes": byte_count,
                "percent": round((byte_count / grand_total) * 100.0, 1),
            }
        )

    remainder_bytes = sum(b for _, b in sorted_langs[max_named:])
    if remainder_bytes > 0:
        items.append(
            {
                "name": "Other",
                "bytes": remainder_bytes,
                "percent": round((remainder_bytes / grand_total) * 100.0, 1),
            }
        )

    return {
        "available": True,
        "total_bytes": grand_total,
        "languages": items,
        "repo_count": len(candidates),
    }
