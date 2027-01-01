"""Shared configuration and string utilities for ASCII Linux README generation."""

from __future__ import annotations

from typing import Any


def get_colors(profile_cfg: dict[str, Any]) -> dict[str, str]:
    return dict((profile_cfg.get("theme") or {}).get("colors") or {})
