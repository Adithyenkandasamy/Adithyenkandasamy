"""Render assets/hero.svg — ASCII Cyberpunk Developer OS Hero Banner."""

from __future__ import annotations

from typing import Any

from renderer.common import CANVAS_WIDTH, corner_brackets, esc, get_colors, get_mono_font

ASCII_NAME = [
    " █████╗ ██████╗ ██╗████████╗██╗  ██╗██╗   ██╗███████╗███╗   ██╗    ██╗  ██╗",
    "██╔══██╗██╔══██╗██║╚══██╔══╝██║  ██║╚██╗ ██╔╝██╔════╝████╗  ██║    ██║ ██╔╝",
    "███████║██║  ██║██║   ██║   ███████║ ╚████╔╝ █████╗  ██╔██╗ ██║    █████╔╝ ",
    "██╔══██║██║  ██║██║   ██║   ██╔══██║  ╚██╔╝  ██╔══╝  ██║╚██╗██║    ██╔═██╗ ",
    "██║  ██║██████╔╝██║   ██║   ██║  ██║   ██║   ███████╗██║ ╚████║    ██║  ██╗",
    "╚═╝  ╚═╝╚═════╝ ╚═╝   ╚═╝   ╚═╝  ╚═╝   ╚═╝   ╚══════╝╚═╝  ╚═══╝    ╚═╝  ╚═╝",
]


def render_hero(profile_cfg: dict[str, Any]) -> str:
    colors = get_colors(profile_cfg)
    mono = get_mono_font(profile_cfg)
    dev = profile_cfg.get("developer") or {}

    main_bg = colors.get("main_bg", "#030805")
    secondary_bg = colors.get("secondary_bg", "#07130B")
    card_bg = colors.get("card_bg", "#0B1910")
    primary_green = colors.get("primary_green", "#00FF66")
    secondary_green = colors.get("secondary_green", "#00B84D")
    muted_green = colors.get("muted_green", "#387A50")
    primary_text = colors.get("primary_text", "#E8F5EC")
    secondary_text = colors.get("secondary_text", "#82988A")
    cyan = colors.get("cyan_accent", "#00E5FF")
    amber = colors.get("amber_accent", "#FFB000")
    border = colors.get("border", "#173A26")

    subtitle = (dev.get("hero_subtitle") or "DEVELOPER OPERATING SYSTEM v2027").upper()
    statuses = list(dev.get("status") or ["SYSTEM ONLINE", "GITHUB CONNECTED", "DEVELOPMENT MODE"])[:3]
    motto = dev.get("motto") or "THE TERMINAL IS MY INTERFACE. THE CODE IS MY LANGUAGE."
    handle = dev.get("handle") or "Adithyenkandasamy"

    width, height = CANVAS_WIDTH, 272

    ascii_elems = []
    ay = 84
    for idx, line in enumerate(ASCII_NAME):
        fill = primary_green if idx < 3 else secondary_green
        ascii_elems.append(
            f'<text x="34" y="{ay}" fill="{fill}" font-family="{esc(mono)}" font-size="13.5" font-weight="700" xml:space="preserve">{esc(line)}</text>'
        )
        ay += 16

    status_colors = [primary_green, cyan, amber]
    status_elems = []
    sx = 34
    for idx, st in enumerate(statuses):
        sc = status_colors[idx % len(status_colors)]
        label = f"[ {st.upper()} ]"
        sw = len(label) * 6.8 + 20
        status_elems.append(
            f'<rect x="{sx:.1f}" y="216" width="{sw:.1f}" height="22" rx="4" fill="{card_bg}" stroke="{border}" stroke-width="1" />'
            f'<circle cx="{sx + 10:.1f}" cy="227" r="3" fill="{sc}">'
            f'<animate attributeName="opacity" values="1;0.3;1" dur="{1.5 + idx * 0.4:.1f}s" repeatCount="indefinite" />'
            f'</circle>'
            f'<text x="{sx + 18:.1f}" y="231" fill="{sc}" font-family="{esc(mono)}" font-size="10" font-weight="700">{esc(label)}</text>'
        )
        sx += sw + 10

    # Animated signal equalizer on bottom right
    eq_bars = []
    for i in range(10):
        bx = 758 + i * 11
        h1 = 6 + (i % 4) * 4
        h2 = 18 - (i % 3) * 4
        eq_bars.append(
            f'<rect x="{bx}" y="220" width="6" height="{h1}" rx="1.5" fill="{primary_green}" opacity="0.85">'
            f'<animate attributeName="height" values="{h1};{h2};{h1}" dur="{0.9 + (i % 4) * 0.25:.2f}s" repeatCount="indefinite" />'
            f'<animate attributeName="y" values="{236 - h1};{236 - h2};{236 - h1}" dur="{0.9 + (i % 4) * 0.25:.2f}s" repeatCount="indefinite" />'
            f'</rect>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="ADITHYEN K - {esc(subtitle)}">
  <title>ADITHYEN K - {esc(subtitle)}</title>
  <defs>
    <pattern id="hero-grid" width="16" height="16" patternUnits="userSpaceOnUse">
      <rect width="16" height="16" fill="{main_bg}" />
      <rect x="1" y="1" width="12" height="12" rx="2" fill="{secondary_bg}" opacity="0.45" />
    </pattern>
    <filter id="neon-glow" x="-25%" y="-25%" width="150%" height="150%">
      <feGaussianBlur stdDeviation="2.4" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
  </defs>

  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="10" fill="{main_bg}" stroke="{border}" stroke-width="1.5" />
  <rect x="2" y="2" width="{width - 4}" height="{height - 4}" rx="9" fill="url(#hero-grid)" opacity="0.42" />
  {corner_brackets(10, 10, width - 20, height - 20, muted_green, size=10, stroke_width=1.2)}

  <!-- Terminal Window Header -->
  <rect x="2" y="2" width="{width - 4}" height="32" rx="9" fill="{secondary_bg}" />
  <line x1="2" y1="34" x2="{width - 2}" y2="34" stroke="{border}" stroke-width="1" />
  <circle cx="22" cy="18" r="4.2" fill="{primary_green}" />
  <circle cx="38" cy="18" r="4.2" fill="{cyan}" />
  <circle cx="54" cy="18" r="4.2" fill="{amber}" />
  <text x="72" y="22" fill="{secondary_text}" font-family="{esc(mono)}" font-size="11">tty0 // root@{esc(handle.lower())} — cyber-os-shell</text>
  <text x="{width - 24}" y="22" text-anchor="end" fill="{primary_green}" font-family="{esc(mono)}" font-size="10.5" font-weight="700">{esc(subtitle)}</text>

  <!-- ASCII Header Frame -->
  <text x="34" y="58" fill="{muted_green}" font-family="{esc(mono)}" font-size="10.5" letter-spacing="1.2">+--[ KERNEL IDENTITY // ADITHYEN CYBER TERMINAL ]-------------------------------------------------------+</text>
  {''.join(ascii_elems)}
  <text x="34" y="188" fill="{primary_text}" font-family="{esc(mono)}" font-size="12" font-weight="700" letter-spacing="1.2">&gt; {esc(subtitle)}</text>
  <rect x="330" y="176" width="9" height="15" rx="1.5" fill="{primary_green}" filter="url(#neon-glow)">
    <animate attributeName="opacity" values="1;1;0;0;1" dur="1.05s" repeatCount="indefinite" />
  </rect>
  <text x="34" y="206" fill="{secondary_text}" font-family="{esc(mono)}" font-size="10.5" letter-spacing="0.8">{esc(motto)}</text>

  {''.join(status_elems)}
  {''.join(eq_bars)}
  <text x="{width - 34}" y="254" text-anchor="end" fill="{muted_green}" font-family="{esc(mono)}" font-size="9.5">+--[ TELEMETRY // READY ]</text>
</svg>"""
