"""Render assets/profile.svg — terminal-inspired developer profile & tech stack matrix."""

from __future__ import annotations

from typing import Any

from renderer.common import (
    CANVAS_WIDTH,
    corner_brackets,
    esc,
    get_colors,
    get_fonts,
    section_header,
    svg_open,
    truncate,
)


def render_profile(profile_cfg: dict[str, Any]) -> str:
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)
    dev = profile_cfg.get("developer") or {}

    card_bg = colors.get("card_bg", "#0B1710")
    secondary_bg = colors.get("secondary_bg", "#08140D")
    primary_green = colors.get("primary_green", "#00FF66")
    secondary_green = colors.get("secondary_green", "#00A84F")
    muted_green = colors.get("muted_green", "#397A55")
    primary_text = colors.get("primary_text", "#E8F5EC")
    secondary_text = colors.get("secondary_text", "#8AA596")
    border = colors.get("border", "#173A26")

    mono = fonts.get("secondary", "monospace")
    term = fonts.get("terminal", mono)

    name = dev.get("name") or "Adithyen K"
    title = "Software Developer · Backend & Full Stack"
    focus_items = list(dev.get("current_focus") or [])[:5]
    status_items = list(dev.get("status") or ["BUILDING", "LEARNING", "CONTRIBUTING"])[:3]
    tech_stack: dict[str, list[str]] = dict(dev.get("tech_stack") or {})

    width, height = CANVAS_WIDTH, 372
    parts = [svg_open(width, height, "System Overview & Technical Matrix", colors)]
    parts.append(
        section_header(24, 20, width - 48, "01", "SYSTEM OVERVIEW", "KERNEL // PROFILE", colors, fonts)
    )

    # Left Card: Terminal Profile Card
    lx, ly, lw, lh = 24, 56, 404, 292
    parts.append(
        f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
    )
    parts.append(corner_brackets(lx + 6, ly + 6, lw - 12, lh - 12, muted_green, size=6, stroke_width=1))
    parts.append(f'<text x="{lx + 18}" y="{ly + 28}" fill="{primary_green}" font-family="{esc(term)}" font-size="12" font-weight="700">$ whoami</text>')
    parts.append(f'<text x="{lx + 18}" y="{ly + 48}" fill="{primary_text}" font-family="{esc(term)}" font-size="13" font-weight="700">{esc(name)}</text>')
    parts.append(f'<text x="{lx + 18}" y="{ly + 66}" fill="{secondary_text}" font-family="{esc(term)}" font-size="11">{esc(title)}</text>')

    parts.append(f'<text x="{lx + 18}" y="{ly + 98}" fill="{primary_green}" font-family="{esc(term)}" font-size="12" font-weight="700">$ cat current_focus.txt</text>')
    fy = ly + 118
    for item in focus_items:
        parts.append(
            f'<text x="{lx + 20}" y="{fy}" fill="{secondary_green}" font-family="{esc(term)}" font-size="11">&gt;</text>'
            f'<text x="{lx + 34}" y="{fy}" fill="{primary_text}" font-family="{esc(term)}" font-size="11">{esc(truncate(item, 38))}</text>'
        )
        fy += 20

    parts.append(f'<text x="{lx + 18}" y="{ly + 234}" fill="{primary_green}" font-family="{esc(term)}" font-size="12" font-weight="700">$ echo $STATUS</text>')
    sx = lx + 18
    for st in status_items:
        parts.append(
            f'<circle cx="{sx + 5}" cy="{ly + 256}" r="3.5" fill="{primary_green}" filter="url(#neon-glow)" />'
            f'<text x="{sx + 14}" y="{ly + 260}" fill="{primary_text}" font-family="{esc(mono)}" font-size="11" font-weight="700">{esc(st.upper())}</text>'
        )
        sx += len(st) * 7 + 34

    # Right Card: Technical Stack Matrix
    rx, ry, rw, rh = 444, 56, 432, 292
    parts.append(
        f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
    )
    parts.append(corner_brackets(rx + 6, ry + 6, rw - 12, rh - 12, muted_green, size=6, stroke_width=1))
    parts.append(
        f'<text x="{rx + 18}" y="{ry + 26}" fill="{primary_green}" font-family="{esc(mono)}" font-size="11" font-weight="700" letter-spacing="1.2">TECHNICAL ARCHITECTURE</text>'
    )
    parts.append(f'<line x1="{rx + 18}" y1="{ry + 36}" x2="{rx + rw - 18}" y2="{ry + 36}" stroke="{border}" stroke-width="1" />')

    cy = ry + 54
    for category, items in list(tech_stack.items())[:5]:
        parts.append(
            f'<text x="{rx + 18}" y="{cy}" fill="{secondary_text}" font-family="{esc(mono)}" font-size="10" font-weight="700" letter-spacing="1">{esc(category.upper())}</text>'
        )
        px = rx + 18
        py = cy + 7
        row_lines = 1
        for tech in items:
            pw = len(tech) * 6.2 + 12
            if px + pw > rx + rw - 16:
                px = rx + 18
                py += 23
                row_lines += 1
            parts.append(
                f'<rect x="{px:.1f}" y="{py}" width="{pw:.1f}" height="19" rx="4" fill="{secondary_bg}" stroke="{border}" stroke-width="1" />'
                f'<text x="{px + pw / 2:.1f}" y="{py + 13}" text-anchor="middle" fill="{primary_text}" font-family="{esc(mono)}" font-size="9.5">{esc(tech)}</text>'
            )
            px += pw + 5
        cy += 40 + (row_lines - 1) * 23

    parts.append("</svg>")
    return "\n".join(parts)
