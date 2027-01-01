"""Validate generated SVG, GIF, README asset references, and secret hygiene."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from renderer.common import validate_gif, validate_svg

SECRET_PATTERNS = (
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"gsk_[A-Za-z0-9]{20,}"),
    re.compile(r"AIza[0-9A-Za-z\-_]{25,}"),
)


def main() -> None:
    assets_dir = ROOT_DIR / "assets"
    svgs = sorted(assets_dir.glob("*.svg"))
    gifs = sorted(assets_dir.glob("*.gif"))

    expected_svgs = {
        "hero.svg",
        "system.svg",
        "profile.svg",
        "ai-insights.svg",
        "tech-stack.svg",
        "analytics.svg",
        "contributions.svg",
        "repositories.svg",
        "projects.svg",
        "activity.svg",
        "terminal.svg",
        "footer.svg",
        "btn_github.svg",
        "btn_linkedin.svg",
    }
    expected_gifs = {"boot.gif", "snake.gif", "ai-neural.gif"}

    found_svgs = {p.name for p in svgs}
    found_gifs = {p.name for p in gifs}

    missing_svgs = expected_svgs - found_svgs
    missing_gifs = expected_gifs - found_gifs
    if missing_svgs:
        raise AssertionError(f"Missing SVGs: {sorted(missing_svgs)}")
    if missing_gifs:
        raise AssertionError(f"Missing GIFs: {sorted(missing_gifs)}")

    for svg_path in svgs:
        text = svg_path.read_text(encoding="utf-8")
        validate_svg(text, label=svg_path.name)
        for pat in SECRET_PATTERNS:
            if pat.search(text):
                raise AssertionError(f"Potential secret leaked in {svg_path.name}")

    for gif_path in gifs:
        validate_gif(gif_path)

    readme_path = ROOT_DIR / "README.md"
    readme_text = readme_path.read_text(encoding="utf-8")
    for pat in SECRET_PATTERNS:
        if pat.search(readme_text):
            raise AssertionError("Potential secret leaked in README.md")

    # Verify every local assets/... reference in README.md exists on disk
    refs = re.findall(r'src="(assets/[^"]+)"', readme_text)
    if not refs:
        raise AssertionError("No local asset references found in README.md")
    for rel in refs:
        target = ROOT_DIR / rel
        if not target.exists():
            raise AssertionError(f"Broken README asset reference: {rel}")

    print(
        f"[ok] Validated {len(svgs)} SVGs, {len(gifs)} animated GIFs, "
        f"and {len(refs)} README asset links with zero secret leaks."
    )


if __name__ == "__main__":
    main()
