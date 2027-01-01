"""Validate editorial SVGs, animated GIFs, stickers, incremental datasets, README markers, and secret hygiene."""

from __future__ import annotations

import json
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

    expected_stickers = {
        "anime-dev-hero.png",
        "ai-companion-bot.png",
        "workspace-rocket.png",
        "builder-mascot-stamp.png",
        "messmate-bento.png",
        "magizh-event.png",
    }
    found_stickers = {p.name for p in (ROOT_DIR / "assets" / "stickers").glob("*.png")}
    if expected_stickers - found_stickers:
        raise AssertionError(f"Missing stickers: {sorted(expected_stickers - found_stickers)}")

    expected_gifs = {"hero-magazine.gif", "ai-mascot-header.gif"}
    gif_paths = list((ROOT_DIR / "assets" / "animations").glob("*.gif"))
    if expected_gifs - {p.name for p in gif_paths}:
        raise AssertionError(f"Missing GIFs: {sorted(expected_gifs - {p.name for p in gif_paths})}")
    for gp in gif_paths:
        validate_gif(gp)

    expected_svgs = {
        "about-spread.svg",
        "tech-playground.svg",
        "projects-showcase.svg",
        "snapshot.svg",
        "weekly-ai.svg",
        "exploring.svg",
        "btn_portfolio.svg",
        "btn_github.svg",
        "btn_linkedin.svg",
        "footer.svg",
    }
    svg_paths = list((ROOT_DIR / "assets" / "visualizations").glob("*.svg"))
    if expected_svgs - {p.name for p in svg_paths}:
        raise AssertionError(f"Missing SVGs: {sorted(expected_svgs - {p.name for p in svg_paths})}")
    for sp in svg_paths:
        content = sp.read_text(encoding="utf-8")
        validate_svg(content, label=sp.name)
        for pat in SECRET_PATTERNS:
            if pat.search(content):
                raise AssertionError(f"Secret pattern detected in {sp}")

    readme_text = (ROOT_DIR / "README.md").read_text(encoding="utf-8")
    for marker in ("PROFILE", "PROJECTS", "WEEKLY_AI"):
        if f"<!-- {marker}:START -->" not in readme_text or f"<!-- {marker}:END -->" not in readme_text:
            raise AssertionError(f"Missing README marker pair for {marker}")
    for pat in SECRET_PATTERNS:
        if pat.search(readme_text):
            raise AssertionError("Secret pattern detected in README.md")

    refs = re.findall(r'src="(assets/[^"]+)"', readme_text)
    if not refs:
        raise AssertionError("No asset src references found in README.md")
    for rel in refs:
        if not (ROOT_DIR / rel).exists():
            raise AssertionError(f"Broken README asset reference: {rel}")

    print(
        f"[ok] Validated {len(expected_data)} datasets, {len(found_stickers)} stickers, "
        f"{len(gif_paths)} GIFs, {len(svg_paths)} SVGs, and {len(refs)} README links."
    )


if __name__ == "__main__":
    main()
