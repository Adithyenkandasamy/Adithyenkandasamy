"""Render assets/tech-stack.svg — Technology Matrix with pixel-art category icons."""

from __future__ import annotations

from typing import Any

from renderer.common import (
    CANVAS_WIDTH,
    corner_brackets,
    esc,
    get_colors,
    get_mono_font,
    section_header,
    svg_open,
)

# 5x5 pixel-art bitmaps per category
PIXEL_ICONS: dict[str, list[str]] = {
    "LANGUAGES": ["01110", "10000", "10110", "10001", "01110"],
    "FRONTEND": ["11111", "10001", "10101", "10001", "11111"],
    "BACKEND": ["01110", "10101", "11111", "10101", "01110"],
    "DATABASE": ["01110", "10001", "01110", "10001", "01110"],
    "CLOUD": ["00100", "01110", "11111", "11111", "00000"],
    "DEVOPS": ["10101", "01110", "11011", "01110", "10101"],
}


def _render_pixel_icon(x: int, y: int, category: str, color: str) -> str:
    bitmap = PIXEL_ICONS.get(category.upper(), PIXEL_ICONS["BACKEND"])
    rects = []
    for r, row in enumerate(bitmap):
        for c, bit in enumerate(row):
            if bit == "1":
                rects.append(
                    f'<rect x="{x + c * 3}" y="{y + r * 3}" width="2.6" height="2.6" fill="{color}" />'
                )
    return "".join(rects)


def render_tech_stack(profile_cfg: dict[str, Any]) -> str:
    colors = get_colors(profile_cfg)
    mono = get_mono_font(profile_cfg)
    tech_stack: dict[str, list[str]] = dict((profile_cfg.get("developer") or {}).get("tech_stack") or {})

    card_bg = colors.get("card_bg", "#0B1910")
    secondary_bg = colors.get("secondary_bg", "#07130B")
    primary_green = colors.get("primary_green", "#00FF66")
    muted_green = colors.get("muted_green", "#387A50")
    primary_text = colors.get("primary_text", "#E8F5EC")
    secondary_text = colors.get("secondary_text", "#82988A")
    cyan = colors.get("cyan_accent", "#00E5FF")
    amber = colors.get("amber_accent", "#FFB000")
    border = colors.get("border", "#173A26")

    ordered_groups = ["LANGUAGES", "FRONTEND", "BACKEND", "DATABASE", "CLOUD", "DEVOPS"]
    groups = [(g, tech_stack.get(g) or []) for g in ordered_groups if tech_stack.get(g)]
    for g, vals in tech_stack.items():
        if g not in ordered_groups and vals:
            groups.append((g, vals))

    width, height = CANVAS_WIDTH, 316
    parts = [svg_open(width, height, "Technology Matrix", colors)]
    parts.append(
        section_header(24, 18, width - 48, "05", "TECHNOLOGY MATRIX", "STACK // MODULES", colors, mono)
    )

    card_w = 274
    card_h = 112
    gap_x = 15
    gap_y = 14
    x0 = 24
    y0 = 54
    accents = [primary_green, cyan, primary_green, amber, cyan, primary_green]

    for idx, (category, items) in enumerate(groups[:6]):
        col = idx % 3
        row = idx // 3
        cx = x0 + col * (card_w + gap_x)
        cy = y0 + row * (card_h + gap_y)
        ac = accents[idx % len(accents)]

        parts.append(
            f'<rect x="{cx}" y="{cy}" width="{card_w}" height="{card_h}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
        )
        parts.append(corner_brackets(cx + 5, cy + 5, card_w - 10, card_h - 10, muted_green, size=5, stroke_width=0.9))
        parts.append(_render_pixel_icon(cx + 14, cy + 14, category, ac))
        parts.append(
            f'<text x="{cx + 36}" y="{cy + 25}" fill="{ac}" font-family="{esc(mono)}" font-size="11" font-weight="800" letter-spacing="1.1">{esc(category.upper())}</text>'
        )
        parts.append(
            f'<line x1="{cx + 14}" y1="{cy + 36}" x2="{cx + card_w - 14}" y2="{cy + 36}" stroke="{border}" stroke-width="1" />'
        )

        px = cx + 14
        py = cy + 46
        for tech in items:
            pw = len(tech) * 6.2 + 12
            if px + pw > cx + card_w - 12:
                px = cx + 14
                py += 24
                if py > cy + card_h - 22:
                    break
            parts.append(
                f'<rect x="{px:.1f}" y="{py}" width="{pw:.1f}" height="20" rx="4" fill="{secondary_bg}" stroke="{border}" stroke-width="0.9" />'
                f'<text x="{px + pw / 2:.1f}" y="{py + 13}" text-anchor="middle" fill="{primary_text}" font-family="{esc(mono)}" font-size="9.5">{esc(tech)}</text>'
            )
            px += pw + 6

    parts.append(
        f'<text x="{width - 24}" y="{height - 10}" text-anchor="end" fill="{secondary_text}" font-family="{esc(mono)}" font-size="9">CONFIG SOURCE: config/profile.json</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)
