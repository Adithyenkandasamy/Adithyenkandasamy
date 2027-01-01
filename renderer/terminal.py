"""Render assets/terminal.svg — animated developer OS terminal block."""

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


def render_terminal(profile_cfg: dict[str, Any]) -> str:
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
    term = fonts.get("terminal", "monospace")

    checks = list(dev.get("terminal_checks") or [
        "Backend development",
        "Cloud exploration",
        "Open source contribution",
        "System design",
    ])[:4]
    motto = dev.get("motto") or "BUILD. BREAK. LEARN. REPEAT."

    width, height = CANVAS_WIDTH, 300
    parts = [svg_open(width, height, "Developer Terminal Session", colors)]
    parts.append(
        section_header(24, 20, width - 48, "07", "RUNTIME TERMINAL", "SESSION // ACTIVE", colors, fonts)
    )

    tx, ty, tw, th = 24, 54, width - 48, 224
    parts.append(
        f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
    )
    parts.append(
        f'<rect x="{tx}" y="{ty}" width="{tw}" height="28" rx="8" fill="{secondary_bg}" />'
    )
    parts.append(f'<line x1="{tx}" y1="{ty + 28}" x2="{tx + tw}" y2="{ty + 28}" stroke="{border}" stroke-width="1" />')
    parts.append(f'<circle cx="{tx + 18}" cy="{ty + 14}" r="4" fill="{primary_green}" />')
    parts.append(f'<circle cx="{tx + 32}" cy="{ty + 14}" r="4" fill="{secondary_green}" />')
    parts.append(f'<circle cx="{tx + 46}" cy="{ty + 14}" r="4" fill="{muted_green}" />')
    parts.append(
        f'<text x="{tx + 64}" y="{ty + 18}" fill="{secondary_text}" font-family="{esc(term)}" font-size="10.5">adithyen@dev-os:~/workspace (main)</text>'
    )

    cy = ty + 52
    parts.append(
        f'<text x="{tx + 20}" y="{cy}" fill="{primary_green}" font-family="{esc(term)}" font-size="12" font-weight="700">$ git status</text>'
    )
    cy += 20
    parts.append(
        f'<text x="{tx + 20}" y="{cy}" fill="{secondary_text}" font-family="{esc(term)}" font-size="11.5">On branch main — working tree synchronized</text>'
    )
    cy += 24

    for item in checks:
        parts.append(
            f'<text x="{tx + 20}" y="{cy}" fill="{primary_green}" font-family="{esc(term)}" font-size="11.5" font-weight="700">[ OK ]</text>'
            f'<text x="{tx + 76}" y="{cy}" fill="{primary_text}" font-family="{esc(term)}" font-size="11.5">{esc(truncate(item, 68))}</text>'
        )
        cy += 19

    cy += 10
    parts.append(
        f'<text x="{tx + 20}" y="{cy}" fill="{primary_green}" font-family="{esc(term)}" font-size="12" font-weight="700">$ echo &quot;{esc(motto)}&quot;</text>'
    )
    cy += 20
    parts.append(
        f'<text x="{tx + 20}" y="{cy}" fill="{primary_text}" font-family="{esc(term)}" font-size="12.5" font-weight="800" letter-spacing="1.2">{esc(motto)}</text>'
    )
    cy += 22
    parts.append(
        f'<text x="{tx + 20}" y="{cy}" fill="{primary_green}" font-family="{esc(term)}" font-size="12" font-weight="700">$</text>'
    )
    parts.append(
        f'<rect x="{tx + 34}" y="{cy - 11}" width="8" height="14" rx="1.5" fill="{primary_green}" filter="url(#neon-glow)">'
        f'<animate attributeName="opacity" values="1;1;0;0;1" dur="1.05s" repeatCount="indefinite" />'
        f'</rect>'
    )

    parts.append("</svg>")
    return "\n".join(parts)
