"""Render assets/contributions.svg — GitSkins-inspired Commit Grid matrix."""

from __future__ import annotations

from datetime import date
from typing import Any

from renderer.common import (
    CANVAS_WIDTH,
    corner_brackets,
    esc,
    format_num,
    get_colors,
    get_fonts,
    section_header,
    svg_open,
)

MONTH_NAMES = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def render_contributions(profile_cfg: dict[str, Any], contrib: dict[str, Any]) -> str:
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)
    levels = ((profile_cfg.get("theme") or {}).get("contribution_levels")) or {
        "0": "#0B1710",
        "1": "#064B29",
        "2": "#078C45",
        "3": "#00C853",
        "4": "#00FF66",
    }
    animate = bool((profile_cfg.get("contributions") or {}).get("animate", True))

    card_bg = colors.get("card_bg", "#0B1710")
    primary_green = colors.get("primary_green", "#00FF66")
    muted_green = colors.get("muted_green", "#397A55")
    primary_text = colors.get("primary_text", "#E8F5EC")
    secondary_text = colors.get("secondary_text", "#8AA596")
    border = colors.get("border", "#173A26")
    mono = fonts.get("secondary", "monospace")

    width, height = CANVAS_WIDTH, 304
    parts = [svg_open(width, height, "GitHub Contribution Matrix", colors)]
    badge = contrib.get("date_range") or "CALENDAR MATRIX"
    parts.append(
        section_header(24, 20, width - 48, "03", "CONTRIBUTION MATRIX", badge, colors, fonts)
    )

    # Outer matrix card
    parts.append(
        f'<rect x="24" y="54" width="{width - 48}" height="156" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
    )

    weeks = contrib.get("weeks") or []
    if not contrib.get("available") or not weeks:
        parts.append(
            f'<text x="{width / 2:.1f}" y="124" text-anchor="middle" fill="{secondary_text}" font-family="{esc(mono)}" font-size="13" font-weight="700">CONTRIBUTION CALENDAR UNAVAILABLE WITHOUT GITHUB_TOKEN</text>'
        )
        parts.append(
            f'<text x="{width / 2:.1f}" y="146" text-anchor="middle" fill="{muted_green}" font-family="{esc(mono)}" font-size="11">Provide GITHUB_TOKEN (GraphQL) to populate the 53-week commit matrix.</text>'
        )
    else:
        # Weekday labels
        for row_idx, label in ((1, "MON"), (3, "WED"), (5, "FRI")):
            ly = 82 + row_idx * 15 + 9
            parts.append(
                f'<text x="36" y="{ly}" fill="{secondary_text}" font-family="{esc(mono)}" font-size="9">{label}</text>'
            )

        x0 = 66
        y0 = 82
        cell = 12
        step = 15
        last_month = -1
        last_label_x = -100

        for w_idx, week in enumerate(weeks[-53:]):
            cx = x0 + w_idx * step
            first_day = week[0].get("date") if week else ""
            if first_day:
                try:
                    dt = date.fromisoformat(first_day)
                    if dt.month != last_month and w_idx < 51 and (cx - last_label_x) >= 34:
                        parts.append(
                            f'<text x="{cx}" y="72" fill="{secondary_text}" font-family="{esc(mono)}" font-size="9" font-weight="700">{MONTH_NAMES[dt.month - 1]}</text>'
                        )
                        last_month = dt.month
                        last_label_x = cx
                    elif dt.month != last_month:
                        last_month = dt.month
                except ValueError:
                    pass

            for d_idx, day in enumerate(week[:7]):
                cy = y0 + d_idx * step
                lvl = str(day.get("level", 0))
                fill = levels.get(lvl, levels.get("0", "#0B1710"))
                stroke = "#13291C" if lvl == "0" else "none"
                sw = "0.7" if lvl == "0" else "0"
                anim = ""
                if animate and lvl == "4":
                    dur = 2.6 + ((w_idx + d_idx) % 4) * 0.55
                    anim = f'<animate attributeName="opacity" values="1;0.55;1" dur="{dur:.2f}s" repeatCount="indefinite" />'
                parts.append(
                    f'<rect x="{cx}" y="{cy}" width="{cell}" height="{cell}" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="{sw}">{anim}</rect>'
                )

        # Intensity Legend
        leg_x = width - 178
        leg_y = 192
        parts.append(
            f'<text x="{leg_x - 32}" y="{leg_y + 9}" fill="{muted_green}" font-family="{esc(mono)}" font-size="9">LESS</text>'
        )
        for i in range(5):
            lx = leg_x + i * 16
            fill = levels.get(str(i), "#0B1710")
            parts.append(
                f'<rect x="{lx}" y="{leg_y}" width="11" height="11" rx="2" fill="{fill}" stroke="{border}" stroke-width="0.6" />'
            )
        parts.append(
            f'<text x="{leg_x + 84}" y="{leg_y + 9}" fill="{muted_green}" font-family="{esc(mono)}" font-size="9">MORE</text>'
        )
        parts.append(
            f'<text x="36" y="{leg_y + 9}" fill="{secondary_text}" font-family="{esc(mono)}" font-size="10">CONTRIBUTION ACTIVITY // {esc(format_num(contrib.get("total_contributions")))} CONTRIBUTIONS IN THE LAST YEAR</text>'
        )

    # Bottom Summary KPIs
    summary = [
        ("TOTAL CONTRIBUTIONS", format_num(contrib.get("total_contributions")), "ANNUAL"),
        ("ACTIVE DAYS", format_num(contrib.get("active_days")), "DAYS > 0"),
        (
            "CURRENT STREAK",
            f"{contrib.get('current_streak')}D" if contrib.get("current_streak") is not None else "N/A",
            "CONSECUTIVE",
        ),
        (
            "LONGEST STREAK",
            f"{contrib.get('longest_streak')}D" if contrib.get("longest_streak") is not None else "N/A",
            "PEAK RUN",
        ),
    ]
    kw = 202
    kh = 64
    for idx, (klabel, kval, ksub) in enumerate(summary):
        kx = 24 + idx * (kw + 14)
        ky = 222
        parts.append(
            f'<rect x="{kx}" y="{ky}" width="{kw}" height="{kh}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
        )
        parts.append(corner_brackets(kx + 5, ky + 5, kw - 10, kh - 10, muted_green, size=4, stroke_width=0.8))
        parts.append(
            f'<text x="{kx + 12}" y="{ky + 20}" fill="{secondary_text}" font-family="{esc(mono)}" font-size="9" font-weight="700" letter-spacing="0.9">{esc(klabel)}</text>'
        )
        parts.append(
            f'<text x="{kx + 12}" y="{ky + 48}" fill="{primary_green}" font-family="{esc(mono)}" font-size="22" font-weight="800">{esc(kval)}</text>'
        )
        parts.append(
            f'<text x="{kx + kw - 12}" y="{ky + 48}" text-anchor="end" fill="{muted_green}" font-family="{esc(mono)}" font-size="9">{esc(ksub)}</text>'
        )

    parts.append("</svg>")
    return "\n".join(parts)
