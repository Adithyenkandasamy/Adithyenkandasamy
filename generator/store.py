"""Incremental dataset persistence and marker-scoped README section updater."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any


def dataset_hash(payload: dict[str, Any], ignore_keys: tuple[str, ...] = ("synced_at",)) -> str:
    """Compute a deterministic content hash ignoring volatile sync timestamps."""
    cleaned = {k: v for k, v in payload.items() if k not in ignore_keys}
    serialized = json.dumps(cleaned, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def load_dataset(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, json.JSONDecodeError):
        return None


def save_dataset_if_changed(
    path: Path,
    payload: dict[str, Any],
    ignore_keys: tuple[str, ...] = ("synced_at",),
    force: bool = False,
) -> bool:
    """Write dataset JSON only when meaningful content changed; returns True if updated."""
    existing = load_dataset(path)
    if not force and existing is not None:
        if dataset_hash(existing, ignore_keys=ignore_keys) == dataset_hash(
            payload, ignore_keys=ignore_keys
        ):
            return False

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return True


def replace_readme_marker(
    readme_text: str,
    marker_name: str,
    new_inner_content: str,
) -> tuple[str, bool]:
    """Replace content strictly between <!-- MARKER:START --> and <!-- MARKER:END -->."""
    start_tag = f"<!-- {marker_name}:START -->"
    end_tag = f"<!-- {marker_name}:END -->"
    pattern = re.compile(
        rf"({re.escape(start_tag)})(.*?)({re.escape(end_tag)})",
        flags=re.DOTALL,
    )
    match = pattern.search(readme_text)
    if not match:
        raise ValueError(f"README marker pair not found: {start_tag} ... {end_tag}")

    replacement_block = f"{start_tag}\n{new_inner_content.strip()}\n{end_tag}"
    current_block = match.group(0)
    if current_block == replacement_block:
        return readme_text, False

    updated = readme_text[: match.start()] + replacement_block + readme_text[match.end() :]
    return updated, True
