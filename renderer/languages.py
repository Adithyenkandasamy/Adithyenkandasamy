"""Render assets/languages.svg — proportional language distribution from byte counts."""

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

BAR_PALETTE = [
    "#00FF66",
    "#00C853",
    "#078C45",
    "#00A84F",
    "#397A55",
    "#1E5638",
]


def _format_bytes(num_bytes: int) -> str:
    if num_bytes >= 1_000_000:
        return f"{num_bytes / 1_000_000:.1f} MB"
    if num_bytes >= 1_000:
        return f"{num_bytes / 1_000:.0f} KB"
    return f"{num_bytes} B"


def render_languages(profile_cfg: dict[str, Any], lang_data: dict[str, Any]) -> str:
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)

    card_bg = colors.get("card_bg", "#0B1710")
    secondary_bg = colors.get("secondary_bg", "#08140D")
    primary_green = colors.get("primary_green", "#00FF66")
    muted_green = colors.get("muted_green", "#397A55")
    primary_text = colors.get("primary_text", "#E8F5EC")
    secondary_text = colors.get("secondary_text", "#8AA596")
    border = colors.get("border", "#173A26")
    mono = fonts.get("secondary", "monospace")

    items = list(lang_data.get("languages") or [])
    row_count = max(1, len(items))
    width = CANVAS_WIDTH
    card_h = 68 + row_count * 30
    height = 76 + card_h

    parts = [svg_open(width, height, "Programming Language Distribution", colors)]
    badge = (
        f"{lang_data.get('repo_count', 0)} REPOS // {_format_bytes(int(lang_data.get('total_bytes') or 0))}"
        if lang_data.get("available")
        else "NO DATA"
    )
    parts.append(
        section_header(24, 20, width - 48, "04", "LANGUAGE DISTRIBUTION", badge, colors, fonts)
    )

    parts.append(
        f'<rect x="24" y="54" width="{width - 48}" height="{card_h}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
    )

    if not lang_data.get("available") or not items:
        parts.append(
            f'<text x="{width / 2:.1f}" y="{54 + card_h / 2:.1f}" text-anchor="middle" fill="{secondary_text}" font-family="{esc(mono)}" font-size="12">LANGUAGE BYTE STATISTICS UNAVAILABLE</text>'
        )
        parts.append("</svg>")
        return "\n".join(parts)

    # Stacked proportional overview bar
    bar_x = 40
    bar_y = 72
    bar_w = width - 80
    bar_h = 12
    parts.append(
        f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4" fill="{secondary_bg}" stroke="{border}" stroke-width="0.8" />'
    )
    cursor_x = float(bar_x)
    for idx, item in enumerate(items):
        seg_color = BAR_PALETTE[idx % len(BAR_PALETTE)]
        seg_w = (float(item["percent"]) / 100.0) * bar_w
        if idx == len(items) - 1:
            seg_w = max(0.0, (bar_x + bar_w) - cursor_x)
        if seg_w > 0.5:
            parts.append(
                f'<rect x="{cursor_x:.2f}" y="{bar_y}" width="{seg_w:.2f}" height="{bar_h}" rx="2" fill="{seg_color}" />'
            )
        cursor_x += seg_w

    # Individual horizontal bars
    track_x = 204
    track_w = 498
    ry = 112
    for idx, item in enumerate(items):
        seg_color = BAR_PALETTE[idx % len(BAR_PALETTE)]
        name = truncate(item["name"].upper(), 16)
        pct = float(item["percent"])
        size_lbl = _format_bytes(int(item["bytes"]))
        fill_w = max(4.0, (pct / 100.0) * track_w)

        parts.append(
            f'<rect x="40" y="{ry - 9}" width="9" height="9" rx="2" fill="{seg_color}" />'
        )
        parts.append(
            f'<text x="58" y="{ry}" fill="{primary_text}" font-family="{esc(mono)}" font-size="11" font-weight="700">{esc(name)}</text>'
        )
        parts.append(
            f'<rect x="{track_x}" y="{ry - 10}" width="{track_w}" height="12" rx="3" fill="{secondary_bg}" stroke="{border}" stroke-width="0.8" />'
        )
        parts.append(
            f'<rect x="{track_x}" y="{ry - 10}" width="{fill_w:.1f}" height="12" rx="3" fill="{seg_color}" />'
        )
        # Subtle pixel ticks over the bar for cyber-grid look
        for tick in range(track_x + 24, track_x + track_w, 24):
            parts.append(
                f'<line x1="{tick}" y1="{ry - 10}" x2="{tick}" y2="{ry + 2}" stroke="{card_bg}" stroke-width="1" opacity="0.55" />'
            )
        parts.append(
            f'<text x="718" y="{ry}" fill="{primary_green if idx == 0 else primary_text}" font-family="{esc(mono)}" font-size="11" font-weight="700">{pct:.1f}%</text>'
        )
        parts.append(
            f'<text x="860" y="{ry}" text-anchor="end" fill="{muted_green}" font-family="{esc(mono)}" font-size="10">{esc(size_lbl)}</text>'
        )
        ry += 30

    parts.append("</svg>")
    return "\n".join(parts)
