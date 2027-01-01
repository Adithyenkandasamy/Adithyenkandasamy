"""Render assets/analytics.svg — Live GitHub Analytics & ASCII Language Bars."""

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


def _ascii_bar(pct: float, total_blocks: int = 24) -> str:
    filled = max(1, min(total_blocks, round((pct / 100.0) * total_blocks)))
    return "[" + ("█" * filled) + ("░" * (total_blocks - filled)) + "]"


def _format_bytes(num_bytes: int) -> str:
    if num_bytes >= 1_000_000:
        return f"{num_bytes / 1_000_000:.1f} MB"
    if num_bytes >= 1_000:
        return f"{num_bytes / 1_000:.0f} KB"
    return f"{num_bytes} B"


def render_analytics(
    profile_cfg: dict[str, Any],
    telemetry: dict[str, Any],
    lang_data: dict[str, Any],
) -> str:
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

    metrics = [
        ("PUBLIC REPOS", format_num(telemetry.get("public_repos")), primary_green),
        ("TOTAL STARS", format_num(telemetry.get("total_stars")), amber),
        ("FOLLOWERS", format_num(telemetry.get("followers")), cyan),
        ("TOTAL FORKS", format_num(telemetry.get("total_forks")), primary_text),
        ("CONTRIBUTIONS (1Y)", format_num(telemetry.get("total_contributions")), primary_green),
        ("ACTIVE REPOS (30D)", format_num(telemetry.get("active_repos_30d")), cyan),
    ]

    langs = list(lang_data.get("languages") or [])
    lang_panel_h = 54 + max(1, len(langs)) * 28
    width = CANVAS_WIDTH
    height = 176 + lang_panel_h

    parts = [svg_open(width, height, "GitHub Analytics & Language Distribution", colors)]
    parts.append(
        section_header(24, 18, width - 48, "06", "GITHUB ANALYTICS", "BYTE-ACCURATE TELEMETRY", colors, mono)
    )

    # Top row: 6 compact telemetry KPI cards (3x2 grid)
    kw = 274
    kh = 48
    for idx, (label, val, vc) in enumerate(metrics):
        col = idx % 3
        row = idx // 3
        kx = 24 + col * (kw + 15)
        ky = 52 + row * (kh + 10)
        parts.append(
            f'<rect x="{kx}" y="{ky}" width="{kw}" height="{kh}" rx="6" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
        )
        parts.append(corner_brackets(kx + 4, ky + 4, kw - 8, kh - 8, muted_green, size=4, stroke_width=0.8))
        parts.append(
            f'<text x="{kx + 14}" y="{ky + 29}" fill="{secondary_text}" font-family="{esc(mono)}" font-size="10" font-weight="700">{esc(label)}</text>'
        )
        parts.append(
            f'<text x="{kx + kw - 14}" y="{ky + 31}" text-anchor="end" fill="{vc}" font-family="{esc(mono)}" font-size="18" font-weight="800">{esc(val)}</text>'
        )

    # Language Distribution ASCII Progress Bars
    ly_box = 166
    parts.append(
        f'<rect x="24" y="{ly_box}" width="{width - 48}" height="{lang_panel_h}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
    )
    parts.append(
        f'<text x="40" y="{ly_box + 24}" fill="{primary_green}" font-family="{esc(mono)}" font-size="11" font-weight="700">$ system --languages ({lang_data.get("repo_count", 0)} repos // {_format_bytes(int(lang_data.get("total_bytes") or 0))})</text>'
    )
    parts.append(
        f'<line x1="40" y1="{ly_box + 34}" x2="{width - 40}" y2="{ly_box + 34}" stroke="{border}" stroke-width="1" />'
    )

    if not lang_data.get("available") or not langs:
        parts.append(
            f'<text x="{width / 2:.1f}" y="{ly_box + 64}" text-anchor="middle" fill="{secondary_text}" font-family="{esc(mono)}" font-size="11.5">LANGUAGE BYTE TELEMETRY UNAVAILABLE</text>'
        )
    else:
        ry = ly_box + 56
        bar_colors = [primary_green, cyan, secondary_green, amber, primary_text, muted_green]
        for idx, item in enumerate(langs):
            bc = bar_colors[idx % len(bar_colors)]
            name = truncate(item["name"].upper(), 16).ljust(17)
            pct = float(item["percent"])
            ascii_meter = _ascii_bar(pct, total_blocks=28)
            size_lbl = _format_bytes(int(item["bytes"]))
            parts.append(
                f'<text x="40" y="{ry}" fill="{primary_text}" font-family="{esc(mono)}" font-size="11" font-weight="700" xml:space="preserve">{esc(name)}</text>'
            )
            parts.append(
                f'<text x="206" y="{ry}" fill="{bc}" font-family="{esc(mono)}" font-size="11.5" font-weight="700" xml:space="preserve">{esc(ascii_meter)}</text>'
            )
            parts.append(
                f'<text x="720" y="{ry}" fill="{bc}" font-family="{esc(mono)}" font-size="11" font-weight="800">{pct:5.1f}%</text>'
            )
            parts.append(
                f'<text x="860" y="{ry}" text-anchor="end" fill="{secondary_text}" font-family="{esc(mono)}" font-size="10">{esc(size_lbl)}</text>'
            )
            ry += 28

    parts.append("</svg>")
    return "\n".join(parts)
