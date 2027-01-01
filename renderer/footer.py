"""Render assets/footer.svg — custom cyber-terminal footer banner."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from renderer.common import CANVAS_WIDTH, esc, get_colors, get_fonts


def render_footer(profile_cfg: dict[str, Any]) -> str:
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)

    main_bg = colors.get("main_bg", "#050907")
    secondary_bg = colors.get("secondary_bg", "#08140D")
    card_bg = colors.get("card_bg", "#0B1710")
    primary_green = colors.get("primary_green", "#00FF66")
    secondary_green = colors.get("secondary_green", "#00A84F")
    muted_green = colors.get("muted_green", "#397A55")
    primary_text = colors.get("primary_text", "#E8F5EC")
    secondary_text = colors.get("secondary_text", "#8AA596")
    border = colors.get("border", "#173A26")
    mono = fonts.get("secondary", "monospace")

    sync_ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    width, height = CANVAS_WIDTH, 102

    # Subtle symmetric pixel accent bar
    pixels = []
    shades = [muted_green, secondary_green, primary_green, secondary_green, muted_green]
    for i in range(18):
        fill = shades[i % len(shades)]
        pixels.append(f'<rect x="{24 + i * 14}" y="20" width="9" height="9" rx="2" fill="{fill}" opacity="0.75" />')
        pixels.append(f'<rect x="{width - 24 - (i + 1) * 14}" y="20" width="9" height="9" rx="2" fill="{fill}" opacity="0.75" />')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="BUILD BREAK LEARN REPEAT">
  <title>BUILD BREAK LEARN REPEAT</title>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12" fill="{main_bg}" stroke="{border}" stroke-width="1.5" />
  <rect x="2" y="2" width="{width - 4}" height="{height - 4}" rx="11" fill="{secondary_bg}" opacity="0.35" />
  {''.join(pixels)}
  <text x="{width / 2:.1f}" y="52" text-anchor="middle" fill="{primary_green}" font-family="{esc(mono)}" font-size="16" font-weight="800" letter-spacing="4">BUILD   ·   BREAK   ·   LEARN   ·   REPEAT</text>
  <rect x="{width / 2 - 140:.1f}" y="66" width="280" height="22" rx="4" fill="{card_bg}" stroke="{border}" stroke-width="1" />
  <text x="{width / 2:.1f}" y="81" text-anchor="middle" fill="{secondary_text}" font-family="{esc(mono)}" font-size="10" letter-spacing="1">ADITHYEN K // LAST SYNC {esc(sync_ts)}</text>
</svg>"""
