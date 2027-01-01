"""Render assets/projects.svg — two-column featured project showcase cards."""

from __future__ import annotations

import math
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
    wrap_lines,
)


def render_projects(profile_cfg: dict[str, Any], projects: list[dict[str, Any]]) -> str:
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

    sans = fonts.get("primary", "sans-serif")
    mono = fonts.get("secondary", "monospace")

    rows = max(1, math.ceil(len(projects) / 2))
    card_w = 418
    card_h = 186
    gap_x = 16
    gap_y = 14
    x0 = 24
    y0 = 56
    width = CANVAS_WIDTH
    height = y0 + rows * card_h + (rows - 1) * gap_y + 22

    parts = [svg_open(width, height, "Featured Projects Showcase", colors)]
    parts.append(
        section_header(
            24,
            20,
            width - 48,
            "05",
            "FEATURED PROJECTS",
            f"{len(projects)} MODULES",
            colors,
            fonts,
        )
    )

    for idx, proj in enumerate(projects):
        col = idx % 2
        row = idx // 2
        cx = x0 + col * (card_w + gap_x)
        cy = y0 + row * (card_h + gap_y)

        is_live = bool(proj.get("is_live"))
        status_text = "LIVE REPO" if is_live else "CONFIGURED"
        status_color = primary_green if is_live else secondary_text

        parts.append(
            f'<rect x="{cx}" y="{cy}" width="{card_w}" height="{card_h}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
        )
        parts.append(corner_brackets(cx + 6, cy + 6, card_w - 12, card_h - 12, muted_green, size=5, stroke_width=0.9))

        # Card Header
        parts.append(
            f'<rect x="{cx + 16}" y="{cy + 18}" width="9" height="9" rx="2" fill="{primary_green if is_live else secondary_green}" />'
        )
        parts.append(
            f'<text x="{cx + 32}" y="{cy + 27}" fill="{primary_text}" font-family="{esc(mono)}" font-size="13" font-weight="800">{esc(truncate(proj["name"].upper(), 24))}</text>'
        )
        badge_w = len(status_text) * 6.5 + 14
        badge_x = cx + card_w - 14 - badge_w
        parts.append(
            f'<rect x="{badge_x:.1f}" y="{cy + 13}" width="{badge_w:.1f}" height="18" rx="4" fill="{secondary_bg}" stroke="{border}" stroke-width="0.9" />'
        )
        parts.append(
            f'<text x="{badge_x + badge_w / 2:.1f}" y="{cy + 25}" text-anchor="middle" fill="{status_color}" font-family="{esc(mono)}" font-size="9" font-weight="700">{esc(status_text)}</text>'
        )

        # Description (2 wrapped lines)
        desc_lines = wrap_lines(proj.get("description") or "", width=54, max_lines=2)
        dy = cy + 50
        for line in desc_lines:
            parts.append(
                f'<text x="{cx + 16}" y="{dy}" fill="{secondary_text}" font-family="{esc(sans)}" font-size="11.5">{esc(line)}</text>'
            )
            dy += 16

        # Tech Pills (supports clean 2-row wrapping)
        px = cx + 16
        py = cy + 90
        for tech in proj.get("technologies") or []:
            pw = len(tech) * 6.1 + 12
            if px + pw > cx + card_w - 14:
                px = cx + 16
                py += 24
                if py > cy + 120:
                    break
            parts.append(
                f'<rect x="{px:.1f}" y="{py}" width="{pw:.1f}" height="19" rx="4" fill="{secondary_bg}" stroke="{border}" stroke-width="0.9" />'
            )
            parts.append(
                f'<text x="{px + pw / 2:.1f}" y="{py + 13}" text-anchor="middle" fill="{primary_green}" font-family="{esc(mono)}" font-size="9.5">{esc(tech)}</text>'
            )
            px += pw + 6

        # Footer metadata bar
        parts.append(
            f'<line x1="{cx + 16}" y1="{cy + 144}" x2="{cx + card_w - 16}" y2="{cy + 144}" stroke="{border}" stroke-width="1" />'
        )
        lang = proj.get("primary_language") or "N/A"
        parts.append(
            f'<circle cx="{cx + 21}" cy="{cy + 163}" r="3.5" fill="{primary_green}" />'
        )
        parts.append(
            f'<text x="{cx + 30}" y="{cy + 167}" fill="{primary_text}" font-family="{esc(mono)}" font-size="10">{esc(truncate(lang, 14))}</text>'
        )

        if is_live:
            stars = proj.get("stars") if proj.get("stars") is not None else 0
            forks = proj.get("forks") if proj.get("forks") is not None else 0
            upd = proj.get("updated_at") or "—"
            meta_txt = f"STARS:{stars}  FORKS:{forks}  {upd}"
            parts.append(
                f'<text x="{cx + 114}" y="{cy + 167}" fill="{secondary_text}" font-family="{esc(mono)}" font-size="9.5">{esc(meta_txt)}</text>'
            )
            short_slug = (proj.get("repo") or "").split("/")[-1]
            repo_label = truncate(short_slug, 20)
            parts.append(
                f'<text x="{cx + card_w - 16}" y="{cy + 167}" text-anchor="end" fill="{muted_green}" font-family="{esc(mono)}" font-size="9.5">{esc(repo_label)}</text>'
            )
        else:
            right_lbl = truncate(proj.get("url") or "REPO CONFIGURABLE", 24)
            parts.append(
                f'<text x="{cx + card_w - 16}" y="{cy + 167}" text-anchor="end" fill="{muted_green}" font-family="{esc(mono)}" font-size="9.5">{esc(right_lbl)}</text>'
            )

    parts.append("</svg>")
    return "\n".join(parts)
