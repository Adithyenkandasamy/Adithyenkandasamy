"""Reusable editorial pill buttons and footer SVGs for ADITHYEN® Digital Playground."""

from __future__ import annotations

from typing import Any

from renderer.common import CANVAS_WIDTH, esc, get_colors, get_fonts, tape_strip


def render_pill_button_svg(
    profile_cfg: dict[str, Any],
    label: str,
    sublabel: str,
    accent: str,
) -> str:
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)
    paper = colors.get("bg_paper", "#FFFDF8")
    cream = colors.get("bg_cream", "#F5F0E8")
    ink = colors.get("text_charcoal", "#202020")
    muted = colors.get("text_secondary", "#77736D")
    border = colors.get("border_hairline", "#DDD5C7")
    display = fonts.get("display", "sans-serif")
    mono = fonts.get("mono", "monospace")

    w, h = 236, 52
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
  <title>{esc(label)}</title>
  <rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="12" fill="{paper}" stroke="{border}" stroke-width="1.2" />
  <rect x="10" y="10" width="32" height="32" rx="8" fill="{cream}" stroke="{accent}" stroke-width="1.2" />
  <circle cx="26" cy="26" r="6" fill="{accent}" />
  <text x="52" y="24" fill="{ink}" font-family="{esc(display)}" font-size="13" font-weight="800">{esc(label)}</text>
  <text x="52" y="38" fill="{muted}" font-family="{esc(mono)}" font-size="9.5">{esc(sublabel)}</text>
  <text x="{w - 14}" y="30" text-anchor="end" fill="{accent}" font-family="{esc(mono)}" font-size="13" font-weight="700">-&gt;</text>
</svg>"""


def render_editorial_footer_svg(profile_cfg: dict[str, Any]) -> str:
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)
    cream = colors.get("bg_cream", "#F5F0E8")
    paper = colors.get("bg_paper", "#FFFDF8")
    ink = colors.get("text_charcoal", "#202020")
    muted = colors.get("text_secondary", "#77736D")
    cobalt = colors.get("accent_cobalt", "#4B69F0")
    coral = colors.get("accent_coral", "#ED665B")
    yellow = colors.get("accent_yellow", "#F5DB79")
    border = colors.get("border_hairline", "#DDD5C7")

    display = fonts.get("display", "sans-serif")
    mono = fonts.get("mono", "monospace")

    w, h = CANVAS_WIDTH, 118
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="ADITHYEN® Digital Playground Footer">
  <title>ADITHYEN® Digital Playground Footer</title>
  <rect x="0" y="0" width="{w}" height="{h}" rx="16" fill="{cream}" />
  <rect x="16" y="14" width="{w - 32}" height="{h - 28}" rx="14" fill="{paper}" stroke="{border}" stroke-width="1.2" />
  {tape_strip(450, 14, w=76, h=14, angle=2, fill=yellow)}
  <circle cx="46" cy="59" r="6" fill="{cobalt}" />
  <circle cx="66" cy="59" r="6" fill="{coral}" />
  <text x="{w / 2:.1f}" y="54" text-anchor="middle" fill="{ink}" font-family="{esc(display)}" font-size="18" font-weight="800" letter-spacing="0.4">ADITHYEN® — BUILT WITH CURIOSITY &amp; CRAFT.</text>
  <text x="{w / 2:.1f}" y="78" text-anchor="middle" fill="{muted}" font-family="{esc(mono)}" font-size="10.5">PORTFOLIO EXTENSION · INCREMENTAL GITHUB DATA SYNC + WEEKLY AI DISPATCH</text>
  <circle cx="{w - 66}" cy="59" r="6" fill="{yellow}" />
  <circle cx="{w - 46}" cy="59" r="6" fill="{cobalt}" />
</svg>"""
