"""Collect profile statistics and GraphQL contribution metrics into data/profile.json."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from typing import Any

LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}


def parse_contributions(raw_collection: dict[str, Any] | None, max_weeks: int = 53) -> dict[str, Any]:
    if not raw_collection:
        return {
            "available": False,
            "total_contributions": None,
            "active_days": None,
            "current_streak": None,
            "longest_streak": None,
            "total_commits": None,
            "total_prs": None,
            "total_issues": None,
            "weeks": [],
            "date_range": None,
        }

    calendar = raw_collection.get("contributionCalendar") or {}
    raw_weeks = calendar.get("weeks") or []
    if max_weeks > 0 and len(raw_weeks) > max_weeks:
        raw_weeks = raw_weeks[-max_weeks:]

    weeks: list[list[dict[str, Any]]] = []
    days_flat: list[dict[str, Any]] = []
    for week in raw_weeks:
        parsed_week: list[dict[str, Any]] = []
        for day in week.get("contributionDays") or []:
            count = int(day.get("contributionCount") or 0)
            level = LEVEL_MAP.get(day.get("contributionLevel", "NONE"), 0)
            if count > 0 and level == 0:
                level = 1
            entry = {"date": day.get("date", ""), "count": count, "level": level}
            parsed_week.append(entry)
            if entry["date"]:
                days_flat.append(entry)
        if parsed_week:
            weeks.append(parsed_week)

    days_flat.sort(key=lambda d: d["date"])
    active_days = sum(1 for d in days_flat if d["count"] > 0)

    longest_streak = 0
    running = 0
    prev_date: date | None = None
    for d in days_flat:
        try:
            cur_date = date.fromisoformat(d["date"])
        except ValueError:
            continue
        if d["count"] > 0:
            running = running + 1 if prev_date is not None and (cur_date - prev_date) == timedelta(days=1) else 1
            longest_streak = max(longest_streak, running)
            prev_date = cur_date
        else:
            running = 0
            prev_date = None

    current_streak = 0
    if days_flat:
        idx = len(days_flat) - 1
        if days_flat[idx]["count"] == 0 and idx > 0:
            idx -= 1
        expected: date | None = None
        while idx >= 0:
            d = days_flat[idx]
            try:
                cur_date = date.fromisoformat(d["date"])
            except ValueError:
                break
            if d["count"] <= 0:
                break
            if expected is None or cur_date == expected:
                current_streak += 1
                expected = cur_date - timedelta(days=1)
                idx -= 1
            else:
                break

    date_range = f"{days_flat[0]['date']} -> {days_flat[-1]['date']}" if days_flat else None
    return {
        "available": True,
        "total_contributions": int(calendar.get("totalContributions") or 0),
        "active_days": active_days,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "total_commits": int(raw_collection.get("totalCommitContributions") or 0),
        "total_prs": int(raw_collection.get("totalPullRequestContributions") or 0),
        "total_issues": int(raw_collection.get("totalIssueContributions") or 0),
        "weeks": weeks,
        "date_range": date_range,
    }


def collect_profile_dataset(
    profile_cfg: dict[str, Any],
    user: dict[str, Any] | None,
    repos: list[dict[str, Any]],
    contributions: dict[str, Any],
) -> dict[str, Any]:
    """Assemble data/profile.json structure with real GitHub metrics and sync timestamp."""
    gh_cfg = profile_cfg.get("github") or {}
    dev_cfg = profile_cfg.get("developer") or {}
    username = gh_cfg.get("username") or "Adithyenkandasamy"
    now = datetime.now(timezone.utc)

    active_repos_30d = 0
    for repo in repos:
        ts = repo.get("pushed_at") or repo.get("updated_at") or ""
        if ts:
            try:
                dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
                if (now - dt).days <= 30:
                    active_repos_30d += 1
            except ValueError:
                pass

    return {
        "username": username,
        "name": dev_cfg.get("name") or "Adithyen K",
        "github_url": (user or {}).get("html_url") or f"https://github.com/{username}",
        "public_repos": int(user["public_repos"]) if user and user.get("public_repos") is not None else len(repos),
        "followers": int(user["followers"]) if user and user.get("followers") is not None else None,
        "following": int(user["following"]) if user and user.get("following") is not None else None,
        "total_stars": sum(int(r.get("stars") or 0) for r in repos) if repos else None,
        "total_forks": sum(int(r.get("forks") or 0) for r in repos) if repos else None,
        "active_repos_30d": active_repos_30d if repos else None,
        "contributions": contributions,
        "synced_at": now.strftime("%Y-%m-%d %H:%M UTC"),
    }
