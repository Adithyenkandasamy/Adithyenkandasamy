"""Validate data JSON files, README markers, strict ASCII box alignment, and secret hygiene."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

SECRET_PATTERNS = (
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"gsk_[A-Za-z0-9]{20,}"),
    re.compile(r"AIza[0-9A-Za-z\-_]{25,}"),
)


def validate_ascii_boxes(markdown_text: str) -> int:
    """Verify every ASCII box inside ```text blocks has consistent line lengths."""
    blocks = re.findall(r"```text\n(.*?)\n```", markdown_text, flags=re.DOTALL)
    if not blocks:
        raise AssertionError("No ```text ASCII blocks found in README.md")

    box_count = 0
    for b_idx, block in enumerate(blocks, 1):
        lines = block.splitlines()
        widths = {len(line) for line in lines if line.startswith(("+", "|"))}
        if len(widths) != 1:
            raise AssertionError(f"ASCII box #{b_idx} has inconsistent row widths: {sorted(widths)}")
        box_count += 1
    return box_count


def main() -> None:
    expected_data = [
        "profile.json",
        "repositories.json",
        "activity.json",
        "languages.json",
        "weekly_summary.json",
    ]
    for name in expected_data:
        p = ROOT_DIR / "data" / name
        if not p.exists():
            raise AssertionError(f"Missing dataset file: data/{name}")
        json.loads(p.read_text(encoding="utf-8"))

    readme_text = (ROOT_DIR / "README.md").read_text(encoding="utf-8")
    for marker in ("HERO", "PROFILE", "PROJECTS", "WEEKLY_AI", "ACTIVITY"):
        if f"<!-- {marker}:START -->" not in readme_text or f"<!-- {marker}:END -->" not in readme_text:
            raise AssertionError(f"Missing README marker pair for {marker}")

    for pat in SECRET_PATTERNS:
        if pat.search(readme_text):
            raise AssertionError("Secret pattern detected in README.md")

    box_count = validate_ascii_boxes(readme_text)
    print(f"[ok] Validated {len(expected_data)} datasets, 5 README markers, and {box_count} aligned ASCII Linux boxes.")


if __name__ == "__main__":
    main()
