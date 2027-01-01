"""Pure plain-ASCII Linux terminal template renderers with strict fixed-width box alignment."""

from __future__ import annotations

import textwrap
from typing import Any

# Standard 76-col inner width (78 chars total with borders) fits cleanly on desktop & mobile GitHub READMEs
BOX_INNER_WIDTH = 74


def _clean(text: Any) -> str:
    return " ".join(str(text or "").split())


def _pad(text: str, width: int) -> str:
    if len(text) > width:
        if width <= 1:
            return text[:width]
        return text[: width - 1] + "…"
    return text.ljust(width)


def ascii_box(title: str, lines: list[str], width: int = BOX_INNER_WIDTH) -> str:
    """Render an exact fixed-width ASCII box (+---[ title ]---+ ... +---+)."""
    header_prefix = f"+--[ {title} ]"
    if len(header_prefix) >= width + 1:
        header_prefix = header_prefix[:width]
    top = header_prefix + ("-" * (width + 1 - len(header_prefix))) + "+"
    bot = "+" + ("-" * width) + "+"
    body = [f"| {_pad(line, width - 2)} |" for line in lines]
    return "\n".join([top, *body, bot])


def _wrap_kv(label: str, value: str, width: int = BOX_INNER_WIDTH - 2) -> list[str]:
    prefix = f"{label}: "
    avail = max(16, width - len(prefix))
    wrapped = textwrap.wrap(_clean(value), width=avail, break_long_words=True) or [""]
    out = [f"{prefix}{wrapped[0]}"]
    indent = " " * len(prefix)
    for cont in wrapped[1:]:
        out.append(f"{indent}{cont}")
    return out


def render_linux_hero(
    profile_cfg: dict[str, Any],
    profile_data: dict[str, Any],
    repos_data: dict[str, Any],
) -> str:
    """Render neofetch-style Linux ASCII hero with Tux art and live GitHub specs."""
    brand = profile_cfg.get("brand") or {}
    username = profile_data.get("username") or "Adithyenkandasamy"
    repos = profile_data.get("public_repos", 0)
    stars = profile_data.get("total_stars", 0)
    followers = profile_data.get("followers", 0)
    active_30d = profile_data.get("active_repos_30d", 0)
    synced_at = profile_data.get("synced_at") or "UTC"

    tux_art = [
        "    .--.      ",
        "   |o_o |     ",
        "   |:_/ |     ",
        "  //   \\ \\    ",
        " (|     | )   ",
        "/'\\_   _/`\\   ",
        "\\___)=(___/   ",
        "              ",
        "  [ LINUX ]   ",
    ]

    info_lines = [
        f"adithyen@linux-dev (~/{username})",
        "--------------------------------------------------",
        "OS       : Linux (Ubuntu / Arch) // Dev Environment",
        "Role     : Software, Backend & Full-Stack Engineer",
        "Focus    : Distributed Systems · Cloud · AI Apps",
        f"GitHub   : {repos} repos · {stars} stars · {followers} followers",
        f"Active   : {active_30d} repos updated in last 30d",
        f"Web      : {brand.get('portfolio_url', 'https://adhii-webpage.vercel.app')}",
        f"Sync UTC : {synced_at}",
    ]

    combined: list[str] = []
    for idx in range(max(len(tux_art), len(info_lines))):
        left = tux_art[idx] if idx < len(tux_art) else " " * 14
        right = info_lines[idx] if idx < len(info_lines) else ""
        combined.append(f"{left}{right}")

    banner = [
        "   _   ___ ___ _____ _  ___   _______ _  _   _  __",
        "  /_\\ |   \\_ _|_   _| || \\ \\ / / ____| \\| | | |/ /",
        " / _ \\| |) | |  | | | __ |\\ V /|  _| | .` | | ' < ",
        "/_/ \\_\\___/___| |_| |_||_| |_| |_____|_|\\_| |_|\\_\\",
        "",
        *combined,
    ]
    return "\n".join(
        [
            "```text",
            ascii_box("tty1 :: neofetch --profile", banner),
            "```",
        ]
    )


def render_linux_about(profile_cfg: dict[str, Any]) -> str:
    dev = profile_cfg.get("developer") or {}
    paragraphs = list(dev.get("about_paragraphs") or [])
    lines = ["$ cat /etc/motd", ""]
    for p in paragraphs:
        lines.extend(textwrap.wrap(_clean(p), width=BOX_INNER_WIDTH - 2))
        lines.append("")
    lines.extend(
        [
            "$ cat ~/.config/interests",
            "  * Backend Engineering     * Distributed Systems",
            "  * Cloud Infrastructure    * AI Applications",
            "  * System Design           * Open Source Software",
        ]
    )
    return "\n".join(["```text", ascii_box("cat /etc/motd", lines), "```"])


def render_linux_stack() -> str:
    lines = [
        "$ tree -L 2 ~/tech-stack",
        "~/tech-stack",
        "├── languages/     -> Python, TypeScript, JavaScript, Java, C++",
        "├── frontend/      -> React, Next.js, Tailwind CSS, HTML, CSS",
        "├── backend/       -> FastAPI, Node.js, REST APIs, WebSockets",
        "├── databases/     -> PostgreSQL, Redis, MongoDB, MySQL, Supabase",
        "└── cloud_devops/  -> Microsoft Azure, Docker, Kubernetes, GitHub Actions, Linux",
    ]
    return "\n".join(["```text", ascii_box("tree ~/tech-stack", lines), "```"])


def render_linux_languages_and_snapshot(
    profile_data: dict[str, Any],
    lang_data: dict[str, Any],
) -> str:
    recent = [r["name"] for r in (profile_data.get("recent_repos_list") or [])[:4]]
    lines = [
        "$ gh-telemetry --snapshot",
        f"  PUBLIC REPOS  : {profile_data.get('public_repos', 0)}",
        f"  TOTAL STARS   : {profile_data.get('total_stars', 0)}",
        f"  FOLLOWERS     : {profile_data.get('followers', 0)}",
        f"  UPDATED (30D) : {profile_data.get('active_repos_30d', 0)}",
    ]
    if recent:
        lines.append(f"  RECENT REPOS  : {', '.join(recent)}")
    lines.append("")
    lines.append("$ cloc --summary --by-bytes")

    langs = list(lang_data.get("languages") or [])
    if not lang_data.get("available") or not langs:
        lines.append("  (language byte summary unavailable)")
    else:
        for item in langs:
            name = _pad(str(item["name"]), 17)
            pct = float(item["percent"])
            blocks = max(1, min(24, round((pct / 100.0) * 24)))
            bar = "#" * blocks + "-" * (24 - blocks)
            lines.append(f"  {name} [{bar}] {pct:5.1f}%")

    return "\n".join(["```text", ascii_box("system telemetry", lines), "```"])


def render_linux_projects(repos_data: dict[str, Any]) -> str:
    projects = list(repos_data.get("featured_projects") or [])
    lines = ["$ ls -la ~/projects/featured", ""]

    for idx, proj in enumerate(projects, 1):
        name = _clean(proj.get("name"))
        lang = _clean(proj.get("primary_language") or "N/A")
        stack = ", ".join(proj.get("technologies") or [])
        desc = _clean(proj.get("description"))
        repo = proj.get("repo")
        if proj.get("is_live") and repo:
            status = f"github.com/{repo} | ★{proj.get('stars', 0)} forks:{proj.get('forks', 0)} upd:{proj.get('updated_at', '—')}"
        else:
            status = "status: private / configurable"

        lines.append(f"[{idx:02d}] {name} ({lang})")
        for d_line in textwrap.wrap(desc, width=BOX_INNER_WIDTH - 7):
            lines.append(f"     {d_line}")
        for feat in (proj.get("verified_features") or [])[:2]:
            lines.extend(_wrap_kv("     - feat", feat, width=BOX_INNER_WIDTH - 2))
        lines.extend(_wrap_kv("     - stack", stack, width=BOX_INNER_WIDTH - 2))
        lines.append(f"     - src  : {status}")
        if idx < len(projects):
            lines.append("")

    link_parts: list[str] = []
    for proj in projects:
        if proj.get("url"):
            link_parts.append(f"[{proj['name']}]({proj['url']})")
        else:
            link_parts.append(f"**{proj['name']}** *(private)*")

    return "\n".join(
        [
            "```text",
            ascii_box("ls -la ~/projects", lines),
            "```",
            "",
            "**Repositories:** " + " · ".join(link_parts),
        ]
    )


def render_linux_weekly_ai(weekly_data: dict[str, Any]) -> str:
    repos = ", ".join(weekly_data.get("repositories") or []) or "none recorded"
    techs = ", ".join(weekly_data.get("technologies") or []) or "none detected"

    lines = [
        "$ journalctl -u weekly-ai-dispatch --since '7 days ago'",
        f"WINDOW   : {weekly_data.get('window_start', '')} -> {weekly_data.get('window_end', '')}",
        f"PROVIDER : {weekly_data.get('provider', 'DETERMINISTIC FALLBACK')}",
        "",
        *_wrap_kv("WORKED ON", weekly_data.get("worked_on") or ""),
        *_wrap_kv("REPOS    ", repos),
        *_wrap_kv("TECH     ", techs),
        *_wrap_kv("ACTIVITY ", weekly_data.get("important_activity") or ""),
        *_wrap_kv("AI NOTE  ", weekly_data.get("ai_observation") or ""),
        *_wrap_kv("NEXT STEP", weekly_data.get("learning_direction") or ""),
    ]
    return "\n".join(["```text", ascii_box("weekly-ai-dispatch.log", lines), "```"])


def render_linux_activity(activity_data: dict[str, Any]) -> str:
    items = list(activity_data.get("items") or [])
    lines = ["$ tail -n 7 /var/log/github-events.log", ""]
    if not items:
        lines.append("  (no recent public events logged)")
    else:
        for item in items[:7]:
            dt = item.get("date") or "—"
            kind = _pad(str(item.get("kind") or "EVENT"), 7)
            label = _clean(item.get("label") or "")
            lines.append(f"  [{dt}] [{kind}] {label}")

    return "\n".join(["```text", ascii_box("/var/log/github-events.log", lines), "```"])
