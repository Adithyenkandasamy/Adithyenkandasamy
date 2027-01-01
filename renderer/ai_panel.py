"""Render assets/ai-insights.svg — AI Intelligence Command Center panel."""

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
    wrap_lines,
)


def render_ai_insights(profile_cfg: dict[str, Any], ai_data: dict[str, Any]) -> str:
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

    mode = str(ai_data.get("mode") or "DETERMINISTIC FALLBACK")
    model = str(ai_data.get("model") or "local-analyzer")
    gen_at = str(ai_data.get("generated_at") or "")
    weekly_lines = wrap_lines(ai_data.get("weekly_summary") or "", width=96, max_lines=2)
    insights = list(ai_data.get("developer_insights") or [])[:3]
    recs = list(ai_data.get("recommended_next_areas") or [])[:3]
    active_repos = list(ai_data.get("recently_active_repos") or [])[:4]

    width, height = CANVAS_WIDTH, 342
    parts = [svg_open(width, height, "AI Intelligence Engine Summary", colors)]
    parts.append(
        section_header(
            24,
            18,
            width - 48,
            "04",
            "AI INTELLIGENCE ENGINE",
            f"{mode}",
            colors,
            mono,
            accent=cyan,
        )
    )

    bx, by, bw, bh = 24, 52, width - 48, 270
    parts.append(
        f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
    )
    parts.append(corner_brackets(bx + 6, by + 6, bw - 12, bh - 12, cyan, size=6, stroke_width=1))

    parts.append(
        f'<text x="{bx + 18}" y="{by + 24}" fill="{cyan}" font-family="{esc(mono)}" font-size="10.5" font-weight="700">MODEL: {esc(truncate(model, 32))}   |   SYNCED: {esc(gen_at)}   |   FACTUAL TELEMETRY ONLY</text>'
    )
    parts.append(
        f'<line x1="{bx + 18}" y1="{by + 34}" x2="{bx + bw - 18}" y2="{by + 34}" stroke="{border}" stroke-width="1" />'
    )

    # Weekly Summary
    parts.append(
        f'<text x="{bx + 18}" y="{by + 54}" fill="{primary_green}" font-family="{esc(mono)}" font-size="10.5" font-weight="700">WEEKLY SUMMARY:</text>'
    )
    wy = by + 70
    for line in weekly_lines:
        parts.append(
            f'<text x="{bx + 18}" y="{wy}" fill="{primary_text}" font-family="{esc(mono)}" font-size="10.5">{esc(line)}</text>'
        )
        wy += 15

    # Active Repos pills
    parts.append(
        f'<text x="{bx + 18}" y="{by + 106}" fill="{amber}" font-family="{esc(mono)}" font-size="10" font-weight="700">ACTIVE REPOS:</text>'
    )
    px = bx + 118
    for repo_name in active_repos:
        pw = len(repo_name) * 6.2 + 14
        if px + pw > bx + bw - 18:
            break
        parts.append(
            f'<rect x="{px:.1f}" y="{by + 93}" width="{pw:.1f}" height="18" rx="4" fill="{secondary_bg}" stroke="{border}" stroke-width="0.9" />'
            f'<text x="{px + pw / 2:.1f}" y="{by + 105}" text-anchor="middle" fill="{cyan}" font-family="{esc(mono)}" font-size="9.5">{esc(repo_name)}</text>'
        )
        px += pw + 6

    # Factual Developer Insights
    parts.append(
        f'<text x="{bx + 18}" y="{by + 132}" fill="{primary_green}" font-family="{esc(mono)}" font-size="10.5" font-weight="700">FACTUAL INSIGHTS:</text>'
    )
    iy = by + 149
    for line in insights:
        parts.append(
            f'<text x="{bx + 18}" y="{iy}" fill="{cyan}" font-family="{esc(mono)}" font-size="10.5">&gt;</text>'
            f'<text x="{bx + 32}" y="{iy}" fill="{primary_text}" font-family="{esc(mono)}" font-size="10.2">{esc(truncate(line, 102))}</text>'
        )
        iy += 17

    # Recommended Next Areas
    parts.append(
        f'<text x="{bx + 18}" y="{by + 206}" fill="{amber}" font-family="{esc(mono)}" font-size="10.5" font-weight="700">RECOMMENDED NEXT AREAS:</text>'
    )
    ry = by + 223
    for line in recs:
        parts.append(
            f'<text x="{bx + 18}" y="{ry}" fill="{amber}" font-family="{esc(mono)}" font-size="10.5">*</text>'
            f'<text x="{bx + 32}" y="{ry}" fill="{secondary_text}" font-family="{esc(mono)}" font-size="10.2">{esc(truncate(line, 102))}</text>'
        )
        ry += 16

    parts.append("</svg>")
    return "\n".join(parts)
