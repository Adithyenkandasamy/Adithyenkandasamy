"""Render assets/system.svg — Live ASCII System Information Panel."""

from __future__ import annotations

from typing import Any

from renderer.common import (
    CANVAS_WIDTH,
    corner_brackets,
    esc,
    format_num,
    get_colors,
    get_mono_font,
    section_header,
    svg_open,
    truncate,
)


def render_system(profile_cfg: dict[str, Any], telemetry: dict[str, Any]) -> str:
    colors = get_colors(profile_cfg)
    mono = get_mono_font(profile_cfg)

    card_bg = colors.get("card_bg", "#0B1910")
    primary_green = colors.get("primary_green", "#00FF66")
    secondary_green = colors.get("secondary_green", "#00B84D")
    muted_green = colors.get("muted_green", "#387A50")
    primary_text = colors.get("primary_text", "#E8F5EC")
    secondary_text = colors.get("secondary_text", "#82988A")
    cyan = colors.get("cyan_accent", "#00E5FF")
    amber = colors.get("amber_accent", "#FFB000")
    border = colors.get("border", "#173A26")

    rows = [
        ("USERNAME", f"@{telemetry.get('username')}", primary_green),
        ("ROLE", truncate(str(telemetry.get("role")), 68), primary_text),
        ("GITHUB ACCOUNT", str(telemetry.get("github_account")), cyan),
        ("PUBLIC REPOSITORIES", format_num(telemetry.get("public_repos")), primary_green),
        ("FOLLOWERS / FOLLOWING", f"{format_num(telemetry.get('followers'))} / {format_num(telemetry.get('following'))}", primary_text),
        ("TOTAL STARS", format_num(telemetry.get("total_stars")), amber),
        ("CURRENT STATUS", str(telemetry.get("current_status")), primary_green),
        ("LAST SYNC (UTC)", str(telemetry.get("last_updated_utc")), secondary_text),
    ]

    width, height = CANVAS_WIDTH, 294
    parts = [svg_open(width, height, "Live System Information", colors)]
    parts.append(
        section_header(
            24,
            18,
            width - 48,
            "02",
            "LIVE SYSTEM INFORMATION",
            "SCHEDULED SYNC // 6H",
            colors,
            mono,
            accent=cyan,
        )
    )

    bx, by, bw, bh = 24, 52, width - 48, 222
    parts.append(
        f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
    )
    parts.append(corner_brackets(bx + 6, by + 6, bw - 12, bh - 12, muted_green, size=6, stroke_width=1))

    parts.append(
        f'<text x="{bx + 18}" y="{by + 24}" fill="{secondary_green}" font-family="{esc(mono)}" font-size="10.5">+--[ /proc/github/sysinfo ]-----------------------------------------------------------------------+</text>'
    )

    ry = by + 48
    for key, val, val_color in rows:
        parts.append(
            f'<text x="{bx + 20}" y="{ry}" fill="{secondary_text}" font-family="{esc(mono)}" font-size="11" font-weight="700">| {esc(key.ljust(22))}:</text>'
        )
        parts.append(
            f'<text x="{bx + 206}" y="{ry}" fill="{val_color}" font-family="{esc(mono)}" font-size="11.5" font-weight="700">{esc(truncate(val, 68))}</text>'
        )
        parts.append(
            f'<text x="{bx + bw - 20}" y="{ry}" text-anchor="end" fill="{muted_green}" font-family="{esc(mono)}" font-size="10.5">|</text>'
        )
        ry += 21

    parts.append(
        f'<text x="{bx + 18}" y="{by + bh - 12}" fill="{secondary_green}" font-family="{esc(mono)}" font-size="10.5">+--------------------------------------------------------------------------------------------------+</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)
