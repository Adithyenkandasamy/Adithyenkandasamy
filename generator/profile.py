"""Collect real-time GitHub profile metrics, uptime, LOC stats, and avatar ASCII art."""

from __future__ import annotations

import io
import json
from collections import deque
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from PIL import Image, ImageEnhance, ImageFilter

LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}


def compute_uptime(start_iso: str | None, now_dt: datetime | None = None) -> str:
    """Compute human-readable 'X years, Y months, Z days' uptime from an ISO date."""
    now_dt = now_dt or datetime.now(timezone.utc)
    if not start_iso:
        return "active"
    try:
        start = date.fromisoformat(start_iso[:10])
    except ValueError:
        return "active"
    end = now_dt.date()
    if end < start:
        return "0 days"

    years = end.year - start.year
    months = end.month - start.month
    days = end.day - start.day
    if days < 0:
        months -= 1
        prev_month_last_day = (end.replace(day=1) - date.resolution).day
        days += prev_month_last_day
    if months < 0:
        years -= 1
        months += 12

    parts = []
    if years:
        parts.append(f"{years} year{'s' if years != 1 else ''}")
    if months:
        parts.append(f"{months} month{'s' if months != 1 else ''}")
    parts.append(f"{days} day{'s' if days != 1 else ''}")
    return ", ".join(parts)


def avatar_bytes_to_ascii(raw_bytes: bytes, width: int = 56, height: int = 38) -> list[str]:
    """Convert GitHub profile avatar image into clean background-removed ASCII art lines."""
    data = avatar_bytes_to_colored_ascii(raw_bytes, width=width, height=height)
    return [row["text"] for row in data["rows"]]


def avatar_bytes_to_colored_ascii(raw_bytes: bytes, width: int = 56, height: int = 38) -> dict[str, Any]:
    """Convert GitHub avatar into background-removed, edge-sharpened colored ASCII grid."""
    img = Image.open(io.BytesIO(raw_bytes)).convert("RGBA")
    w0, h0 = img.size
    px0 = img.load()
    bg = px0[0, 0][:3]
    visited = bytearray(w0 * h0)
    q: deque[tuple[int, int]] = deque([(0, 0), (w0 - 1, 0), (0, h0 - 1), (w0 - 1, h0 - 1)])
    for sx, sy in list(q):
        visited[sy * w0 + sx] = 1

    while q:
        x, y = q.popleft()
        r, g, b, _ = px0[x, y]
        if ((r - bg[0]) ** 2 + (g - bg[1]) ** 2 + (b - bg[2]) ** 2) ** 0.5 > 48:
            continue
        px0[x, y] = (0, 0, 0, 0)
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w0 and 0 <= ny < h0:
                idx = ny * w0 + nx
                if not visited[idx]:
                    visited[idx] = 1
                    q.append((nx, ny))

    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)

    small = img.resize((width, height), Image.Resampling.LANCZOS)
    rgb_img = ImageEnhance.Color(small.convert("RGB")).enhance(1.15)
    gray = ImageEnhance.Contrast(
        rgb_img.convert("L").filter(ImageFilter.UnsharpMask(radius=1.0, percent=150, threshold=2))
    ).enhance(1.25)

    # Solid dense characters so color carries shading cleanly without sparse dot gaps
    ramp = ".:=*#%@WM"
    spx = small.load()
    rpx = rgb_img.load()
    gpx = gray.load()

    rows: list[dict[str, Any]] = []
    for y in range(height):
        chars: list[str] = []
        colors: list[str] = []
        for x in range(width):
            _, _, _, a = spx[x, y]
            if a < 110:
                chars.append(" ")
                colors.append("")
            else:
                v = gpx[x, y]
                r, g, b = rpx[x, y]
                # Use dense characters (#, %, @, W, M) across mid/dark features too for solid face/hair/bowtie
                idx = max(4, min(len(ramp) - 1, (v * len(ramp)) // 256))
                ch = ramp[idx]
                chars.append(ch)
                colors.append(f"{r:02x}{g:02x}{b:02x}")
        rows.append({"text": "".join(chars), "colors": colors})

    return {"width": width, "height": height, "rows": rows}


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
    gql_overview: dict[str, Any] | None = None,
    loc_stats: dict[str, Any] | None = None,
    avatar_ascii_path: Path | None = None,
    avatar_bytes: bytes | None = None,
) -> dict[str, Any]:
    """Assemble data/profile.json with real GitHub counts, LOC, uptime, and avatar ASCII."""
    gh_cfg = profile_cfg.get("github") or {}
    neo_cfg = profile_cfg.get("neofetch") or {}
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

    created_at = (neo_cfg.get("uptime_since") or (gql_overview or {}).get("createdAt") or (user or {}).get("created_at"))
    uptime_str = compute_uptime(created_at, now)

    contributed_to = ((gql_overview or {}).get("repositoriesContributedTo") or {}).get("totalCount")
    total_commits = (loc_stats or {}).get("total_commits")
    if total_commits is None and contributions.get("available"):
        total_commits = contributions.get("total_commits")

    if avatar_bytes and avatar_ascii_path is not None:
        colored_data = avatar_bytes_to_colored_ascii(avatar_bytes)
        avatar_ascii_path.parent.mkdir(parents=True, exist_ok=True)
        avatar_ascii_path.write_text(
            "\n".join(row["text"] for row in colored_data["rows"]) + "\n",
            encoding="utf-8",
        )
        colored_json_path = avatar_ascii_path.with_suffix(".json")
        colored_json_path.write_text(json.dumps(colored_data), encoding="utf-8")

    return {
        "username": username,
        "name": dev_cfg.get("name") or "Adithyen K",
        "github_url": (user or {}).get("html_url") or f"https://github.com/{username}",
        "created_at": created_at,
        "uptime": uptime_str,
        "public_repos": int(user["public_repos"]) if user and user.get("public_repos") is not None else len(repos),
        "contributed_repos": int(contributed_to) if contributed_to is not None else None,
        "followers": int(user["followers"]) if user and user.get("followers") is not None else None,
        "following": int(user["following"]) if user and user.get("following") is not None else None,
        "total_stars": sum(int(r.get("stars") or 0) for r in repos) if repos else None,
        "total_forks": sum(int(r.get("forks") or 0) for r in repos) if repos else None,
        "active_repos_30d": active_repos_30d if repos else None,
        "total_commits": total_commits,
        "loc": loc_stats or {"available": False},
        "contributions": contributions,
        "synced_at": now.strftime("%Y-%m-%d %H:%M UTC"),
    }
