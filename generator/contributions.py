"""Contribution calendar parsing and streak calculations."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}


def collect_contributions(raw_collection: dict[str, Any] | None, max_weeks: int = 53) -> dict[str, Any]:
    """Process GitHub GraphQL contributionsCollection into matrix + reliable streak stats."""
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
            "total_reviews": None,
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
            entry = {
                "date": day.get("date", ""),
                "count": count,
                "level": level,
            }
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
            if prev_date is not None and (cur_date - prev_date) == timedelta(days=1):
                running += 1
            else:
                running = 1
            longest_streak = max(longest_streak, running)
            prev_date = cur_date
        else:
            running = 0
            prev_date = None

    current_streak = 0
    if days_flat:
        # Standard GitHub streak rule: if the latest day has 0 contributions,
        # check backward from the previous day so today's in-progress 0 doesn't break yesterday's streak.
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

    date_range = None
    if days_flat:
        date_range = f"{days_flat[0]['date']} -> {days_flat[-1]['date']}"

    return {
        "available": True,
        "total_contributions": int(calendar.get("totalContributions") or 0),
        "active_days": active_days,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "total_commits": int(raw_collection.get("totalCommitContributions") or 0),
        "total_prs": int(raw_collection.get("totalPullRequestContributions") or 0),
        "total_issues": int(raw_collection.get("totalIssueContributions") or 0),
        "total_reviews": int(raw_collection.get("totalPullRequestReviewContributions") or 0),
        "weeks": weeks,
        "date_range": date_range,
    }
