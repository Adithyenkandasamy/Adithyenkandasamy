"""Render assets/hero.svg — cyber-terminal opening header."""

from __future__ import annotations

from typing import Any

from renderer.common import CANVAS_WIDTH, corner_brackets, esc, get_colors, get_fonts, wrap_lines


def render_hero(profile_cfg: dict[str, Any]) -> str:
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)
    dev = profile_cfg.get("developer") or {}

    main_bg = colors.get("main_bg", "#050907")
    secondary_bg = colors.get("secondary_bg", "#08140D")
    card_bg = colors.get("card_bg", "#0B1710")
    primary_green = colors.get("primary_green", "#00FF66")
    secondary_green = colors.get("secondary_green", "#00A84F")
    muted_green = colors.get("muted_green", "#397A55")
    primary_text = colors.get("primary_text", "#E8F5EC")
    secondary_text = colors.get("secondary_text", "#8AA596")
    border = colors.get("border", "#173A26")
    levels = ((profile_cfg.get("theme") or {}).get("contribution_levels")) or {}

    sans = fonts.get("primary", "sans-serif")
    mono = fonts.get("secondary", "monospace")
    term = fonts.get("terminal", mono)

    name = (dev.get("name") or "Adithyen K").upper()
    title = (dev.get("title") or "SOFTWARE DEVELOPER").upper()
    subtitle = (dev.get("subtitle") or "BACKEND ENGINEER | FULL STACK DEVELOPER").upper()
    intro_raw = (
        dev.get("intro")
        or "Building scalable backend systems, cloud infrastructure, and intelligent full-stack applications."
    )
    intro_lines = wrap_lines(intro_raw, width=76, max_lines=2)
    status_label = (dev.get("status_label") or "SYSTEM ONLINE").upper()
    handle = dev.get("handle") or "Adithyenkandasamy"

    # Decorative right-side commit-grid pixel cluster (7x11 pattern)
    pattern = [
        [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 0],
        [1, 2, 3, 1, 0, 2, 3, 4, 3, 2, 1],
        [0, 1, 4, 2, 1, 3, 2, 3, 4, 1, 2],
        [1, 3, 2, 4, 3, 2, 4, 1, 2, 3, 1],
        [0, 2, 1, 3, 4, 1, 3, 2, 1, 4, 2],
        [1, 0, 2, 1, 2, 3, 1, 4, 2, 3, 0],
        [0, 1, 0, 2, 0, 1, 2, 1, 0, 1, 1],
    ]
    grid_cells = []
    gx0, gy0 = 696, 62
    for r_idx, row in enumerate(pattern):
        for c_idx, lvl in enumerate(row):
            fill = levels.get(str(lvl), card_bg)
            cx = gx0 + c_idx * 16
            cy = gy0 + r_idx * 16
            anim = ""
            if lvl == 4:
                dur = 2.4 + (c_idx % 3) * 0.7
                anim = f'<animate attributeName="opacity" values="1;0.45;1" dur="{dur:.1f}s" repeatCount="indefinite" />'
            grid_cells.append(
                f'<rect x="{cx}" y="{cy}" width="12" height="12" rx="2" fill="{fill}" stroke="{border}" stroke-width="0.6">{anim}</rect>'
            )

    chips = ["PYTHON", "FASTAPI", "REACT", "TYPESCRIPT", "POSTGRESQL", "AZURE", "DOCKER", "K8S"]
    chip_elems = []
    cx = 28
    for chip in chips:
        cw = len(chip) * 7 + 18
        chip_elems.append(
            f'<rect x="{cx}" y="214" width="{cw}" height="22" rx="4" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
            f'<text x="{cx + cw / 2:.1f}" y="229" text-anchor="middle" fill="{primary_green}" font-family="{esc(mono)}" font-size="10" font-weight="600" letter-spacing="0.8">{esc(chip)}</text>'
        )
        cx += cw + 8

    width, height = CANVAS_WIDTH, 256
    title_x = 28
    cursor_x = title_x + len(name) * 23 + 12
    intro_svg = "".join(
        f'<text x="28" y="{176 + idx * 17}" fill="{secondary_text}" font-family="{esc(sans)}" font-size="13">{esc(line)}</text>'
        for idx, line in enumerate(intro_lines)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{esc(name)} - {esc(title)}">
  <title>{esc(name)} - {esc(title)}</title>
  <defs>
    <pattern id="hero-grid" width="18" height="18" patternUnits="userSpaceOnUse">
      <rect width="18" height="18" fill="{main_bg}" />
      <rect x="1" y="1" width="13" height="13" rx="2" fill="{secondary_bg}" opacity="0.48" />
    </pattern>
    <linearGradient id="hero-top-glow" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{primary_green}" stop-opacity="0.95" />
      <stop offset="50%" stop-color="{secondary_green}" stop-opacity="0.4" />
      <stop offset="100%" stop-color="{border}" stop-opacity="0.1" />
    </linearGradient>
    <filter id="neon-glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.5" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
  </defs>

  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12" fill="{main_bg}" stroke="{border}" stroke-width="1.5" />
  <rect x="2" y="2" width="{width - 4}" height="{height - 4}" rx="11" fill="url(#hero-grid)" opacity="0.4" />
  {corner_brackets(10, 10, width - 20, height - 20, muted_green, size=10, stroke_width=1.2)}

  <!-- Top Terminal Chrome -->
  <rect x="2" y="2" width="{width - 4}" height="34" rx="10" fill="{secondary_bg}" />
  <line x1="2" y1="36" x2="{width - 2}" y2="36" stroke="{border}" stroke-width="1" />
  <circle cx="24" cy="19" r="4.5" fill="{primary_green}" />
  <circle cx="40" cy="19" r="4.5" fill="{secondary_green}" />
  <circle cx="56" cy="19" r="4.5" fill="{muted_green}" />
  <text x="74" y="23" fill="{secondary_text}" font-family="{esc(term)}" font-size="11">root@{esc(handle.lower())}:~/dev-os — dashboard.sh</text>

  <!-- Live Status Pill -->
  <rect x="646" y="8" width="230" height="22" rx="4" fill="{card_bg}" stroke="{border}" stroke-width="1" />
  <circle cx="660" cy="19" r="3.5" fill="{primary_green}" filter="url(#neon-glow)">
    <animate attributeName="opacity" values="1;0.35;1" dur="1.8s" repeatCount="indefinite" />
  </circle>
  <text x="670" y="23" fill="{primary_green}" font-family="{esc(mono)}" font-size="10" font-weight="700" letter-spacing="0.8">{esc(status_label)}</text>

  <!-- Decorative Commit Grid -->
  <g>
    <rect x="684" y="50" width="194" height="148" rx="8" fill="{card_bg}" stroke="{border}" stroke-width="1" />
    <text x="696" y="189" fill="{muted_green}" font-family="{esc(mono)}" font-size="9" letter-spacing="1">COMMIT.GRID // LIVE</text>
    {''.join(grid_cells)}
  </g>

  <!-- Hero Identity -->
  <text x="28" y="68" fill="{muted_green}" font-family="{esc(mono)}" font-size="11" letter-spacing="1.6">SYS://PROFILE_BOOT // V2.0</text>
  <text x="{title_x}" y="114" fill="{primary_text}" font-family="{esc(sans)}" font-size="38" font-weight="800" letter-spacing="2.2">{esc(name)}</text>
  <rect x="{cursor_x}" y="84" width="16" height="32" rx="2" fill="{primary_green}" filter="url(#neon-glow)">
    <animate attributeName="opacity" values="1;1;0;0;1" dur="1.1s" repeatCount="indefinite" />
  </rect>

  <text x="28" y="142" fill="{primary_green}" font-family="{esc(mono)}" font-size="14" font-weight="700" letter-spacing="1.6">{esc(title)}</text>
  <text x="220" y="142" fill="{secondary_text}" font-family="{esc(mono)}" font-size="12" letter-spacing="1.1">// {esc(subtitle)}</text>
  <line x1="28" y1="154" x2="660" y2="154" stroke="url(#hero-top-glow)" stroke-width="1" />

  {intro_svg}

  <!-- Core Stack Chips -->
  {''.join(chip_elems)}
</svg>"""
