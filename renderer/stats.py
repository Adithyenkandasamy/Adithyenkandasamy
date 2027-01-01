"""Render assets/stats.svg — live GitHub statistics cards."""

from __future__ import annotations

from typing import Any

from renderer.common import (
    CANVAS_WIDTH,
    corner_brackets,
    esc,
    format_num,
    get_colors,
    get_fonts,
    section_header,
    svg_open,
)


def render_stats(profile_cfg: dict[str, Any], stats: dict[str, Any]) -> str:
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)

    card_bg = colors.get("card_bg", "#0B1710")
    secondary_bg = colors.get("secondary_bg", "#08140D")
    primary_green = colors.get("primary_green", "#00FF66")
    secondary_green = colors.get("secondary_green", "#00A84F")
    muted_green = colors.get("muted_green", "#397A55")
    primary_text = colors.get("primary_text", "#E8F5EC")
    secondary_text = colors.get("secondary_text", "#8AA596")
    border = colors.get("border", "#173A26")
    mono = fonts.get("secondary", "monospace")

    cards = [
        ("REPOSITORIES", stats.get("public_repos"), "PUBLIC REPOS"),
        ("TOTAL STARS", stats.get("total_stars"), "EARNED STARS"),
        ("TOTAL FORKS", stats.get("total_forks"), "REPO FORKS"),
        ("FOLLOWERS", stats.get("followers"), "GITHUB NETWORK"),
        ("FOLLOWING", stats.get("following"), "DEVELOPERS"),
        ("CONTRIBUTIONS", stats.get("total_contributions"), "LAST 12 MONTHS"),
        ("COMMIT ACTIVITY", stats.get("commit_activity"), "ANNUAL COMMITS"),
        ("OPEN SOURCE", stats.get("open_source_contributions"), "PRS / ISSUES / REV"),
    ]

    width, height = CANVAS_WIDTH, 266
    parts = [svg_open(width, height, "Live GitHub Statistics", colors)]
    badge = "LIVE TELEMETRY" if stats.get("user_found") else "OFFLINE CACHE"
    parts.append(section_header(24, 20, width - 48, "02", "LIVE GITHUB STATISTICS", badge, colors, fonts))

    card_w = 202
    card_h = 90
    gap_x = 14
    gap_y = 14
    x0 = 24
    y0 = 56

    for idx, (label, val, sublabel) in enumerate(cards):
        col = idx % 4
        row = idx // 4
        cx = x0 + col * (card_w + gap_x)
        cy = y0 + row * (card_h + gap_y)
        val_str = format_num(val)
        val_color = primary_green if val is not None else muted_green

        parts.append(
            f'<rect x="{cx}" y="{cy}" width="{card_w}" height="{card_h}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
        )
        parts.append(corner_brackets(cx + 5, cy + 5, card_w - 10, card_h - 10, muted_green, size=5, stroke_width=0.9))
        parts.append(
            f'<text x="{cx + 14}" y="{cy + 21}" fill="{secondary_text}" font-family="{esc(mono)}" font-size="10" font-weight="700" letter-spacing="1">{esc(label)}</text>'
        )
        parts.append(
            f'<text x="{cx + card_w / 2:.1f}" y="{cy + 53}" text-anchor="middle" fill="{val_color}" font-family="{esc(mono)}" font-size="25" font-weight="800">{esc(val_str)}</text>'
        )
        parts.append(
            f'<text x="{cx + card_w / 2:.1f}" y="{cy + 69}" text-anchor="middle" fill="{muted_green}" font-family="{esc(mono)}" font-size="8.5" letter-spacing="0.6">{esc(sublabel)}</text>'
        )
        parts.append(
            f'<rect x="{cx + 14}" y="{cy + 77}" width="{card_w - 28}" height="3" rx="1.5" fill="{secondary_bg}" />'
        )
        bar_fill = secondary_green if val is not None else border
        bar_w = int((card_w - 28) * (0.78 if val else 0.25))
        parts.append(
            f'<rect x="{cx + 14}" y="{cy + 77}" width="{bar_w}" height="3" rx="1.5" fill="{bar_fill}" />'
        )

    parts.append("</svg>")
    return "\n".join(parts)
