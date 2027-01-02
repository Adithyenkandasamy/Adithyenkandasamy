"""Shared XML/SVG validation and helpers."""

from __future__ import annotations

import html
import xml.etree.ElementTree as ET
from typing import Any


def esc(value: Any) -> str:
    if value is None:
        return ""
    return html.escape(str(value), quote=True)


def get_colors(profile_cfg: dict[str, Any]) -> dict[str, str]:
    return dict((profile_cfg.get("theme") or {}).get("colors") or {})


def validate_svg(svg_content: str, label: str = "svg") -> None:
    try:
        root = ET.fromstring(svg_content)
    except ET.ParseError as exc:
        raise ValueError(f"Generated invalid XML for {label}: {exc}") from exc
    if not root.tag.endswith("svg"):
        raise ValueError(f"Root element for {label} is not <svg>: {root.tag}")
