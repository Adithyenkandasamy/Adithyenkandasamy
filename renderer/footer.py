"""Render assets/footer.svg — ASCII Cyberpunk Transmission Footer."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from renderer.common import CANVAS_WIDTH, esc, get_colors, get_mono_font


def render_footer(profile_cfg: dict[str, Any]) -> str:
    colors = get_colors(profile_cfg)
    mono = get_mono_font(profile_cfg)

    main_bg = colors.get("main_bg", "#030805")
    secondary_bg = colors.get("secondary_bg", "#07130B")
    card_bg = colors.get("card_bg", "#0B1910")
    primary_green = colors.get("primary_green", "#00FF66")
    secondary_green = colors.get("secondary_green", "#00B84D")
    muted_green = colors.get("muted_green", "#387A50")
    primary_text = colors.get("primary_text", "#E8F5EC")
    secondary_text = colors.get("secondary_text", "#82988A")
    cyan = colors.get("cyan_accent", "#00E5FF")
    border = colors.get("border", "#173A26")

    sync_ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    width, height = CANVAS_WIDTH, 148

    pulse_dots = []
    for i in range(12):
        dx = 34 + i * 14
        dur = 1.4 + (i % 4) * 0.35
        pulse_dots.append(
            f'<rect x="{dx}" y="114" width="8" height="8" rx="1.5" fill="{primary_green if i % 2 == 0 else secondary_green}">'
            f'<animate attributeName="opacity" values="0.95;0.25;0.95" dur="{dur:.2f}s" repeatCount="indefinite" />'
            f'</rect>'
        )
        pulse_dots.append(
            f'<rect x="{width - 34 - (i + 1) * 14}" y="114" width="8" height="8" rx="1.5" fill="{cyan if i % 3 == 0 else secondary_green}">'
            f'<animate attributeName="opacity" values="0.25;0.95;0.25" dur="{dur:.2f}s" repeatCount="indefinite" />'
            f'</rect>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="BUILD BREAK LEARN REPEAT - END OF TRANSMISSION">
  <title>BUILD BREAK LEARN REPEAT - END OF TRANSMISSION</title>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="10" fill="{main_bg}" stroke="{border}" stroke-width="1.5" />
  <rect x="14" y="12" width="{width - 28}" height="{height - 24}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />
  <text x="30" y="34" fill="{muted_green}" font-family="{esc(mono)}" font-size="11">+----------------------------------------------------------------------------------------------------+</text>
  <text x="{width / 2:.1f}" y="60" text-anchor="middle" fill="{primary_green}" font-family="{esc(mono)}" font-size="16" font-weight="800" letter-spacing="2.4">BUILD. BREAK. LEARN. REPEAT.</text>
  <text x="{width / 2:.1f}" y="82" text-anchor="middle" fill="{primary_text}" font-family="{esc(mono)}" font-size="11" letter-spacing="1.8">END OF TRANSMISSION  //  CONNECTION TERMINATED</text>
  <text x="{width / 2:.1f}" y="102" text-anchor="middle" fill="{secondary_text}" font-family="{esc(mono)}" font-size="10">ADITHYEN K // SCHEDULED TELEMETRY SYNC: {esc(sync_ts)}</text>
  <text x="30" y="132" fill="{muted_green}" font-family="{esc(mono)}" font-size="11">+----------------------------------------------------------------------------------------------------+</text>
  {''.join(pulse_dots)}
</svg>"""
