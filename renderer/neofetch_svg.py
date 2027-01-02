"""Render GitHub Dark & Light neofetch-style terminal SVGs with colored high-res ASCII portrait."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from renderer.common import esc

THEMES: dict[str, dict[str, str]] = {
    "dark": {
        "bg": "#161b22",
        "border": "#30363d",
        "ascii": "#c9d1d9",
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
        "ascii": "#24292f",
        "header": "#24292f",
        "muted": "#57606a",
        "dots": "#8c959f",
        "key": "#9a6700",
        "val": "#0969da",
        "add": "#1a7f37",
        "del": "#cf222e",
    },
}

RIGHT_COLS = 66
FONT_STACK = "ui-monospace, 'SFMono-Regular', 'JetBrains Mono', 'Fira Code', Menlo, Monaco, Consolas, monospace"

FALLBACK_AVATAR_ASCII = [
    "                 ....                   ",
    "              :::.... ...::.            ",
    "             -=:       .--:.:.          ",
    "            =+=   .     .::-. :.        ",
    "           =+=  *@@%*=:.    . .:        ",
    "          :*+--@@@%@@@@#+=-   .-        ",
    "          .*+#@*.   -+:...::  --        ",
    "           +=**     #%    +-  --        ",
    "           =::%-  :*%%=   :=  -:        ",
    "           ==+@@%#%+::-+=-+=  =.        ",
    "           =#*@@@#**-:.-##*= :=         ",
    "           =%*@@@+++---.+*+-=#-         ",
    "           :@%%##@@#-=#*===-=#.         ",
    "            =#@#**+=-=+=-=-+%=          ",
    "             .%#+=-------=+=:           ",
    "             :%#+==-===---*             ",
    "            :%@@@@@=-==:.+*             ",
    "      ....:=@@+:=#@+-=:-#@%             ",
    "    :=*%@@@@@%:.  --.:=*+=+=            ",
    "     :=*%@@@@%+-   ....   :#            ",
    "      :=+#@@@%#*+*#@#-.    %%=.         ",
    "       .-=*#%@@@@@@@@@@#+=-*%#+-.       ",
    "         .-=+*#%@@@@@@@@@%#++=-.        ",
    "           .:-==++*****++==-:.          ",
    "               ..:::::::..              ",
]


def _fmt(val: int | None) -> str:
    return f"{val:,}" if val is not None else "N/A"


def _adapt_hex_for_mode(hex_rgb: str, mode: str) -> str:
    r = int(hex_rgb[0:2], 16)
    g = int(hex_rgb[2:4], 16)
    b = int(hex_rgb[4:6], 16)
    if mode == "dark":
        # Lift very dark shadows slightly so hair/shades remain crisp against #161b22
        luma = 0.299 * r + 0.587 * g + 0.114 * b
        if luma < 72:
            boost = 72 - luma
            r = min(255, int(r + boost * 0.85))
            g = min(255, int(g + boost * 0.88))
            b = min(255, int(b + boost * 0.95))
    else:
        # Darken bright white highlights slightly so white jacket stays visible on #f6f8fa
        luma = 0.299 * r + 0.587 * g + 0.114 * b
        if luma > 145:
            scale = 145 / luma
            r = int(r * scale)
            g = int(g * scale)
            b = int(b * scale)
    return f"#{r:02x}{g:02x}{b:02x}"


def _render_colored_ascii_lines(
    avatar_ascii_path: Path,
    left_x: int,
    start_y: float,
    t: dict[str, str],
    mode: str,
) -> list[str]:
    json_path = avatar_ascii_path.with_suffix(".json")
    if json_path.exists():
        try:
            payload = json.loads(json_path.read_text(encoding="utf-8"))
            rows = payload.get("rows") or []
            out: list[str] = []
            # 38 rows * 13.0px = 494px -> fits cleanly from y=44 to y=525
            ay = start_y
            for row in rows[:38]:
                text = row.get("text") or ""
                colors = row.get("colors") or []
                if not text.strip():
                    ay += 13.0
                    continue
                # Group consecutive runs of similar quantized color to keep SVG lightweight
                runs: list[tuple[str, str]] = []
                cur_col = ""
                cur_buf: list[str] = []
                for ch, col in zip(text, colors):
                    if ch == " " or not col:
                        c_key = ""
                    else:
                        # Quantize to 4-bit per channel for compact runs while keeping rich color
                        qr = (int(col[0:2], 16) // 16) * 16 + 8
                        qg = (int(col[2:4], 16) // 16) * 16 + 8
                        qb = (int(col[4:6], 16) // 16) * 16 + 8
                        c_key = _adapt_hex_for_mode(f"{min(255, qr):02x}{min(255, qg):02x}{min(255, qb):02x}", mode)
                    if c_key == cur_col:
                        cur_buf.append(ch)
                    else:
                        if cur_buf:
                            runs.append((cur_col, "".join(cur_buf)))
                        cur_col = c_key
                        cur_buf = [ch]
                if cur_buf:
                    runs.append((cur_col, "".join(cur_buf)))

                tspans = []
                for c_hex, seg in runs:
                    if not c_hex:
                        tspans.append(esc(seg))
                    else:
                        tspans.append(f'<tspan fill="{c_hex}">{esc(seg)}</tspan>')
                out.append(
                    f'<text x="{left_x}" y="{ay:.1f}" font-family="{esc(FONT_STACK)}" font-size="9.6" font-weight="600" xml:space="preserve">{"".join(tspans)}</text>'
                )
                ay += 13.0
            return out
        except (OSError, json.JSONDecodeError):
            pass

    lines = (
        avatar_ascii_path.read_text(encoding="utf-8").splitlines()
        if avatar_ascii_path.exists()
        else list(FALLBACK_AVATAR_ASCII)
    )
    out_mono: list[str] = []
    ay = start_y
    for line in lines[:26]:
        out_mono.append(
            f'<text x="{left_x}" y="{ay:.1f}" fill="{t["ascii"]}" font-family="{esc(FONT_STACK)}" font-size="13.5" xml:space="preserve">{esc(line)}</text>'
        )
        ay += 19.2
    return out_mono


def _dotted_row(x: int, y: float, key: str, value: str, t: dict[str, str], total_cols: int = RIGHT_COLS) -> str:
    prefix_len = 2 + len(key) + 2
    dot_count = max(2, total_cols - prefix_len - len(value) - 1)
    dots = "." * dot_count
    return (
        f'<text x="{x}" y="{y:.1f}" font-family="{esc(FONT_STACK)}" font-size="13.5" xml:space="preserve">'
        f'<tspan fill="{t["muted"]}">. </tspan>'
        f'<tspan fill="{t["key"]}" font-weight="600">{esc(key)}:</tspan>'
        f'<tspan fill="{t["dots"]}"> {dots} </tspan>'
        f'<tspan fill="{t["val"]}">{esc(value)}</tspan>'
        f"</text>"
    )


def _header_row(x: int, y: float, title: str, t: dict[str, str], leading: str = "", total_cols: int = RIGHT_COLS) -> str:
    lead = f"{leading} " if leading else ""
    dashes = "-" * max(4, total_cols - len(lead) - len(title) - 1)
    return (
        f'<text x="{x}" y="{y:.1f}" font-family="{esc(FONT_STACK)}" font-size="13.5" xml:space="preserve">'
        f'<tspan fill="{t["muted"]}">{esc(lead)}</tspan>'
        f'<tspan fill="{t["header"]}" font-weight="700">{esc(title)} </tspan>'
        f'<tspan fill="{t["dots"]}">{dashes}</tspan>'
        f"</text>"
    )


def _blank_dot_row(x: int, y: float, t: dict[str, str]) -> str:
    return (
        f'<text x="{x}" y="{y:.1f}" font-family="{esc(FONT_STACK)}" font-size="13.5" fill="{t["muted"]}" xml:space="preserve">.</text>'
    )


def render_neofetch_svg(
    profile_cfg: dict[str, Any],
    profile_data: dict[str, Any],
    avatar_ascii_path: Path,
    mode: str = "dark",
) -> str:
    """Render GitHub Dark or Light neofetch SVG card with high-res colored ASCII portrait."""
    t = THEMES.get(mode, THEMES["dark"])
    neo = profile_cfg.get("neofetch") or {}
    contact = neo.get("contact") or {}

    w, h = 960, 560
    left_x = 28
    right_x = 384

    ascii_svg = _render_colored_ascii_lines(avatar_ascii_path, left_x, 44.0, t, mode)

    rows: list[str] = []
    ry = 44.0
    step = 21.8

    header_name = neo.get("header") or f"{profile_data.get('username', 'adithyen')}@linux"
    rows.append(_header_row(right_x, ry, header_name, t))
    ry += step

    top_items = [
        ("OS", neo.get("os") or "Linux, Windows"),
        ("Uptime", profile_data.get("uptime") or "active"),
        ("Role", neo.get("role") or "Software & Backend Engineer"),
        ("Focus", neo.get("focus") or "Distributed Systems & AI"),
        ("IDE", neo.get("ide") or "VS Code, Antigravity"),
    ]
    for k, v in top_items:
        rows.append(_dotted_row(right_x, ry, k, str(v), t))
        ry += step

    rows.append(_blank_dot_row(right_x, ry, t))
    ry += step

    lang_items = [
        ("Languages.Programming", neo.get("languages_programming") or "Python, TypeScript, Java, C++"),
        ("Languages.Frontend", neo.get("languages_frontend") or "React, Next.js, Tailwind"),
        ("Languages.Backend", neo.get("languages_backend") or "FastAPI, Node.js, Postgres"),
        ("Cloud.DevOps", neo.get("cloud_devops") or "Azure, Docker, K8s, Linux"),
    ]
    for k, v in lang_items:
        rows.append(_dotted_row(right_x, ry, k, str(v), t))
        ry += step

    rows.append(_blank_dot_row(right_x, ry, t))
    ry += step

    rows.append(_header_row(right_x, ry, "Contact", t, leading="-"))
    ry += step
    for k, v in list(contact.items())[:3]:
        rows.append(_dotted_row(right_x, ry, str(k), str(v), t))
        ry += step

    rows.append(_blank_dot_row(right_x, ry, t))
    ry += step

    rows.append(_header_row(right_x, ry, "GitHub Stats", t, leading="-"))
    ry += step

    repos_val = _fmt(profile_data.get("public_repos"))
    contrib_val = _fmt(profile_data.get("contributed_repos"))
    stars_val = _fmt(profile_data.get("total_stars"))
    left_mid = 39
    left_fixed_1 = len(". Repos: ") + 2 + len(repos_val) + len(f" {{Contributed: {contrib_val}}}")
    left_dots_1 = "." * max(2, left_mid - left_fixed_1)
    right_dots_1 = "." * max(2, RIGHT_COLS - left_mid - len(" | Stars: ") - len(stars_val) - 1)
    rows.append(
        f'<text x="{right_x}" y="{ry:.1f}" font-family="{esc(FONT_STACK)}" font-size="13.5" xml:space="preserve">'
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
    right_dots_2 = "." * max(2, RIGHT_COLS - left_mid - len(" | Followers: ") - len(followers_val) - 1)
    rows.append(
        f'<text x="{right_x}" y="{ry:.1f}" font-family="{esc(FONT_STACK)}" font-size="13.5" xml:space="preserve">'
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
        loc_dots = "." * max(2, RIGHT_COLS - len(". Lines of Code on GitHub: ") - loc_text_len - 1)
        rows.append(
            f'<text x="{right_x}" y="{ry:.1f}" font-family="{esc(FONT_STACK)}" font-size="13.5" xml:space="preserve">'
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
        rows.append(_dotted_row(right_x, ry, "Lines of Code on GitHub", "token required", t))

    synced_at = profile_data.get("synced_at") or ""
    footer_sync = f'<text x="{w - 24}" y="{h - 14}" text-anchor="end" fill="{t["dots"]}" font-family="{esc(FONT_STACK)}" font-size="10.5">last synced: {esc(synced_at)}</text>'

    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="adithyen@kandasamy neofetch">',
            f'  <title>adithyen@kandasamy neofetch</title>',
            f'  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="10" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.2" />',
            *["  " + ln for ln in ascii_svg],
            *["  " + r for r in rows],
            "  " + footer_sync,
            "</svg>",
        ]
    )
