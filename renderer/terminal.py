"""Render assets/terminal.svg — Simulated Animated Terminal Console."""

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


def render_terminal(profile_cfg: dict[str, Any]) -> str:
    colors = get_colors(profile_cfg)
    mono = get_mono_font(profile_cfg)
    dev = profile_cfg.get("developer") or {}

    card_bg = colors.get("card_bg", "#0B1910")
    secondary_bg = colors.get("secondary_bg", "#07130B")
    primary_green = colors.get("primary_green", "#00FF66")
    muted_green = colors.get("muted_green", "#387A50")
    primary_text = colors.get("primary_text", "#E8F5EC")
    secondary_text = colors.get("secondary_text", "#82988A")
    cyan = colors.get("cyan_accent", "#00E5FF")
    amber = colors.get("amber_accent", "#FFB000")
    border = colors.get("border", "#173A26")

    commands = list(dev.get("terminal_commands") or [])[:5]
    row_h = 34
    th = 68 + len(commands) * row_h
    width = CANVAS_WIDTH
    height = 74 + th

    parts = [svg_open(width, height, "Simulated Terminal Console", colors)]
    parts.append(
        section_header(
            24,
            18,
            width - 48,
            "11",
            "TERMINAL CONSOLE",
            "SIMULATED // DECORATIVE",
            colors,
            mono,
        )
    )

    tx, ty, tw = 24, 52, width - 48
    parts.append(
        f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
    )
    parts.append(
        f'<rect x="{tx}" y="{ty}" width="{tw}" height="28" rx="8" fill="{secondary_bg}" />'
    )
    parts.append(f'<line x1="{tx}" y1="{ty + 28}" x2="{tx + tw}" y2="{ty + 28}" stroke="{border}" stroke-width="1" />')
    parts.append(f'<circle cx="{tx + 18}" cy="{ty + 14}" r="4" fill="{primary_green}" />')
    parts.append(f'<circle cx="{tx + 32}" cy="{ty + 14}" r="4" fill="{cyan}" />')
    parts.append(f'<circle cx="{tx + 46}" cy="{ty + 14}" r="4" fill="{amber}" />')
    parts.append(
        f'<text x="{tx + 64}" y="{ty + 18}" fill="{secondary_text}" font-family="{esc(mono)}" font-size="10">adithyen@cyber-os:~ (decorative session preview)</text>'
    )

    cy = ty + 50
    for idx, entry in enumerate(commands):
        cmd = str(entry.get("cmd") or "")
        out = str(entry.get("out") or "")
        parts.append(
            f'<text x="{tx + 18}" y="{cy}" fill="{primary_green}" font-family="{esc(mono)}" font-size="11.5" font-weight="700">{esc(truncate(cmd, 74))}</text>'
        )
        parts.append(
            f'<text x="{tx + 34}" y="{cy + 15}" fill="{primary_text if idx == len(commands) - 1 else secondary_text}" font-family="{esc(mono)}" font-size="10.5">{esc(truncate(out, 88))}</text>'
        )
        cy += row_h

    parts.append(
        f'<text x="{tx + 18}" y="{cy + 4}" fill="{primary_green}" font-family="{esc(mono)}" font-size="11.5" font-weight="700">$</text>'
    )
    parts.append(
        f'<rect x="{tx + 32}" y="{cy - 7}" width="8" height="14" rx="1.5" fill="{primary_green}" filter="url(#neon-glow)">'
        f'<animate attributeName="opacity" values="1;1;0;0;1" dur="1.05s" repeatCount="indefinite" />'
        f'</rect>'
    )
    parts.append(
        f'<text x="{tx + tw - 18}" y="{cy + 4}" text-anchor="end" fill="{muted_green}" font-family="{esc(mono)}" font-size="9.5">NOTE: SIMULATED TERMINAL OUTPUT</text>'
    )

    parts.append("</svg>")
    return "\n".join(parts)
