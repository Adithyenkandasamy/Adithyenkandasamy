"""Editorial SVG visualizers matching ADITHYEN® cream, cobalt, coral, and paper card identity."""

from __future__ import annotations

import math
from datetime import date
from pathlib import Path
from typing import Any

from renderer.common import (
    CANVAS_WIDTH,
    editorial_heading,
    esc,
    format_num,
    get_colors,
    get_fonts,
    paper_canvas_open,
    sticker_data_uri,
    tape_strip,
    truncate,
    wrap_lines,
)

MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _format_bytes(num_bytes: int) -> str:
    if num_bytes >= 1_000_000:
        return f"{num_bytes / 1_000_000:.1f} MB"
    if num_bytes >= 1_000:
        return f"{num_bytes / 1_000:.0f} KB"
    return f"{num_bytes} B"


def render_profile_stats_svg(
    profile_cfg: dict[str, Any],
    profile_data: dict[str, Any],
    stickers_dir: Path,
) -> str:
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)
    ink = colors.get("text_charcoal", "#202020")
    muted = colors.get("text_secondary", "#77736D")
    cream = colors.get("bg_cream", "#F5F0E8")
    paper = colors.get("bg_paper", "#FFFDF8")
    border = colors.get("border_hairline", "#DDD5C7")
    cobalt = colors.get("accent_cobalt", "#4B69F0")
    coral = colors.get("accent_coral", "#ED665B")
    orange = colors.get("accent_orange", "#FFAD73")
    yellow = colors.get("accent_yellow", "#F5DB79")
    sage = colors.get("accent_sage", "#A9B99A")

    display = fonts.get("display", "sans-serif")
    body = fonts.get("body", "sans-serif")
    mono = fonts.get("mono", "monospace")

    contrib = profile_data.get("contributions") or {}
    cards = [
        ("PUBLIC REPOS", format_num(profile_data.get("public_repos")), "repositories", cobalt),
        ("TOTAL STARS", format_num(profile_data.get("total_stars")), "community stars", coral),
        ("TOTAL FORKS", format_num(profile_data.get("total_forks")), "repo forks", orange),
        ("FOLLOWERS", format_num(profile_data.get("followers")), "github network", sage),
        ("1Y CONTRIBUTIONS", format_num(contrib.get("total_contributions")), "graphql total", yellow),
    ]

    width, height = CANVAS_WIDTH, 256
    parts = [paper_canvas_open(width, height, "GitHub Snapshot Statistics", colors)]
    parts.append(tape_strip(450, 16, w=88, h=16, angle=-2, fill=yellow))
    parts.append(
        editorial_heading(
            40,
            40,
            width - 80,
            "LIVE TELEMETRY — 001",
            "BY THE NUMBERS.",
            f"SYNCED {profile_data.get('synced_at', '')}",
            colors,
            fonts,
            accent=cobalt,
            badge_right_inset=68,
        )
    )

    cw = 152
    ch = 114
    gap = 15
    x0 = 40
    y0 = 104
    for idx, (label, val, sub, accent) in enumerate(cards):
        cx = x0 + idx * (cw + gap)
        parts.append(
            f'<rect x="{cx}" y="{y0}" width="{cw}" height="{ch}" rx="12" fill="{cream}" stroke="{border}" stroke-width="1" />'
        )
        parts.append(
            f'<rect x="{cx + 12}" y="{y0 + 12}" width="34" height="5" rx="2.5" fill="{accent}" />'
        )
        parts.append(
            f'<text x="{cx + 14}" y="{y0 + 34}" fill="{muted}" font-family="{esc(mono)}" font-size="9.5" font-weight="700" letter-spacing="0.8">{esc(label)}</text>'
        )
        parts.append(
            f'<text x="{cx + 14}" y="{y0 + 76}" fill="{ink}" font-family="{esc(display)}" font-size="30" font-weight="800">{esc(val)}</text>'
        )
        parts.append(
            f'<text x="{cx + 14}" y="{y0 + 98}" fill="{muted}" font-family="{esc(body)}" font-size="10.5">{esc(sub)}</text>'
        )

    uri = sticker_data_uri(stickers_dir / "builder-mascot-stamp.png", max_dim=58)
    if uri:
        parts.append(
            f'<image href="{uri}" x="{width - 96}" y="22" width="56" height="56" filter="url(#sticker-shadow)" transform="rotate(5 {width - 68} 50)" />'
        )

    parts.append("</svg>")
    return "\n".join(parts)


def render_languages_svg(profile_cfg: dict[str, Any], lang_data: dict[str, Any]) -> str:
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)
    ink = colors.get("text_charcoal", "#202020")
    muted = colors.get("text_secondary", "#77736D")
    cream = colors.get("bg_cream", "#F5F0E8")
    cream_muted = colors.get("bg_cream_muted", "#EBE4D8")
    border = colors.get("border_hairline", "#DDD5C7")

    palette = [
        colors.get("accent_cobalt", "#4B69F0"),
        colors.get("accent_coral", "#ED665B"),
        colors.get("accent_orange", "#FFAD73"),
        colors.get("accent_yellow", "#F5DB79"),
        colors.get("accent_sage", "#A9B99A"),
        colors.get("accent_pink", "#EBAFC1"),
    ]

    body = fonts.get("body", "sans-serif")
    mono = fonts.get("mono", "monospace")

    items = list(lang_data.get("languages") or [])
    row_count = max(1, len(items))
    width = CANVAS_WIDTH
    height = 148 + row_count * 30

    parts = [paper_canvas_open(width, height, "Language Breakdown", colors)]
    parts.append(tape_strip(118, 16, w=68, h=15, angle=-4, fill=colors.get("accent_pink", "#EBAFC1")))
    parts.append(
        editorial_heading(
            40,
            40,
            width - 80,
            "CODEBASE PALETTE — 002",
            "LANGUAGES IN PLAY.",
            f"{lang_data.get('repo_count', 0)} REPOS · {_format_bytes(int(lang_data.get('total_bytes') or 0))}",
            colors,
            fonts,
            accent=colors.get("accent_coral", "#ED665B"),
        )
    )

    if not lang_data.get("available") or not items:
        parts.append(
            f'<text x="{width / 2:.1f}" y="{height / 2 + 12:.1f}" text-anchor="middle" fill="{muted}" font-family="{esc(body)}" font-size="13">Language byte data is not available right now.</text>'
        )
        parts.append("</svg>")
        return "\n".join(parts)

    # Stacked proportional pill bar
    bar_x, bar_y, bar_w, bar_h = 40, 102, width - 80, 16
    parts.append(
        f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="8" fill="{cream_muted}" />'
    )
    cx = float(bar_x)
    for idx, item in enumerate(items):
        seg_w = (float(item["percent"]) / 100.0) * bar_w
        if idx == len(items) - 1:
            seg_w = max(0.0, (bar_x + bar_w) - cx)
        if seg_w > 1.0:
            parts.append(
                f'<rect x="{cx:.2f}" y="{bar_y}" width="{seg_w:.2f}" height="{bar_h}" rx="4" fill="{palette[idx % len(palette)]}" />'
            )
        cx += seg_w

    ry = 148
    track_x, track_w = 212, 504
    for idx, item in enumerate(items):
        c = palette[idx % len(palette)]
        name = truncate(item["name"], 18)
        pct = float(item["percent"])
        size_lbl = _format_bytes(int(item["bytes"]))
        fill_w = max(6.0, (pct / 100.0) * track_w)

        parts.append(f'<circle cx="48" cy="{ry - 4}" r="5" fill="{c}" />')
        parts.append(
            f'<text x="62" y="{ry}" fill="{ink}" font-family="{esc(body)}" font-size="12.5" font-weight="700">{esc(name)}</text>'
        )
        parts.append(
            f'<rect x="{track_x}" y="{ry - 10}" width="{track_w}" height="10" rx="5" fill="{cream}" stroke="{border}" stroke-width="0.8" />'
        )
        parts.append(
            f'<rect x="{track_x}" y="{ry - 10}" width="{fill_w:.1f}" height="10" rx="5" fill="{c}" />'
        )
        parts.append(
            f'<text x="734" y="{ry}" fill="{ink}" font-family="{esc(mono)}" font-size="11.5" font-weight="700">{pct:.1f}%</text>'
        )
        parts.append(
            f'<text x="858" y="{ry}" text-anchor="end" fill="{muted}" font-family="{esc(mono)}" font-size="10.5">{esc(size_lbl)}</text>'
        )
        ry += 30

    parts.append("</svg>")
    return "\n".join(parts)


def render_contributions_svg(profile_cfg: dict[str, Any], profile_data: dict[str, Any]) -> str:
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)
    ramp = ((profile_cfg.get("theme") or {}).get("contribution_ramp")) or {
        "0": "#EBE4D8",
        "1": "#C7D2FE",
        "2": "#93A8FA",
        "3": "#4B69F0",
        "4": "#ED665B",
    }

    ink = colors.get("text_charcoal", "#202020")
    muted = colors.get("text_secondary", "#77736D")
    cream = colors.get("bg_cream", "#F5F0E8")
    border = colors.get("border_hairline", "#DDD5C7")
    cobalt = colors.get("accent_cobalt", "#4B69F0")
    coral = colors.get("accent_coral", "#ED665B")
    sage = colors.get("accent_sage", "#A9B99A")
    orange = colors.get("accent_orange", "#FFAD73")

    display = fonts.get("display", "sans-serif")
    mono = fonts.get("mono", "monospace")
    contrib = profile_data.get("contributions") or {}

    width, height = CANVAS_WIDTH, 332
    parts = [paper_canvas_open(width, height, "Contribution Calendar", colors)]
    parts.append(tape_strip(778, 16, w=72, h=15, angle=4, fill=colors.get("accent_sage", "#A9B99A")))
    parts.append(
        editorial_heading(
            40,
            40,
            width - 80,
            "DAILY RHYTHM — 003",
            "CONTRIBUTION SCRAPBOOK.",
            contrib.get("date_range") or "53-WEEK CALENDAR",
            colors,
            fonts,
            accent=cobalt,
        )
    )

    weeks = contrib.get("weeks") or []
    if not contrib.get("available") or not weeks:
        parts.append(
            f'<text x="{width / 2:.1f}" y="176" text-anchor="middle" fill="{muted}" font-family="{esc(mono)}" font-size="12">Contribution calendar requires GITHUB_TOKEN (GraphQL).</text>'
        )
    else:
        for row_idx, label in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
            ly = 122 + row_idx * 15 + 9
            parts.append(
                f'<text x="42" y="{ly}" fill="{muted}" font-family="{esc(mono)}" font-size="9.5">{label}</text>'
            )

        x0, y0, cell, step = 76, 122, 11.5, 14.8
        last_month = -1
        last_label_x = -100.0
        for w_idx, week in enumerate(weeks[-53:]):
            cx = x0 + w_idx * step
            first_day = week[0].get("date") if week else ""
            if first_day:
                try:
                    dt = date.fromisoformat(first_day)
                    if dt.month != last_month and w_idx < 51 and (cx - last_label_x) >= 34:
                        parts.append(
                            f'<text x="{cx:.1f}" y="112" fill="{muted}" font-family="{esc(mono)}" font-size="9.5" font-weight="600">{MONTH_NAMES[dt.month - 1]}</text>'
                        )
                        last_month = dt.month
                        last_label_x = cx
                    elif dt.month != last_month:
                        last_month = dt.month
                except ValueError:
                    pass

            for d_idx, day in enumerate(week[:7]):
                cy = y0 + d_idx * step
                lvl = str(day.get("level", 0))
                fill = ramp.get(lvl, ramp.get("0", "#EBE4D8"))
                parts.append(
                    f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="3" fill="{fill}" />'
                )

        # Legend
        leg_x = width - 178
        leg_y = 228
        parts.append(f'<text x="{leg_x - 32}" y="{leg_y + 9}" fill="{muted}" font-family="{esc(mono)}" font-size="9">Less</text>')
        for i in range(5):
            parts.append(
                f'<rect x="{leg_x + i * 15}" y="{leg_y}" width="11" height="11" rx="2.5" fill="{ramp.get(str(i), "#EBE4D8")}" />'
            )
        parts.append(f'<text x="{leg_x + 80}" y="{leg_y + 9}" fill="{muted}" font-family="{esc(mono)}" font-size="9">More</text>')

    kpis = [
        ("TOTAL CONTRIBUTIONS", format_num(contrib.get("total_contributions")), cobalt),
        ("ACTIVE DAYS", format_num(contrib.get("active_days")), sage),
        ("CURRENT STREAK", f"{contrib.get('current_streak')}d" if contrib.get("current_streak") is not None else "—", orange),
        ("LONGEST STREAK", f"{contrib.get('longest_streak')}d" if contrib.get("longest_streak") is not None else "—", coral),
    ]
    kw = 194
    kh = 52
    for idx, (kl, kv, kc) in enumerate(kpis):
        kx = 40 + idx * (kw + 14)
        ky = 254
        parts.append(f'<rect x="{kx}" y="{ky}" width="{kw}" height="{kh}" rx="10" fill="{cream}" stroke="{border}" stroke-width="1" />')
        parts.append(f'<rect x="{kx}" y="{ky}" width="5" height="{kh}" rx="2.5" fill="{kc}" />')
        parts.append(f'<text x="{kx + 16}" y="{ky + 18}" fill="{muted}" font-family="{esc(mono)}" font-size="9" font-weight="700">{esc(kl)}</text>')
        parts.append(f'<text x="{kx + 16}" y="{ky + 41}" fill="{ink}" font-family="{esc(display)}" font-size="20" font-weight="800">{esc(kv)}</text>')

    parts.append("</svg>")
    return "\n".join(parts)


def render_projects_svg(
    profile_cfg: dict[str, Any],
    repos_data: dict[str, Any],
    stickers_dir: Path,
) -> str:
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)

    ink = colors.get("text_charcoal", "#202020")
    muted = colors.get("text_secondary", "#77736D")
    cream = colors.get("bg_cream", "#F5F0E8")
    paper = colors.get("bg_paper", "#FFFDF8")
    border = colors.get("border_hairline", "#DDD5C7")

    accent_map = {
        "coral": colors.get("accent_coral", "#ED665B"),
        "cobalt": colors.get("accent_cobalt", "#4B69F0"),
        "orange": colors.get("accent_orange", "#FFAD73"),
        "sage": colors.get("accent_sage", "#A9B99A"),
        "yellow": colors.get("accent_yellow", "#F5DB79"),
        "pink": colors.get("accent_pink", "#EBAFC1"),
    }

    display = fonts.get("display", "sans-serif")
    body = fonts.get("body", "sans-serif")
    mono = fonts.get("mono", "monospace")

    projects = list(repos_data.get("featured_projects") or [])
    rows = max(1, math.ceil(len(projects) / 2))
    card_w = 402
    card_h = 226
    gap_x = 16
    gap_y = 16
    x0 = 40
    y0 = 104
    width = CANVAS_WIDTH
    height = y0 + rows * card_h + (rows - 1) * gap_y + 34

    parts = [paper_canvas_open(width, height, "Selected Builds Showcase", colors)]
    parts.append(tape_strip(450, 16, w=96, h=15, angle=2, fill=colors.get("accent_orange", "#FFAD73")))
    parts.append(
        editorial_heading(
            40,
            40,
            width - 80,
            "SELECTED WORKS — 004",
            "IDEAS MADE REAL.",
            f"{len(projects)} FEATURED BUILDS",
            colors,
            fonts,
            accent=colors.get("accent_cobalt", "#4B69F0"),
        )
    )

    sticker_cache: dict[str, str | None] = {}

    for idx, proj in enumerate(projects):
        col = idx % 2
        row = idx // 2
        cx = x0 + col * (card_w + gap_x)
        cy = y0 + row * (card_h + gap_y)
        ac = accent_map.get(proj.get("accent", "cobalt"), accent_map["cobalt"])

        parts.append(
            f'<rect x="{cx}" y="{cy}" width="{card_w}" height="{card_h}" rx="12" fill="{cream}" stroke="{border}" stroke-width="1" />'
        )
        parts.append(f'<rect x="{cx + 14}" y="{cy + 14}" width="44" height="5" rx="2.5" fill="{ac}" />')
        parts.append(
            f'<text x="{cx + 14}" y="{cy + 38}" fill="{ink}" font-family="{esc(display)}" font-size="16" font-weight="800">{esc(truncate(proj["name"], 24))}</text>'
        )

        # Mini sticker in top-right of card
        st_name = proj.get("sticker") or "anime-dev-hero.png"
        if st_name not in sticker_cache:
            sticker_cache[st_name] = sticker_data_uri(stickers_dir / st_name, max_dim=54)
        uri = sticker_cache[st_name]
        if uri:
            parts.append(
                f'<image href="{uri}" x="{cx + card_w - 64}" y="{cy + 10}" width="50" height="50" filter="url(#sticker-shadow)" transform="rotate({4 if idx % 2 == 0 else -4} {cx + card_w - 39} {cy + 35})" />'
            )

        # Description
        desc_lines = wrap_lines(proj.get("description") or "", width=48, max_lines=2)
        dy = cy + 60
        for line in desc_lines:
            parts.append(f'<text x="{cx + 14}" y="{dy}" fill="{muted}" font-family="{esc(body)}" font-size="11">{esc(line)}</text>')
            dy += 15

        # Verified features
        fy = cy + 94
        for feat in (proj.get("verified_features") or [])[:2]:
            parts.append(f'<circle cx="{cx + 18}" cy="{fy - 4}" r="2.5" fill="{ac}" />')
            parts.append(f'<text x="{cx + 26}" y="{fy}" fill="{ink}" font-family="{esc(body)}" font-size="10.5">{esc(truncate(feat, 46))}</text>')
            fy += 15

        # Architecture mini-diagram
        nodes = list(proj.get("architecture_nodes") or [])[:4]
        nx = cx + 14
        ny = cy + 130
        for n_idx, node in enumerate(nodes):
            nw = min(84, len(node) * 5.6 + 14)
            parts.append(
                f'<rect x="{nx:.1f}" y="{ny}" width="{nw:.1f}" height="20" rx="5" fill="{paper}" stroke="{border}" stroke-width="1" />'
                f'<text x="{nx + nw / 2:.1f}" y="{ny + 13}" text-anchor="middle" fill="{ink}" font-family="{esc(mono)}" font-size="8.5" font-weight="600">{esc(truncate(node, 12))}</text>'
            )
            nx += nw + 12
            if n_idx < len(nodes) - 1 and nx < cx + card_w - 30:
                parts.append(f'<text x="{nx - 9:.1f}" y="{ny + 13}" fill="{ac}" font-family="{esc(mono)}" font-size="10" font-weight="700">-&gt;</text>')

        # Tech pills
        px = cx + 14
        py = cy + 162
        for tech in proj.get("technologies") or []:
            pw = len(tech) * 5.8 + 14
            if px + pw > cx + card_w - 14:
                break
            parts.append(
                f'<rect x="{px:.1f}" y="{py}" width="{pw:.1f}" height="19" rx="9.5" fill="{paper}" stroke="{border}" stroke-width="0.9" />'
                f'<text x="{px + pw / 2:.1f}" y="{py + 12.5}" text-anchor="middle" fill="{ink}" font-family="{esc(mono)}" font-size="9">{esc(tech)}</text>'
            )
            px += pw + 5

        # Footer meta
        parts.append(f'<line x1="{cx + 14}" y1="{cy + 194}" x2="{cx + card_w - 14}" y2="{cy + 194}" stroke="{border}" stroke-width="1" />')
        lang = proj.get("primary_language") or "N/A"
        stars = proj.get("stars") if proj.get("stars") is not None else 0
        forks = proj.get("forks") if proj.get("forks") is not None else 0
        upd = proj.get("updated_at") or "—"
        parts.append(
            f'<circle cx="{cx + 19}" cy="{cy + 209}" r="3.5" fill="{ac}" />'
            f'<text x="{cx + 28}" y="{cy + 213}" fill="{ink}" font-family="{esc(mono)}" font-size="9.5" font-weight="700">{esc(lang)}</text>'
            f'<text x="{cx + 116}" y="{cy + 213}" fill="{muted}" font-family="{esc(mono)}" font-size="9.5">★ {stars} · Forks {forks}</text>'
            f'<text x="{cx + card_w - 14}" y="{cy + 213}" text-anchor="end" fill="{muted}" font-family="{esc(mono)}" font-size="9.5">Updated {esc(upd)}</text>'
        )

    parts.append("</svg>")
    return "\n".join(parts)


def render_activity_svg(profile_cfg: dict[str, Any], activity_data: dict[str, Any]) -> str:
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)
    ink = colors.get("text_charcoal", "#202020")
    muted = colors.get("text_secondary", "#77736D")
    cream = colors.get("bg_cream", "#F5F0E8")
    border = colors.get("border_hairline", "#DDD5C7")
    cobalt = colors.get("accent_cobalt", "#4B69F0")
    coral = colors.get("accent_coral", "#ED665B")
    orange = colors.get("accent_orange", "#FFAD73")
    sage = colors.get("accent_sage", "#A9B99A")

    body = fonts.get("body", "sans-serif")
    mono = fonts.get("mono", "monospace")

    items = list(activity_data.get("items") or [])
    row_count = max(1, len(items))
    width = CANVAS_WIDTH
    height = 128 + row_count * 32

    parts = [paper_canvas_open(width, height, "Recent GitHub Activity", colors)]
    parts.append(tape_strip(144, 16, w=72, h=15, angle=-3, fill=colors.get("accent_yellow", "#F5DB79")))
    parts.append(
        editorial_heading(
            40,
            40,
            width - 80,
            "RECENT PULSE — 005",
            "LATEST STUDIO ACTIVITY.",
            f"SYNCED {activity_data.get('synced_at', '')}",
            colors,
            fonts,
            accent=coral,
        )
    )

    if not items:
        parts.append(
            f'<text x="{width / 2:.1f}" y="{height / 2 + 12:.1f}" text-anchor="middle" fill="{muted}" font-family="{esc(body)}" font-size="13">No recent public events returned.</text>'
        )
        parts.append("</svg>")
        return "\n".join(parts)

    pill_colors = {
        "PUSH": cobalt,
        "CREATE": sage,
        "PR": coral,
        "ISSUE": orange,
        "COMMENT": muted,
        "REVIEW": cobalt,
    }
    ry = 114
    for item in items:
        kind = truncate(item.get("kind", "EVENT"), 8)
        label = truncate(item.get("label", ""), 66)
        dt = item.get("date", "")
        pc = pill_colors.get(kind, cobalt)

        parts.append(
            f'<rect x="40" y="{ry - 14}" width="66" height="20" rx="10" fill="{cream}" stroke="{pc}" stroke-width="1" />'
            f'<text x="73" y="{ry - 0.5}" text-anchor="middle" fill="{pc}" font-family="{esc(mono)}" font-size="9" font-weight="700">{esc(kind)}</text>'
            f'<text x="120" y="{ry}" fill="{ink}" font-family="{esc(body)}" font-size="12">{esc(label)}</text>'
            f'<text x="{width - 42}" y="{ry}" text-anchor="end" fill="{muted}" font-family="{esc(mono)}" font-size="10">{esc(dt)}</text>'
        )
        ry += 32

    parts.append("</svg>")
    return "\n".join(parts)


def render_weekly_ai_svg(
    profile_cfg: dict[str, Any],
    weekly_data: dict[str, Any],
    stickers_dir: Path | None = None,
) -> str:
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)
    ink = colors.get("text_charcoal", "#202020")
    muted = colors.get("text_secondary", "#77736D")
    cream = colors.get("bg_cream", "#F5F0E8")
    paper = colors.get("bg_paper", "#FFFDF8")
    border = colors.get("border_hairline", "#DDD5C7")
    cobalt = colors.get("accent_cobalt", "#4B69F0")
    coral = colors.get("accent_coral", "#ED665B")
    yellow = colors.get("accent_yellow", "#F5DB79")
    pink = colors.get("accent_pink", "#EBAFC1")

    body = fonts.get("body", "sans-serif")
    mono = fonts.get("mono", "monospace")

    width, height = CANVAS_WIDTH, 344
    parts = [paper_canvas_open(width, height, "Weekly AI Developer Report", colors)]
    parts.append(tape_strip(450, 16, w=88, h=15, angle=-2, fill=pink))
    parts.append(
        editorial_heading(
            40,
            40,
            width - 80,
            "WEEKLY AI DISPATCH — 006",
            "WEEK IN REVIEW.",
            f"{weekly_data.get('window_start', '')} -> {weekly_data.get('window_end', '')}",
            colors,
            fonts,
            accent=cobalt,
            badge_right_inset=72 if stickers_dir is not None else 0,
        )
    )

    if stickers_dir is not None:
        uri = sticker_data_uri(stickers_dir / "ai-companion-bot.png", max_dim=62)
        if uri:
            parts.append(
                f'<image href="{uri}" x="{width - 100}" y="22" width="58" height="58" filter="url(#sticker-shadow)" transform="rotate(-4 {width - 71} 51)" />'
            )

    # Top sticky summary box
    parts.append(f'<rect x="40" y="100" width="{width - 80}" height="68" rx="10" fill="{cream}" stroke="{border}" stroke-width="1" />')
    parts.append(f'<rect x="40" y="100" width="6" height="68" rx="3" fill="{yellow}" />')
    parts.append(f'<text x="58" y="120" fill="{cobalt}" font-family="{esc(mono)}" font-size="9.5" font-weight="700">WHAT I WORKED ON</text>')
    for idx, line in enumerate(wrap_lines(weekly_data.get("worked_on") or "", width=96, max_lines=2)):
        parts.append(f'<text x="58" y="{138 + idx * 16}" fill="{ink}" font-family="{esc(body)}" font-size="12" font-weight="600">{esc(line)}</text>')

    # Two lower paper panels
    lw = 402
    parts.append(f'<rect x="40" y="182" width="{lw}" height="126" rx="10" fill="{cream}" stroke="{border}" stroke-width="1" />')
    parts.append(f'<text x="56" y="202" fill="{coral}" font-family="{esc(mono)}" font-size="9.5" font-weight="700">IMPORTANT ACTIVITY</text>')
    for idx, line in enumerate(wrap_lines(weekly_data.get("important_activity") or "", width=52, max_lines=2)):
        parts.append(f'<text x="56" y="{220 + idx * 15}" fill="{ink}" font-family="{esc(body)}" font-size="11.5">{esc(line)}</text>')
    parts.append(f'<text x="56" y="262" fill="{cobalt}" font-family="{esc(mono)}" font-size="9.5" font-weight="700">REPOSITORIES &amp; TECH</text>')
    chips = list(weekly_data.get("repositories") or [])[:2] + list(weekly_data.get("technologies") or [])[:3]
    px = 56
    for ch in chips:
        pw = len(ch) * 5.8 + 14
        if px + pw > 40 + lw - 12:
            break
        parts.append(
            f'<rect x="{px:.1f}" y="272" width="{pw:.1f}" height="20" rx="10" fill="{paper}" stroke="{border}" stroke-width="0.9" />'
            f'<text x="{px + pw / 2:.1f}" y="285" text-anchor="middle" fill="{ink}" font-family="{esc(mono)}" font-size="9">{esc(ch)}</text>'
        )
        px += pw + 6

    rx = 458
    parts.append(f'<rect x="{rx}" y="182" width="{lw}" height="126" rx="10" fill="{cream}" stroke="{border}" stroke-width="1" />')
    parts.append(f'<text x="{rx + 16}" y="202" fill="{cobalt}" font-family="{esc(mono)}" font-size="9.5" font-weight="700">AI OBSERVATION</text>')
    for idx, line in enumerate(wrap_lines(weekly_data.get("ai_observation") or "", width=52, max_lines=2)):
        parts.append(f'<text x="{rx + 16}" y="{220 + idx * 15}" fill="{ink}" font-family="{esc(body)}" font-size="11.5">{esc(line)}</text>')
    parts.append(f'<text x="{rx + 16}" y="262" fill="{coral}" font-family="{esc(mono)}" font-size="9.5" font-weight="700">NEXT LEARNING DIRECTION</text>')
    for idx, line in enumerate(wrap_lines(weekly_data.get("learning_direction") or "", width=52, max_lines=2)):
        parts.append(f'<text x="{rx + 16}" y="{280 + idx * 15}" fill="{muted}" font-family="{esc(body)}" font-size="11">{esc(line)}</text>')

    parts.append(
        f'<text x="{width - 40}" y="324" text-anchor="end" fill="{muted}" font-family="{esc(mono)}" font-size="9">PROVIDER: {esc(weekly_data.get("provider", "DETERMINISTIC FALLBACK"))} · GENERATED {esc(weekly_data.get("generated_at", ""))}</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)
