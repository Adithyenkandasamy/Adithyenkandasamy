"""Render assets/profile.svg — Developer Profile & Current Operations."""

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
    truncate,
)


def render_profile(profile_cfg: dict[str, Any]) -> str:
    colors = get_colors(profile_cfg)
    mono = get_mono_font(profile_cfg)
    dev = profile_cfg.get("developer") or {}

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

    name = dev.get("name") or "Adithyen K"
    roles = list(dev.get("roles") or [])[:4]
    interests = list(dev.get("interests") or [])[:6]
    ops = list(dev.get("operations") or ["BUILDING", "LEARNING", "CONTRIBUTING"])[:3]

    width, height = CANVAS_WIDTH, 286
    parts = [svg_open(width, height, "Developer Profile and Current Operations", colors)]
    parts.append(
        section_header(24, 18, width - 48, "03", "DEVELOPER PROFILE & OPERATIONS", "IDENTITY // RUNTIME", colors, mono)
    )

    # Left Panel: Roles & Identity
    lx, ly, lw, lh = 24, 52, 418, 214
    parts.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />')
    parts.append(corner_brackets(lx + 6, ly + 6, lw - 12, lh - 12, muted_green, size=6, stroke_width=1))
    parts.append(f'<text x="{lx + 18}" y="{ly + 26}" fill="{primary_green}" font-family="{esc(mono)}" font-size="11.5" font-weight="700">$ whoami --roles</text>')
    parts.append(f'<text x="{lx + 18}" y="{ly + 46}" fill="{primary_text}" font-family="{esc(mono)}" font-size="13" font-weight="800">{esc(name)}</text>')

    ry = ly + 68
    for r in roles:
        parts.append(
            f'<text x="{lx + 18}" y="{ry}" fill="{cyan}" font-family="{esc(mono)}" font-size="11">&gt;</text>'
            f'<text x="{lx + 32}" y="{ry}" fill="{primary_text}" font-family="{esc(mono)}" font-size="11">{esc(truncate(r, 42))}</text>'
        )
        ry += 20

    parts.append(f'<text x="{lx + 18}" y="{ly + 162}" fill="{primary_green}" font-family="{esc(mono)}" font-size="11.5" font-weight="700">$ echo $CURRENT_OPERATIONS</text>')
    ox = lx + 18
    op_colors = [primary_green, cyan, amber]
    for idx, op in enumerate(ops):
        oc = op_colors[idx % len(op_colors)]
        ow = len(op) * 6.8 + 26
        parts.append(
            f'<rect x="{ox:.1f}" y="{ly + 174}" width="{ow:.1f}" height="22" rx="4" fill="{secondary_bg}" stroke="{border}" stroke-width="1" />'
            f'<circle cx="{ox + 10:.1f}" cy="{ly + 185}" r="3" fill="{oc}" />'
            f'<text x="{ox + 18:.1f}" y="{ly + 189}" fill="{oc}" font-family="{esc(mono)}" font-size="10" font-weight="700">{esc(op.upper())}</text>'
        )
        ox += ow + 8

    # Right Panel: Focus Domains
    rx, ry_box, rw, rh = 458, 52, 418, 214
    parts.append(f'<rect x="{rx}" y="{ry_box}" width="{rw}" height="{rh}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />')
    parts.append(corner_brackets(rx + 6, ry_box + 6, rw - 12, rh - 12, muted_green, size=6, stroke_width=1))
    parts.append(f'<text x="{rx + 18}" y="{ry_box + 26}" fill="{amber}" font-family="{esc(mono)}" font-size="11.5" font-weight="700">$ cat /etc/focus_domains.conf</text>')
    parts.append(f'<line x1="{rx + 18}" y1="{ry_box + 36}" x2="{rx + rw - 18}" y2="{ry_box + 36}" stroke="{border}" stroke-width="1" />')

    iy = ry_box + 58
    for idx, interest in enumerate(interests):
        tag = f"0{idx + 1}"
        parts.append(
            f'<text x="{rx + 18}" y="{iy}" fill="{secondary_green}" font-family="{esc(mono)}" font-size="10.5">[{tag}]</text>'
            f'<text x="{rx + 56}" y="{iy}" fill="{primary_text}" font-family="{esc(mono)}" font-size="11">{esc(truncate(interest, 40))}</text>'
        )
        iy += 24

    parts.append("</svg>")
    return "\n".join(parts)
