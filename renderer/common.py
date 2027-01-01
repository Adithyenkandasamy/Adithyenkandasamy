"""Shared editorial design primitives, sticker embedding, and strict SVG/GIF validators."""

from __future__ import annotations

import base64
import html
import io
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
        return "—"
    return f"{value:,}"


def get_colors(profile_cfg: dict[str, Any]) -> dict[str, str]:
    return dict((profile_cfg.get("theme") or {}).get("colors") or {})


def get_fonts(profile_cfg: dict[str, Any]) -> dict[str, str]:
    return dict((profile_cfg.get("theme") or {}).get("typography") or {})


def sticker_data_uri(sticker_path: Path, max_dim: int = 84) -> str | None:
    """Resize a transparent PNG sticker and return an embedded PNG data URI for GitHub-safe SVG."""
    if not sticker_path.exists():
        return None
    try:
        with Image.open(sticker_path) as img:
            rgba = img.convert("RGBA")
            rgba.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            rgba.save(buf, format="PNG", optimize=True)
            encoded = base64.b64encode(buf.getvalue()).decode("ascii")
            return f"data:image/png;base64,{encoded}"
    except OSError:
        return None


def paper_canvas_open(
    width: int,
    height: int,
    title: str,
    colors: dict[str, str],
) -> str:
    bg_cream = colors.get("bg_cream", "#F5F0E8")
    bg_paper = colors.get("bg_paper", "#FFFDF8")
    border = colors.get("border_hairline", "#DDD5C7")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}">
  <title>{esc(title)}</title>
  <defs>
    <filter id="paper-shadow" x="-5%" y="-5%" width="110%" height="114%">
      <feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#202020" flood-opacity="0.08" />
    </filter>
    <filter id="sticker-shadow" x="-15%" y="-15%" width="130%" height="135%">
      <feDropShadow dx="0" dy="4" stdDeviation="3" flood-color="#202020" flood-opacity="0.14" />
    </filter>
  </defs>
  <rect x="0" y="0" width="{width}" height="{height}" rx="16" fill="{bg_cream}" />
  <rect x="16" y="16" width="{width - 32}" height="{height - 32}" rx="14" fill="{bg_paper}" stroke="{border}" stroke-width="1.2" filter="url(#paper-shadow)" />"""


def tape_strip(cx: int, cy: int, w: int = 64, h: int = 16, angle: int = -4, fill: str = "#F5DB79") -> str:
    x = cx - w // 2
    y = cy - h // 2
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{fill}" opacity="0.72" '
        f'transform="rotate({angle} {cx} {cy})" />'
    )


def editorial_heading(
    x: int,
    y: int,
    width: int,
    eyebrow: str,
    title: str,
    badge: str,
    colors: dict[str, str],
    fonts: dict[str, str],
    accent: str | None = None,
    badge_right_inset: int = 0,
) -> str:
    ink = colors.get("text_charcoal", "#202020")
    muted = colors.get("text_secondary", "#77736D")
    cobalt = accent or colors.get("accent_cobalt", "#4B69F0")
    cream_muted = colors.get("bg_cream_muted", "#EBE4D8")
    border = colors.get("border_hairline", "#DDD5C7")
    display = fonts.get("display", "sans-serif")
    mono = fonts.get("mono", "monospace")

    bw = max(92, len(badge) * 6.5 + 20)
    bx = x + width - bw - badge_right_inset
    return f"""  <g>
    <circle cx="{x + 5}" cy="{y + 5}" r="4" fill="{cobalt}" />
    <text x="{x + 16}" y="{y + 9}" fill="{cobalt}" font-family="{esc(mono)}" font-size="10.5" font-weight="700" letter-spacing="1.4">{esc(eyebrow.upper())}</text>
    <text x="{x}" y="{y + 32}" fill="{ink}" font-family="{esc(display)}" font-size="21" font-weight="800" letter-spacing="-0.4">{esc(title)}</text>
    <rect x="{bx:.1f}" y="{y - 3}" width="{bw:.1f}" height="22" rx="11" fill="{cream_muted}" stroke="{border}" stroke-width="1" />
    <text x="{bx + bw / 2:.1f}" y="{y + 11.5}" text-anchor="middle" fill="{muted}" font-family="{esc(mono)}" font-size="9.5" font-weight="600">{esc(badge)}</text>
    <line x1="{x}" y1="{y + 44}" x2="{x + width}" y2="{y + 44}" stroke="{border}" stroke-width="1" />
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
            raise ValueError(f"Expected animated GIF (>=2 frames) in {path}, got {frames}")
        w, h = img.size
        if w <= 0 or h <= 0:
            raise ValueError(f"Invalid GIF dimensions in {path}: {w}x{h}")
