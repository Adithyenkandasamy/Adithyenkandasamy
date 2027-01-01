"""Lightweight looping Pillow GIF animations blending anime stickers, typing text, and neural motifs."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from renderer.common import validate_gif

FONT_SANS_BOLD = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
)
FONT_MONO = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
)
FONT_BODY = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
)


def _font(candidates: tuple[str, ...], size: int) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    for p in candidates:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size)
            except OSError:
                continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def _hex(value: str) -> tuple[int, int, int]:
    v = value.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))


def _load_sticker(path: Path, max_dim: int) -> Image.Image | None:
    if not path.exists():
        return None
    img = Image.open(path).convert("RGBA")
    img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    return img


def _draw_star(draw: ImageDraw.ImageDraw, cx: float, cy: float, r_out: float, r_in: float, angle_deg: float, fill: tuple[int, int, int]) -> None:
    pts = []
    for i in range(10):
        ang = math.radians(angle_deg + i * 36)
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    draw.polygon(pts, fill=fill)


def _save_gif(frames: list[Image.Image], durations: list[int], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    quantized = [f.convert("P", palette=Image.Palette.ADAPTIVE, colors=128) for f in frames]
    quantized[0].save(
        out_path,
        save_all=True,
        append_images=quantized[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    validate_gif(out_path)


def render_playground_hero_gif(
    profile_cfg: dict[str, Any],
    stickers_dir: Path,
    out_path: Path,
) -> None:
    """Generate assets/animations/playground-hero.gif — editorial typing hero + floating anime sticker."""
    colors = (profile_cfg.get("theme") or {}).get("colors") or {}
    cream = _hex(colors.get("bg_cream", "#F5F0E8"))
    paper = _hex(colors.get("bg_paper", "#FFFDF8"))
    charcoal = _hex(colors.get("text_charcoal", "#202020"))
    muted = _hex(colors.get("text_secondary", "#77736D"))
    cobalt = _hex(colors.get("accent_cobalt", "#4B69F0"))
    coral = _hex(colors.get("accent_coral", "#ED665B"))
    yellow = _hex(colors.get("accent_yellow", "#F5DB79"))
    sage = _hex(colors.get("accent_sage", "#A9B99A"))
    border = _hex(colors.get("border_hairline", "#DDD5C7"))

    w, h = 900, 316
    f_eyebrow = _font(FONT_MONO, 12)
    f_title = _font(FONT_SANS_BOLD, 42)
    f_sub = _font(FONT_SANS_BOLD, 17)
    f_type = _font(FONT_MONO, 14)
    f_chip = _font(FONT_MONO, 11)

    dev_sticker = _load_sticker(stickers_dir / "anime-dev-hero.png", 232)
    typing_line = "Backend systems, distributed design & playful AI builds."

    frames: list[Image.Image] = []
    durations: list[int] = []
    total_frames = 22

    for i in range(total_frames):
        img = Image.new("RGBA", (w, h), cream + (255,))
        draw = ImageDraw.Draw(img)

        # Elevated paper card
        draw.rounded_rectangle([18, 18, w - 18, h - 18], radius=16, fill=paper, outline=border, width=2)
        # Adhesive tape decoration
        draw.rectangle([380, 10, 470, 26], fill=yellow)

        # Brand eyebrow & edition
        draw.ellipse([42, 46, 52, 56], fill=cobalt)
        draw.text((60, 43), "ADITHYEN®  //  THE DIGITAL PLAYGROUND", fill=cobalt, font=f_eyebrow)
        draw.text((42, 74), "ADITHYEN K.", fill=charcoal, font=f_title)
        draw.text((42, 126), "Software Developer  ·  Backend & Full-Stack Builder", fill=muted, font=f_sub)

        # Typing introduction pill
        draw.rounded_rectangle([42, 166, 592, 206], radius=10, fill=cream, outline=border, width=1)
        chars = min(len(typing_line), int(((i + 1) / 14) * len(typing_line)))
        shown = typing_line[:chars]
        cursor = "|" if i % 2 == 0 else ""
        draw.text((56, 178), f"> {shown}{cursor}", fill=charcoal, font=f_type)

        # Status pills
        pills = [("OPEN TO COLLAB", sage), ("PYTHON · FASTAPI · NEXT.JS", cobalt), ("PORTFOLIO EDITION", coral)]
        px = 42
        for txt, col in pills:
            pw = len(txt) * 7 + 22
            draw.rounded_rectangle([px, 230, px + pw, 256], radius=13, fill=cream, outline=col, width=1)
            draw.text((px + 11, 236), txt, fill=charcoal, font=f_chip)
            px += pw + 10

        # Subtle floating anime developer sticker & rotating star
        bob = int(math.sin((i / total_frames) * 2 * math.pi) * 5)
        _draw_star(draw, 616, 62 + bob, 11, 5, i * 16, yellow)
        _draw_star(draw, 856, 252 - bob, 8, 3.5, -i * 12, coral)
        if dev_sticker is not None:
            sx = 630
            sy = 42 + bob
            img.paste(dev_sticker, (sx, sy), dev_sticker)

        frames.append(img.convert("RGB"))
        durations.append(120 if i < total_frames - 1 else 1300)

    _save_gif(frames, durations, out_path)


def render_ai_companion_gif(
    profile_cfg: dict[str, Any],
    stickers_dir: Path,
    out_path: Path,
) -> None:
    """Generate assets/animations/ai-companion.gif — floating AI robot + gentle neural network pulse."""
    colors = (profile_cfg.get("theme") or {}).get("colors") or {}
    cream = _hex(colors.get("bg_cream", "#F5F0E8"))
    paper = _hex(colors.get("bg_paper", "#FFFDF8"))
    charcoal = _hex(colors.get("text_charcoal", "#202020"))
    muted = _hex(colors.get("text_secondary", "#77736D"))
    cobalt = _hex(colors.get("accent_cobalt", "#4B69F0"))
    coral = _hex(colors.get("accent_coral", "#ED665B"))
    orange = _hex(colors.get("accent_orange", "#FFAD73"))
    yellow = _hex(colors.get("accent_yellow", "#F5DB79"))
    border = _hex(colors.get("border_hairline", "#DDD5C7"))

    w, h = 900, 184
    f_mono = _font(FONT_MONO, 11)
    f_title = _font(FONT_SANS_BOLD, 17)
    f_body = _font(FONT_BODY, 12)

    bot_sticker = _load_sticker(stickers_dir / "ai-companion-bot.png", 128)
    layers = [
        [(230, 62), (230, 96), (230, 130)],
        [(330, 48), (330, 78), (330, 110), (330, 140)],
        [(430, 68), (430, 116)],
    ]

    frames: list[Image.Image] = []
    durations: list[int] = []
    total_frames = 18

    for f_idx in range(total_frames):
        img = Image.new("RGBA", (w, h), cream + (255,))
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle([16, 14, w - 16, h - 14], radius=14, fill=paper, outline=border, width=2)

        # Left: Floating AI robot companion
        bob = int(math.sin((f_idx / total_frames) * 2 * math.pi) * 4)
        if bot_sticker is not None:
            img.paste(bot_sticker, (44, 28 + bob), bot_sticker)
        _draw_star(draw, 174, 42 - bob, 8, 3.5, f_idx * 18, yellow)

        # Center: Soft editorial neural network
        for l_idx in range(len(layers) - 1):
            for n1_i, (x1, y1) in enumerate(layers[l_idx]):
                for n2_i, (x2, y2) in enumerate(layers[l_idx + 1]):
                    active = (f_idx + n1_i + n2_i + l_idx) % 4 == 0
                    draw.line([x1, y1, x2, y2], fill=cobalt if active else border, width=2 if active else 1)
        for l_idx, layer in enumerate(layers):
            for n_i, (nx, ny) in enumerate(layer):
                active = (f_idx + l_idx + n_i) % 3 == 0
                nc = coral if active else (cobalt if l_idx == 1 else orange)
                r = 6 if active else 5
                draw.ellipse([nx - r, ny - r, nx + r, ny + r], fill=nc, outline=paper, width=1)

        # Right: Weekly AI companion copy
        draw.line([478, 30, 478, h - 30], fill=border, width=1)
        draw.text((502, 38), "WEEKLY STUDIO COMPANION", fill=cobalt, font=f_mono)
        draw.text((502, 60), "Weekly AI Developer Digest", fill=charcoal, font=f_title)
        draw.text((502, 92), "Synthesizes the past 7 days of real commits", fill=muted, font=f_body)
        draw.text((502, 110), "and active repositories once per week.", fill=muted, font=f_body)
        dot_col = cobalt if f_idx % 2 == 0 else coral
        draw.ellipse([502, 138, 510, 146], fill=dot_col)
        draw.text((518, 135), "FACTUAL TELEMETRY · ZERO FABRICATION", fill=charcoal, font=f_mono)

        frames.append(img.convert("RGB"))
        durations.append(130)

    _save_gif(frames, durations, out_path)


def render_sticker_showcase_gif(
    profile_cfg: dict[str, Any],
    stickers_dir: Path,
    out_path: Path,
) -> None:
    """Generate assets/animations/sticker-showcase.gif — playful rocket & mascot stickers with slow star rotation."""
    colors = (profile_cfg.get("theme") or {}).get("colors") or {}
    cream = _hex(colors.get("bg_cream", "#F5F0E8"))
    paper = _hex(colors.get("bg_paper", "#FFFDF8"))
    charcoal = _hex(colors.get("text_charcoal", "#202020"))
    muted = _hex(colors.get("text_secondary", "#77736D"))
    cobalt = _hex(colors.get("accent_cobalt", "#4B69F0"))
    coral = _hex(colors.get("accent_coral", "#ED665B"))
    yellow = _hex(colors.get("accent_yellow", "#F5DB79"))
    border = _hex(colors.get("border_hairline", "#DDD5C7"))

    w, h = 900, 168
    f_mono = _font(FONT_MONO, 11)
    f_title = _font(FONT_SANS_BOLD, 18)
    f_body = _font(FONT_BODY, 12)

    rocket = _load_sticker(stickers_dir / "workspace-rocket.png", 122)
    mascot = _load_sticker(stickers_dir / "builder-mascot-stamp.png", 118)

    frames: list[Image.Image] = []
    durations: list[int] = []
    total_frames = 18

    for i in range(total_frames):
        img = Image.new("RGBA", (w, h), cream + (255,))
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle([16, 14, w - 16, h - 14], radius=14, fill=paper, outline=border, width=2)

        bob_a = int(math.sin((i / total_frames) * 2 * math.pi) * 4)
        bob_b = int(math.cos((i / total_frames) * 2 * math.pi) * 4)

        if rocket is not None:
            img.paste(rocket, (36, 22 + bob_a), rocket)
        if mascot is not None:
            img.paste(mascot, (740, 24 + bob_b), mascot)

        _draw_star(draw, 198, 44, 9, 4, i * 20, yellow)
        _draw_star(draw, 702, 124, 9, 4, -i * 20, coral)

        draw.text((240, 38), "ADITHYEN® COLLECTIBLES & CRAFT", fill=coral, font=f_mono)
        draw.text((240, 62), "Design-First Engineering Playground", fill=charcoal, font=f_title)
        draw.text((240, 92), "Editorial storytelling meets scalable backend systems,", fill=muted, font=f_body)
        draw.text((240, 110), "event-driven automation, and thoughtful developer UX.", fill=muted, font=f_body)
        draw.text((240, 134), "PORTFOLIO: adhii-webpage.vercel.app", fill=cobalt, font=f_mono)

        frames.append(img.convert("RGB"))
        durations.append(130)

    _save_gif(frames, durations, out_path)
