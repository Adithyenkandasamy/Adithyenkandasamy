"""Signature editorial footer & social links for ADITHYEN®."""

from __future__ import annotations

from typing import Any

from renderer.common import CANVAS_WIDTH, esc, get_colors, get_fonts, ivory_canvas_open


def render_pill_button_svg(
    profile_cfg: dict[str, Any],
    label: str,
    accent: str,
) -> str:
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)
    paper = colors.get("bg_paper", "#FFFDF8")
    ink = colors.get("text_charcoal", "#202020")
    border = colors.get("border_soft", "#E2D9CA")
    display = fonts.get("display", "sans-serif")

    w = max(136, len(label) * 9 + 52)
    h = 40
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
  <title>{esc(label)}</title>
  <rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="20" fill="{paper}" stroke="{border}" stroke-width="1.2" />
  <circle cx="20" cy="20" r="5" fill="{accent}" />
  <text x="34" y="24.5" fill="{ink}" font-family="{esc(display)}" font-size="13" font-weight="700">{esc(label)}  ↗</text>
</svg>"""


def render_editorial_footer_svg(profile_cfg: dict[str, Any]) -> str:
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)
    ink = colors.get("text_charcoal", "#202020")
    muted = colors.get("text_secondary", "#6E6A63")
    cobalt = colors.get("accent_cobalt", "#4B69F0")
    coral = colors.get("accent_coral", "#ED665B")
    butter = colors.get("bg_butter", "#F5DB79")
    cream = colors.get("bg_cream", "#F5EFE4")

    display = fonts.get("display", "sans-serif")
    mono = fonts.get("mono", "monospace")

    w, h = CANVAS_WIDTH, 118
    parts = [ivory_canvas_open(w, h, "ADITHYEN® — BUILT WITH CURIOSITY & CRAFT.", colors)]
    parts.append(f'<ellipse cx="{w / 2:.1f}" cy="60" rx="280" ry="36" fill="{cream}" />')
    parts.append(f'<circle cx="110" cy="59" r="6" fill="{cobalt}" />')
    parts.append(f'<circle cx="132" cy="59" r="5" fill="{butter}" />')
    parts.append(
        f'<text x="{w / 2:.1f}" y="58" text-anchor="middle" fill="{ink}" font-family="{esc(display)}" font-size="19" font-weight="800" letter-spacing="0.4">ADITHYEN® — BUILT WITH CURIOSITY &amp; CRAFT.</text>'
    )
    parts.append(
        f'<text x="{w / 2:.1f}" y="82" text-anchor="middle" fill="{muted}" font-family="{esc(mono)}" font-size="10.5">CREATIVE PORTFOLIO EXTENSION  ·  INCREMENTAL GITHUB SYNC + WEEKLY AI DISPATCH</text>'
    )
    parts.append(f'<circle cx="{w - 132}" cy="59" r="5" fill="{coral}" />')
    parts.append(f'<circle cx="{w - 110}" cy="59" r="6" fill="{cobalt}" />')
    parts.append("</svg>")
    return "\n".join(parts)
