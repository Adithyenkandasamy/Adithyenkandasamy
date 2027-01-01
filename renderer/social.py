"""Render custom cyber-terminal social button SVGs."""

from __future__ import annotations

from typing import Any

from renderer.common import esc, get_colors, get_fonts


def render_social_button(
    profile_cfg: dict[str, Any],
    label: str,
    sublabel: str,
    accent: str | None = None,
) -> str:
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)

    card_bg = colors.get("card_bg", "#0B1710")
    secondary_bg = colors.get("secondary_bg", "#08140D")
    primary_green = accent or colors.get("primary_green", "#00FF66")
    muted_green = colors.get("muted_green", "#397A55")
    primary_text = colors.get("primary_text", "#E8F5EC")
    secondary_text = colors.get("secondary_text", "#8AA596")
    border = colors.get("border", "#173A26")
    mono = fonts.get("secondary", "monospace")

    width, height = 220, 44
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{esc(label)}">
  <title>{esc(label)}</title>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1.2" />
  <rect x="8" y="8" width="28" height="28" rx="5" fill="{secondary_bg}" stroke="{border}" stroke-width="1" />
  <rect x="17" y="17" width="10" height="10" rx="2" fill="{primary_green}" />
  <text x="46" y="21" fill="{primary_text}" font-family="{esc(mono)}" font-size="11.5" font-weight="800" letter-spacing="1">{esc(label.upper())}</text>
  <text x="46" y="34" fill="{secondary_text}" font-family="{esc(mono)}" font-size="9.5">{esc(sublabel)}</text>
  <text x="{width - 14}" y="26" text-anchor="end" fill="{muted_green}" font-family="{esc(mono)}" font-size="12" font-weight="700">-&gt;</text>
</svg>"""
