"""Render assets/activity.svg — recent public GitHub activity timeline."""

from __future__ import annotations

from typing import Any

from renderer.common import (
    CANVAS_WIDTH,
    esc,
    get_colors,
    get_fonts,
    section_header,
    svg_open,
    truncate,
)


def render_activity(profile_cfg: dict[str, Any], activity: dict[str, Any]) -> str:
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

    items = list(activity.get("items") or [])
    row_count = max(1, len(items))
    card_h = 34 + row_count * 32
    width = CANVAS_WIDTH
    height = 76 + card_h

    parts = [svg_open(width, height, "Recent GitHub Activity Timeline", colors)]
    badge = f"{len(items)} RECENT EVENTS" if items else "PUBLIC STREAM"
    parts.append(
        section_header(24, 20, width - 48, "06", "ACTIVITY TIMELINE", badge, colors, fonts)
    )

    parts.append(
        f'<rect x="24" y="54" width="{width - 48}" height="{card_h}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
    )

    if not items:
        parts.append(
            f'<text x="{width / 2:.1f}" y="{54 + card_h / 2 + 4:.1f}" text-anchor="middle" fill="{secondary_text}" font-family="{esc(mono)}" font-size="12">NO RECENT PUBLIC EVENTS AVAILABLE</text>'
        )
        parts.append("</svg>")
        return "\n".join(parts)

    rail_x = 48
    top_y = 86
    bot_y = 86 + (len(items) - 1) * 32
    if len(items) > 1:
        parts.append(
            f'<line x1="{rail_x}" y1="{top_y}" x2="{rail_x}" y2="{bot_y}" stroke="{border}" stroke-width="1.5" />'
        )

    ry = top_y
    for idx, item in enumerate(items):
        kind = truncate(item.get("kind", "EVENT"), 8)
        label = truncate(item.get("label", ""), 66)
        dt = item.get("date", "")
        dot_color = primary_green if idx == 0 else secondary_green

        parts.append(
            f'<circle cx="{rail_x}" cy="{ry - 4}" r="4.5" fill="{dot_color}" {"filter=\"url(#neon-glow)\"" if idx == 0 else ""} />'
        )
        parts.append(
            f'<rect x="66" y="{ry - 14}" width="68" height="18" rx="4" fill="{secondary_bg}" stroke="{border}" stroke-width="0.8" />'
        )
        parts.append(
            f'<text x="100" y="{ry - 1}" text-anchor="middle" fill="{primary_green}" font-family="{esc(mono)}" font-size="9.5" font-weight="700">{esc(kind)}</text>'
        )
        parts.append(
            f'<text x="148" y="{ry}" fill="{primary_text}" font-family="{esc(mono)}" font-size="11.5">{esc(label)}</text>'
        )
        parts.append(
            f'<text x="858" y="{ry}" text-anchor="end" fill="{muted_green}" font-family="{esc(mono)}" font-size="10">{esc(dt)}</text>'
        )
        ry += 32

    parts.append("</svg>")
    return "\n".join(parts)
