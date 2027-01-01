"""Shared editorial magazine helpers, sticker embedding, and strict SVG/GIF validators."""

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


def sticker_data_uri(sticker_path: Path, max_dim: int = 110) -> str | None:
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


def ivory_canvas_open(width: int, height: int, title: str, colors: dict[str, str]) -> str:
    bg_ivory = colors.get("bg_ivory", "#FAF6EE")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}">
  <title>{esc(title)}</title>
  <defs>
    <filter id="paper-shadow" x="-6%" y="-6%" width="114%" height="118%">
      <feDropShadow dx="0" dy="4" stdDeviation="5" flood-color="#202020" flood-opacity="0.08" />
    </filter>
    <filter id="sticker-shadow" x="-15%" y="-15%" width="135%" height="135%">
      <feDropShadow dx="0" dy="4" stdDeviation="3.5" flood-color="#202020" flood-opacity="0.16" />
    </filter>
  </defs>
  <rect x="0" y="0" width="{width}" height="{height}" rx="18" fill="{bg_ivory}" />"""


def tape_strip(cx: int, cy: int, w: int = 64, h: int = 16, angle: int = -4, fill: str = "#F5DB79") -> str:
    x = cx - w // 2
    y = cy - h // 2
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{fill}" opacity="0.78" '
        f'transform="rotate({angle} {cx} {cy})" />'
    )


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
