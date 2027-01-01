"""Render assets/repositories.svg (Repository Radar) and assets/projects.svg (ASCII Project Cards)."""

from __future__ import annotations

import math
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
    wrap_lines,
)


def render_repository_radar(profile_cfg: dict[str, Any], radar_repos: list[dict[str, Any]]) -> str:
    """Render live Repository Radar table prioritizing featured repositories."""
    colors = get_colors(profile_cfg)
    mono = get_mono_font(profile_cfg)

    card_bg = colors.get("card_bg", "#0B1910")
    secondary_bg = colors.get("secondary_bg", "#07130B")
    primary_green = colors.get("primary_green", "#00FF66")
    muted_green = colors.get("muted_green", "#387A50")
    primary_text = colors.get("primary_text", "#E8F5EC")
    secondary_text = colors.get("secondary_text", "#82988A")
    cyan = colors.get("cyan_accent", "#00E5FF")
    amber = colors.get("amber_accent", "#FFB000")
    border = colors.get("border", "#173A26")

    row_count = max(1, len(radar_repos))
    card_h = 54 + row_count * 46
    width = CANVAS_WIDTH
    height = 74 + card_h

    parts = [svg_open(width, height, "Repository Radar", colors)]
    parts.append(
        section_header(
            24,
            18,
            width - 48,
            "08",
            "REPOSITORY RADAR",
            f"TOP {len(radar_repos)} LIVE REPOS",
            colors,
            mono,
            accent=cyan,
        )
    )

    parts.append(
        f'<rect x="24" y="52" width="{width - 48}" height="{card_h}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
    )
    parts.append(
        f'<text x="38" y="74" fill="{muted_green}" font-family="{esc(mono)}" font-size="10" font-weight="700">STATUS</text>'
        f'<text x="96" y="74" fill="{muted_green}" font-family="{esc(mono)}" font-size="10" font-weight="700">REPOSITORY / DESCRIPTION</text>'
        f'<text x="596" y="74" fill="{muted_green}" font-family="{esc(mono)}" font-size="10" font-weight="700">LANG</text>'
        f'<text x="706" y="74" fill="{muted_green}" font-family="{esc(mono)}" font-size="10" font-weight="700">STARS</text>'
        f'<text x="758" y="74" fill="{muted_green}" font-family="{esc(mono)}" font-size="10" font-weight="700">FORKS</text>'
        f'<text x="860" y="74" text-anchor="end" fill="{muted_green}" font-family="{esc(mono)}" font-size="10" font-weight="700">UPDATED</text>'
    )
    parts.append(
        f'<line x1="38" y1="84" x2="{width - 38}" y2="84" stroke="{border}" stroke-width="1" />'
    )

    if not radar_repos:
        parts.append(
            f'<text x="{width / 2:.1f}" y="122" text-anchor="middle" fill="{secondary_text}" font-family="{esc(mono)}" font-size="12">NO PUBLIC REPOSITORIES AVAILABLE</text>'
        )
        parts.append("</svg>")
        return "\n".join(parts)

    ry = 104
    for repo in radar_repos:
        is_feat = bool(repo.get("featured"))
        tag = "[FEAT]" if is_feat else "[LIVE]"
        tag_color = amber if is_feat else primary_green
        name = truncate(repo.get("name") or "", 26)
        desc = truncate(repo.get("description") or "", 52)
        lang = truncate(repo.get("language") or "N/A", 11)
        stars = str(repo.get("stars") or 0)
        forks = str(repo.get("forks") or 0)
        upd = repo.get("updated_at") or "—"
        url_lbl = truncate((repo.get("url") or "").replace("https://", ""), 46)

        parts.append(
            f'<rect x="38" y="{ry - 12}" width="48" height="16" rx="3" fill="{secondary_bg}" stroke="{border}" stroke-width="0.8" />'
            f'<text x="62" y="{ry - 1}" text-anchor="middle" fill="{tag_color}" font-family="{esc(mono)}" font-size="9" font-weight="700">{tag}</text>'
        )
        parts.append(
            f'<text x="96" y="{ry}" fill="{primary_text}" font-family="{esc(mono)}" font-size="11.5" font-weight="800">{esc(name)}</text>'
        )
        parts.append(
            f'<text x="96" y="{ry + 15}" fill="{secondary_text}" font-family="{esc(mono)}" font-size="9.5">{esc(desc)}  ({esc(url_lbl)})</text>'
        )
        parts.append(
            f'<text x="596" y="{ry}" fill="{cyan}" font-family="{esc(mono)}" font-size="10.5">{esc(lang)}</text>'
        )
        parts.append(
            f'<text x="706" y="{ry}" fill="{amber}" font-family="{esc(mono)}" font-size="10.5">{esc(stars)}</text>'
        )
        parts.append(
            f'<text x="758" y="{ry}" fill="{primary_text}" font-family="{esc(mono)}" font-size="10.5">{esc(forks)}</text>'
        )
        parts.append(
            f'<text x="860" y="{ry}" text-anchor="end" fill="{muted_green}" font-family="{esc(mono)}" font-size="10">{esc(upd)}</text>'
        )
        ry += 46

    parts.append("</svg>")
    return "\n".join(parts)


def render_projects(profile_cfg: dict[str, Any], projects: list[dict[str, Any]]) -> str:
    """Render Featured Project ASCII Cards with stack, verified features, and recent activity."""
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

    rows = max(1, math.ceil(len(projects) / 2))
    card_w = 418
    card_h = 224
    gap_x = 16
    gap_y = 14
    x0 = 24
    y0 = 54
    width = CANVAS_WIDTH
    height = y0 + rows * card_h + (rows - 1) * gap_y + 20

    parts = [svg_open(width, height, "Featured Projects Showcase", colors)]
    parts.append(
        section_header(
            24,
            18,
            width - 48,
            "09",
            "FEATURED PROJECTS // ASCII CARDS",
            f"{len(projects)} MODULES",
            colors,
            mono,
        )
    )

    for idx, proj in enumerate(projects):
        col = idx % 2
        row = idx // 2
        cx = x0 + col * (card_w + gap_x)
        cy = y0 + row * (card_h + gap_y)

        is_live = bool(proj.get("is_live"))
        status_text = "LIVE REPO" if is_live else "CONFIGURED"
        status_color = primary_green if is_live else amber

        parts.append(
            f'<rect x="{cx}" y="{cy}" width="{card_w}" height="{card_h}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
        )
        parts.append(corner_brackets(cx + 6, cy + 6, card_w - 12, card_h - 12, muted_green, size=5, stroke_width=0.9))

        parts.append(
            f'<text x="{cx + 14}" y="{cy + 22}" fill="{secondary_green}" font-family="{esc(mono)}" font-size="10">+--[ {esc(truncate(proj["name"].upper(), 22))} ]</text>'
        )
        badge_w = len(status_text) * 6.5 + 14
        badge_x = cx + card_w - 14 - badge_w
        parts.append(
            f'<rect x="{badge_x:.1f}" y="{cy + 10}" width="{badge_w:.1f}" height="17" rx="4" fill="{secondary_bg}" stroke="{border}" stroke-width="0.9" />'
            f'<text x="{badge_x + badge_w / 2:.1f}" y="{cy + 22}" text-anchor="middle" fill="{status_color}" font-family="{esc(mono)}" font-size="8.5" font-weight="700">{esc(status_text)}</text>'
        )

        # Description
        desc_lines = wrap_lines(proj.get("description") or "", width=52, max_lines=2)
        dy = cy + 44
        for line in desc_lines:
            parts.append(
                f'<text x="{cx + 16}" y="{dy}" fill="{primary_text}" font-family="{esc(mono)}" font-size="10.5">{esc(line)}</text>'
            )
            dy += 15

        # Verified features
        fy = cy + 80
        for feat in (proj.get("verified_features") or [])[:2]:
            parts.append(
                f'<text x="{cx + 16}" y="{fy}" fill="{cyan}" font-family="{esc(mono)}" font-size="9.5">* {esc(truncate(feat, 48))}</text>'
            )
            fy += 15

        # Tech Pills (2 rows supported)
        px = cx + 16
        py = cy + 114
        for tech in proj.get("technologies") or []:
            pw = len(tech) * 6.1 + 12
            if px + pw > cx + card_w - 14:
                px = cx + 16
                py += 23
                if py > cy + 144:
                    break
            parts.append(
                f'<rect x="{px:.1f}" y="{py}" width="{pw:.1f}" height="18" rx="4" fill="{secondary_bg}" stroke="{border}" stroke-width="0.9" />'
                f'<text x="{px + pw / 2:.1f}" y="{py + 12}" text-anchor="middle" fill="{primary_green}" font-family="{esc(mono)}" font-size="9">{esc(tech)}</text>'
            )
            px += pw + 5

        # Activity + Footer
        parts.append(
            f'<line x1="{cx + 16}" y1="{cy + 166}" x2="{cx + card_w - 16}" y2="{cy + 166}" stroke="{border}" stroke-width="1" />'
        )
        parts.append(
            f'<text x="{cx + 16}" y="{cy + 183}" fill="{secondary_text}" font-family="{esc(mono)}" font-size="9.5">ACT: {esc(truncate(proj.get("recent_activity") or "", 46))}</text>'
        )

        lang = proj.get("primary_language") or "N/A"
        parts.append(
            f'<circle cx="{cx + 21}" cy="{cy + 201}" r="3.2" fill="{primary_green}" />'
            f'<text x="{cx + 30}" y="{cy + 205}" fill="{primary_text}" font-family="{esc(mono)}" font-size="9.5">{esc(truncate(lang, 12))}</text>'
        )

        if is_live:
            stars = proj.get("stars") if proj.get("stars") is not None else 0
            forks = proj.get("forks") if proj.get("forks") is not None else 0
            upd = proj.get("updated_at") or "—"
            parts.append(
                f'<text x="{cx + 114}" y="{cy + 205}" fill="{secondary_text}" font-family="{esc(mono)}" font-size="9.5">STARS:{stars} FORKS:{forks} {upd}</text>'
            )
            short_slug = (proj.get("repo") or "").split("/")[-1]
            parts.append(
                f'<text x="{cx + card_w - 16}" y="{cy + 205}" text-anchor="end" fill="{muted_green}" font-family="{esc(mono)}" font-size="9">{esc(truncate(short_slug, 18))}</text>'
            )
        else:
            right_lbl = truncate(proj.get("url") or "URL CONFIGURABLE", 24)
            parts.append(
                f'<text x="{cx + card_w - 16}" y="{cy + 205}" text-anchor="end" fill="{muted_green}" font-family="{esc(mono)}" font-size="9">{esc(right_lbl)}</text>'
            )

    parts.append("</svg>")
    return "\n".join(parts)
