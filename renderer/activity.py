"""Render assets/activity.svg — Terminal log format GitHub Activity Timeline."""

from __future__ import annotations

from typing import Any

from renderer.common import (
    CANVAS_WIDTH,
    esc,
    get_colors,
    get_mono_font,
    section_header,
    svg_open,
    truncate,
)


def render_activity(profile_cfg: dict[str, Any], activity: dict[str, Any]) -> str:
    colors = get_colors(profile_cfg)
    mono = get_mono_font(profile_cfg)

    card_bg = colors.get("card_bg", "#0B1910")
    secondary_bg = colors.get("secondary_bg", "#07130B")
    primary_green = colors.get("primary_green", "#00FF66")
    secondary_green = colors.get("secondary_green", "#00B84D")
    muted_green = colors.get("muted_green", "#387A50")
    primary_text = colors.get("primary_text", "#E8F5EC")
    secondary_text = colors.get("secondary_text", "#82988A")
    cyan = colors.get("cyan_accent", "#00E5FF")
    amber = colors.get("amber_accent", "#FFB000")
    border = colors.get("border", "#173A26")

    items = list(activity.get("items") or [])
    row_count = max(1, len(items))
    card_h = 34 + row_count * 30
    width = CANVAS_WIDTH
    height = 74 + card_h

    parts = [svg_open(width, height, "GitHub Activity Timeline", colors)]
    badge = f"{len(items)} PUBLIC EVENTS" if items else "NO EVENTS"
    parts.append(
        section_header(24, 18, width - 48, "10", "ACTIVITY TIMELINE", badge, colors, mono)
    )

    parts.append(
        f'<rect x="24" y="52" width="{width - 48}" height="{card_h}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
    )

    if not items:
        parts.append(
            f'<text x="{width / 2:.1f}" y="{52 + card_h / 2 + 4:.1f}" text-anchor="middle" fill="{secondary_text}" font-family="{esc(mono)}" font-size="12">NO RECENT PUBLIC EVENTS AVAILABLE</text>'
        )
        parts.append("</svg>")
        return "\n".join(parts)

    kind_colors = {
        "PUSH": primary_green,
        "CREATE": cyan,
        "PR": amber,
        "ISSUE": amber,
        "COMMENT": secondary_green,
        "REVIEW": cyan,
    }

    ry = 82
    for item in items:
        kind = truncate(item.get("kind", "EVENT"), 8)
        label = truncate(item.get("label", ""), 60)
        dt = item.get("date", "") or "—"
        kc = kind_colors.get(kind, primary_green)

        parts.append(
            f'<text x="38" y="{ry}" fill="{muted_green}" font-family="{esc(mono)}" font-size="10">[{esc(dt)}]</text>'
        )
        parts.append(
            f'<rect x="124" y="{ry - 12}" width="64" height="16" rx="3" fill="{secondary_bg}" stroke="{border}" stroke-width="0.8" />'
            f'<text x="156" y="{ry - 1}" text-anchor="middle" fill="{kc}" font-family="{esc(mono)}" font-size="9" font-weight="700">{esc(kind)}</text>'
        )
        parts.append(
            f'<text x="200" y="{ry}" fill="{primary_text}" font-family="{esc(mono)}" font-size="11">{esc(label)}</text>'
        )
        parts.append(
            f'<text x="860" y="{ry}" text-anchor="end" fill="{secondary_green}" font-family="{esc(mono)}" font-size="9.5">LOGGED</text>'
        )
        ry += 30

    parts.append("</svg>")
    return "\n".join(parts)
