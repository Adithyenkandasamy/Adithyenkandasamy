"""Render clean GitHub Dark & Light neofetch-style terminal SVGs without portrait art."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from renderer.common import esc

THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "bg": "#161b22",
        "border": "#30363d",
        "header": "#c9d1d9",
        "muted": "#8b949e",
        "dots": "#484f58",
        "key": "#e3b341",
        "val": "#79c0ff",
        "add": "#3fb950",
        "del": "#f85149",
    },
    "light": {
        "bg": "#f6f8fa",
        "border": "#d0d7de",
        "header": "#24292f",
        "muted": "#57606a",
        "dots": "#8c959f",
        "key": "#9a6700",
        "val": "#0969da",
        "add": "#1a7f37",
        "del": "#cf222e",
    },
}

COLS = 82
FONT_STACK = "ui-monospace, 'SFMono-Regular', 'JetBrains Mono', 'Fira Code', Menlo, Monaco, Consolas, monospace"


def _fmt(val: int | None) -> str:
    return f"{val:,}" if val is not None else "N/A"


def _dotted_row(x: int, y: float, key: str, value: str, t: dict[str, str], total_cols: int = COLS) -> str:
    prefix_len = 2 + len(key) + 2
    dot_count = max(2, total_cols - prefix_len - len(value) - 1)
    dots = "." * dot_count
    return (
        f'<text x="{x}" y="{y:.1f}" font-family="{esc(FONT_STACK)}" font-size="14.5" xml:space="preserve">'
        f'<tspan fill="{t["muted"]}">. </tspan>'
        f'<tspan fill="{t["key"]}" font-weight="600">{esc(key)}:</tspan>'
        f'<tspan fill="{t["dots"]}"> {dots} </tspan>'
        f'<tspan fill="{t["val"]}">{esc(value)}</tspan>'
        f"</text>"
    )


def _header_row(x: int, y: float, title: str, t: dict[str, str], leading: str = "", total_cols: int = COLS) -> str:
    lead = f"{leading} " if leading else ""
    dashes = "-" * max(4, total_cols - len(lead) - len(title) - 1)
    return (
        f'<text x="{x}" y="{y:.1f}" font-family="{esc(FONT_STACK)}" font-size="14.5" xml:space="preserve">'
        f'<tspan fill="{t["muted"]}">{esc(lead)}</tspan>'
        f'<tspan fill="{t["header"]}" font-weight="700">{esc(title)} </tspan>'
        f'<tspan fill="{t["dots"]}">{dashes}</tspan>'
        f"</text>"
    )


def _blank_dot_row(x: int, y: float, t: dict[str, str]) -> str:
    return (
        f'<text x="{x}" y="{y:.1f}" font-family="{esc(FONT_STACK)}" font-size="14.5" fill="{t["muted"]}" xml:space="preserve">.</text>'
    )


def render_neofetch_svg(
    profile_cfg: dict[str, Any],
    profile_data: dict[str, Any],
    avatar_ascii_path: Path | None = None,
    mode: str = "dark",
) -> str:
    """Render clean full-width GitHub Dark or Light neofetch SVG card."""
    del avatar_ascii_path  # Portrait image removed per user preference
    t = THEMES.get(mode, THEMES["dark"])
    neo = profile_cfg.get("neofetch") or {}
    contact = neo.get("contact") or {}

    w, h = 820, 540
    left_x = 36

    rows: list[str] = []
    ry = 44.0
    step = 21.8

    header_name = neo.get("header") or f"{profile_data.get('username', 'adithyen')}@linux"
    rows.append(_header_row(left_x, ry, header_name, t))
    ry += step

    top_items = [
        ("OS", neo.get("os") or "Linux, Windows"),
        ("Uptime", profile_data.get("uptime") or "active"),
        ("Role", neo.get("role") or "Software & Backend Engineer"),
        ("Focus", neo.get("focus") or "Distributed Systems & AI"),
        ("IDE", neo.get("ide") or "VS Code, Antigravity"),
    ]
    for k, v in top_items:
        rows.append(_dotted_row(left_x, ry, k, str(v), t))
        ry += step

    rows.append(_blank_dot_row(left_x, ry, t))
    ry += step

    lang_items = [
        ("Languages.Programming", neo.get("languages_programming") or "Python, TypeScript, Java, C++"),
        ("Languages.Frontend", neo.get("languages_frontend") or "React, Next.js, Tailwind"),
        ("Languages.Backend", neo.get("languages_backend") or "FastAPI, Node.js, Postgres"),
        ("Cloud.DevOps", neo.get("cloud_devops") or "Azure, Docker, K8s, Linux"),
    ]
    for k, v in lang_items:
        rows.append(_dotted_row(left_x, ry, k, str(v), t))
        ry += step

    rows.append(_blank_dot_row(left_x, ry, t))
    ry += step

    rows.append(_header_row(left_x, ry, "Contact", t, leading="-"))
    ry += step
    for k, v in list(contact.items())[:3]:
        rows.append(_dotted_row(left_x, ry, str(k), str(v), t))
        ry += step

    rows.append(_blank_dot_row(left_x, ry, t))
    ry += step

    rows.append(_header_row(left_x, ry, "GitHub Stats", t, leading="-"))
    ry += step

    repos_val = _fmt(profile_data.get("public_repos"))
    contrib_val = _fmt(profile_data.get("contributed_repos"))
    stars_val = _fmt(profile_data.get("total_stars"))
    left_mid = 48
    left_fixed_1 = len(". Repos: ") + 2 + len(repos_val) + len(f" {{Contributed: {contrib_val}}}")
    left_dots_1 = "." * max(2, left_mid - left_fixed_1)
    right_dots_1 = "." * max(2, COLS - left_mid - len(" | Stars: ") - len(stars_val) - 1)
    rows.append(
        f'<text x="{left_x}" y="{ry:.1f}" font-family="{esc(FONT_STACK)}" font-size="14.5" xml:space="preserve">'
        f'<tspan fill="{t["muted"]}">. </tspan>'
        f'<tspan fill="{t["key"]}" font-weight="600">Repos:</tspan>'
        f'<tspan fill="{t["dots"]}"> {left_dots_1} </tspan>'
        f'<tspan fill="{t["val"]}">{esc(repos_val)} </tspan>'
        f'<tspan fill="{t["muted"]}">{{</tspan><tspan fill="{t["key"]}">Contributed:</tspan><tspan fill="{t["val"]}"> {esc(contrib_val)}</tspan><tspan fill="{t["muted"]}">}}</tspan>'
        f'<tspan fill="{t["muted"]}"> | </tspan>'
        f'<tspan fill="{t["key"]}" font-weight="600">Stars:</tspan>'
        f'<tspan fill="{t["dots"]}"> {right_dots_1} </tspan>'
        f'<tspan fill="{t["val"]}">{esc(stars_val)}</tspan>'
        f"</text>"
    )
    ry += step

    commits_val = _fmt(profile_data.get("total_commits"))
    followers_val = _fmt(profile_data.get("followers"))
    left_dots_2 = "." * max(2, left_mid - len(". Commits: ") - len(commits_val) - 2)
    right_dots_2 = "." * max(2, COLS - left_mid - len(" | Followers: ") - len(followers_val) - 1)
    rows.append(
        f'<text x="{left_x}" y="{ry:.1f}" font-family="{esc(FONT_STACK)}" font-size="14.5" xml:space="preserve">'
        f'<tspan fill="{t["muted"]}">. </tspan>'
        f'<tspan fill="{t["key"]}" font-weight="600">Commits:</tspan>'
        f'<tspan fill="{t["dots"]}"> {left_dots_2} </tspan>'
        f'<tspan fill="{t["val"]}">{esc(commits_val)}</tspan>'
        f'<tspan fill="{t["muted"]}"> | </tspan>'
        f'<tspan fill="{t["key"]}" font-weight="600">Followers:</tspan>'
        f'<tspan fill="{t["dots"]}"> {right_dots_2} </tspan>'
        f'<tspan fill="{t["val"]}">{esc(followers_val)}</tspan>'
        f"</text>"
    )
    ry += step

    loc = profile_data.get("loc") or {}
    if loc.get("available"):
        net_s = _fmt(loc.get("net_loc"))
        add_s = _fmt(loc.get("additions"))
        del_s = _fmt(loc.get("deletions"))
        loc_text_len = len(f"{net_s} ( {add_s}++, {del_s}-- )")
        loc_dots = "." * max(2, COLS - len(". Lines of Code on GitHub: ") - loc_text_len - 1)
        rows.append(
            f'<text x="{left_x}" y="{ry:.1f}" font-family="{esc(FONT_STACK)}" font-size="14.5" xml:space="preserve">'
            f'<tspan fill="{t["muted"]}">. </tspan>'
            f'<tspan fill="{t["key"]}" font-weight="600">Lines of Code on GitHub:</tspan>'
            f'<tspan fill="{t["dots"]}"> {loc_dots} </tspan>'
            f'<tspan fill="{t["val"]}">{esc(net_s)} </tspan>'
            f'<tspan fill="{t["muted"]}">( </tspan>'
            f'<tspan fill="{t["add"]}" font-weight="600">{esc(add_s)}++</tspan>'
            f'<tspan fill="{t["muted"]}">, </tspan>'
            f'<tspan fill="{t["del"]}" font-weight="600">{esc(del_s)}--</tspan>'
            f'<tspan fill="{t["muted"]}"> )</tspan>'
            f"</text>"
        )
    else:
        rows.append(_dotted_row(left_x, ry, "Lines of Code on GitHub", "token required", t))

    synced_at = profile_data.get("synced_at") or ""
    footer_sync = f'<text x="{w - 32}" y="{h - 16}" text-anchor="end" fill="{t["dots"]}" font-family="{esc(FONT_STACK)}" font-size="10.5">last synced: {esc(synced_at)}</text>'

    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="adithyen@kandasamy neofetch">',
            f'  <title>adithyen@kandasamy neofetch</title>',
            f'  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="10" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.2" />',
            *["  " + r for r in rows],
            "  " + footer_sync,
            "</svg>",
        ]
    )
