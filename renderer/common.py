"""Shared SVG/GIF primitives, theme helpers, ASCII formatting, and strict asset validation."""

from __future__ import annotations

import html
import textwrap
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from PIL import Image

CANVAS_WIDTH = 900


def esc(value: Any) -> str:
    if value is None:
        return ""
    return html.escape(str(value), quote=True)


def truncate(text: str, max_chars: int) -> str:
    text = " ".join((text or "").split())
    if len(text) <= max_chars:
        return text
    if max_chars <= 3:
        return text[:max_chars]
    return text[: max_chars - 1].rstrip() + "…"


def wrap_lines(text: str, width: int, max_lines: int) -> list[str]:
    clean = " ".join((text or "").split())
    if not clean:
        return []
    lines = textwrap.wrap(clean, width=width, break_long_words=True, break_on_hyphens=False)
    if len(lines) > max_lines:
        kept = lines[:max_lines]
        kept[-1] = truncate(kept[-1], max(4, width - 1))
        return kept
    return lines


def format_num(value: int | None) -> str:
    if value is None:
        return "N/A"
    return f"{value:,}"


def get_colors(profile_cfg: dict[str, Any]) -> dict[str, str]:
    return dict((profile_cfg.get("theme") or {}).get("colors") or {})


def get_mono_font(profile_cfg: dict[str, Any]) -> str:
    return (
        ((profile_cfg.get("theme") or {}).get("typography") or {}).get("mono")
        or "'JetBrains Mono', 'Fira Code', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"
    )


def svg_open(
    width: int,
    height: int,
    title: str,
    colors: dict[str, str],
) -> str:
    main_bg = colors.get("main_bg", "#030805")
    secondary_bg = colors.get("secondary_bg", "#07130B")
    border = colors.get("border", "#173A26")
    primary_green = colors.get("primary_green", "#00FF66")
    secondary_green = colors.get("secondary_green", "#00B84D")
    cyan = colors.get("cyan_accent", "#00E5FF")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}">
  <title>{esc(title)}</title>
  <defs>
    <pattern id="commit-grid-bg" width="16" height="16" patternUnits="userSpaceOnUse">
      <rect width="16" height="16" fill="{main_bg}" />
      <rect x="1" y="1" width="12" height="12" rx="2" fill="{secondary_bg}" opacity="0.55" />
    </pattern>
    <linearGradient id="accent-line" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{primary_green}" stop-opacity="0.9" />
      <stop offset="50%" stop-color="{cyan}" stop-opacity="0.45" />
      <stop offset="100%" stop-color="{secondary_green}" stop-opacity="0.1" />
    </linearGradient>
    <filter id="neon-glow" x="-25%" y="-25%" width="150%" height="150%">
      <feGaussianBlur stdDeviation="2.2" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
  </defs>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="10" fill="{main_bg}" stroke="{border}" stroke-width="1.5" />
  <rect x="2" y="2" width="{width - 4}" height="{height - 4}" rx="9" fill="url(#commit-grid-bg)" opacity="0.32" />"""


def corner_brackets(
    x: int,
    y: int,
    w: int,
    h: int,
    color: str,
    size: int = 8,
    stroke_width: float = 1.4,
) -> str:
    x2 = x + w
    y2 = y + h
    return (
        f'<path d="M {x} {y + size} L {x} {y} L {x + size} {y} '
        f'M {x2 - size} {y} L {x2} {y} L {x2} {y + size} '
        f'M {x} {y2 - size} L {x} {y2} L {x + size} {y2} '
        f'M {x2 - size} {y2} L {x2} {y2} L {x2} {y2 - size}" '
        f'fill="none" stroke="{color}" stroke-width="{stroke_width}" />'
    )


def section_header(
    x: int,
    y: int,
    width: int,
    code: str,
    title: str,
    right_badge: str,
    colors: dict[str, str],
    mono: str,
    accent: str | None = None,
) -> str:
    primary_green = accent or colors.get("primary_green", "#00FF66")
    primary_text = colors.get("primary_text", "#E8F5EC")
    secondary_text = colors.get("secondary_text", "#82988A")
    border = colors.get("border", "#173A26")
    card_bg = colors.get("card_bg", "#0B1910")

    badge_w = max(84, len(right_badge) * 6.8 + 18)
    badge_x = x + width - badge_w

    return f"""  <g>
    <rect x="{x}" y="{y + 2}" width="10" height="10" rx="2" fill="{primary_green}" filter="url(#neon-glow)" />
    <text x="{x + 18}" y="{y + 11}" fill="{primary_green}" font-family="{esc(mono)}" font-size="11" font-weight="700" letter-spacing="1.2">[{esc(code)}]</text>
    <text x="{x + 56}" y="{y + 11}" fill="{primary_text}" font-family="{esc(mono)}" font-size="12" font-weight="800" letter-spacing="1.4">{esc(title)}</text>
    <rect x="{badge_x:.1f}" y="{y - 4}" width="{badge_w:.1f}" height="20" rx="4" fill="{card_bg}" stroke="{border}" stroke-width="1" />
    <text x="{badge_x + badge_w / 2:.1f}" y="{y + 10}" text-anchor="middle" fill="{secondary_text}" font-family="{esc(mono)}" font-size="9.5" letter-spacing="0.8">{esc(right_badge)}</text>
    <line x1="{x}" y1="{y + 22}" x2="{x + width}" y2="{y + 22}" stroke="url(#accent-line)" stroke-width="1" />
  </g>"""


def validate_svg(svg_content: str, label: str = "svg") -> None:
    try:
        root = ET.fromstring(svg_content)
    except ET.ParseError as exc:
        raise ValueError(f"Generated invalid XML for {label}: {exc}") from exc
    if not root.tag.endswith("svg"):
        raise ValueError(f"Root element for {label} is not <svg>: {root.tag}")


def validate_gif(path: Path) -> None:
    if not path.exists():
        raise ValueError(f"Missing GIF file: {path}")
    raw = path.read_bytes()
    if not (raw.startswith(b"GIF89a") or raw.startswith(b"GIF87a")):
        raise ValueError(f"Invalid GIF header in {path}")
    with Image.open(path) as img:
        frames = getattr(img, "n_frames", 1)
        if frames < 2:
            raise ValueError(f"Expected animated GIF with >=2 frames in {path}, got {frames}")
        w, h = img.size
        if w <= 0 or h <= 0:
            raise ValueError(f"Invalid GIF dimensions in {path}: {w}x{h}")
