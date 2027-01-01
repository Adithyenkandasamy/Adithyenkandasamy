"""Lightweight looping Pillow GIF animations for ADITHYEN® editorial portfolio."""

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


def _draw_floating_sticker_pill(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    label: str,
    accent: tuple[int, int, int],
    paper: tuple[int, int, int],
    charcoal: tuple[int, int, int],
    font: ImageFont.ImageFont | ImageFont.FreeTypeFont,
) -> None:
    pw = len(label) * 7 + 26
    ph = 28
    # White die-cut border
    draw.rounded_rectangle([x - 3, y - 3, x + pw + 3, y + ph + 3], radius=16, fill=(255, 255, 255))
    draw.rounded_rectangle([x, y, x + pw, y + ph], radius=14, fill=paper, outline=accent, width=2)
    draw.ellipse([x + 9, y + 9, x + 17, y + 17], fill=accent)
    draw.text((x + 22, y + 7), label, fill=charcoal, font=font)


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


def render_hero_magazine_gif(
    profile_cfg: dict[str, Any],
    stickers_dir: Path,
    out_path: Path,
) -> None:
    """Section 3: Large warm-ivory editorial hero with floating developer sticker & tech stickers."""
    colors = (profile_cfg.get("theme") or {}).get("colors") or {}
    brand = profile_cfg.get("brand") or {}
    ivory = _hex(colors.get("bg_ivory", "#FAF6EE"))
    cream = _hex(colors.get("bg_cream", "#F5EFE4"))
    paper = _hex(colors.get("bg_paper", "#FFFDF8"))
    butter = _hex(colors.get("bg_butter", "#F5DB79"))
    charcoal = _hex(colors.get("text_charcoal", "#202020"))
    muted = _hex(colors.get("text_secondary", "#6E6A63"))
    cobalt = _hex(colors.get("accent_cobalt", "#4B69F0"))
    coral = _hex(colors.get("accent_coral", "#ED665B"))
    orange = _hex(colors.get("accent_orange", "#FFAD73"))

    w, h = 900, 356
    f_eyebrow = _font(FONT_MONO, 11)
    f_title = _font(FONT_SANS_BOLD, 48)
    f_tag = _font(FONT_BODY, 16)
    f_pill = _font(FONT_MONO, 11)

    dev_sticker = _load_sticker(stickers_dir / "anime-dev-hero.png", 252)
    tagline_1 = "Turning curious ideas into scalable backends,"
    tagline_2 = "real-time web apps & thoughtful AI systems."

    frames: list[Image.Image] = []
    durations: list[int] = []
    total_frames = 20

    for i in range(total_frames):
        img = Image.new("RGBA", (w, h), ivory + (255,))
        draw = ImageDraw.Draw(img)

        # Organic pastel shapes behind composition (no boxy outer border!)
        draw.ellipse([520, 36, 868, 326], fill=cream)
        draw.ellipse([610, 62, 850, 272], fill=butter)
        draw.ellipse([36, 232, 260, 314], fill=cream)

        # Small decorative typography
        draw.text((44, 48), "CREATIVE DEVELOPER & SYSTEMS BUILDER  ·  EDITION 2027", fill=cobalt, font=f_eyebrow)
        draw.text((44, 78), brand.get("wordmark", "ADITHYEN®"), fill=charcoal, font=f_title)
        draw.rounded_rectangle([44, 140, 206, 147], radius=3, fill=coral)

        draw.text((44, 168), tagline_1, fill=charcoal, font=f_tag)
        draw.text((44, 194), tagline_2, fill=muted, font=f_tag)

        # Gentle floating anime developer illustration
        bob = int(math.sin((i / total_frames) * 2 * math.pi) * 6)
        bob_alt = int(math.cos((i / total_frames) * 2 * math.pi) * 5)

        if dev_sticker is not None:
            img.paste(dev_sticker, (592, 48 + bob), dev_sticker)

        # Floating technology stickers around the scene
        _draw_floating_sticker_pill(draw, 46, 248 + (bob // 2), "Python", cobalt, paper, charcoal, f_pill)
        _draw_floating_sticker_pill(draw, 148, 264 - (bob_alt // 2), "FastAPI", (46, 158, 123), paper, charcoal, f_pill)
        _draw_floating_sticker_pill(draw, 258, 246 + (bob_alt // 2), "React", cobalt, paper, charcoal, f_pill)
        _draw_floating_sticker_pill(draw, 354, 264 - (bob // 2), "AI Systems", coral, paper, charcoal, f_pill)

        # Slowly rotating stars
        _draw_star(draw, 548, 86 + bob_alt, 11, 5, i * 18, coral)
        _draw_star(draw, 856, 286 - bob, 10, 4.5, -i * 18, orange)
        _draw_star(draw, 520, 288 + bob, 7, 3, i * 12, cobalt)

        frames.append(img.convert("RGB"))
        durations.append(135)

    _save_gif(frames, durations, out_path)


def render_ai_mascot_header_gif(
    profile_cfg: dict[str, Any],
    stickers_dir: Path,
    out_path: Path,
) -> None:
    """Section 8: Subtle animated anime AI mascot banner above the Weekly AI Dispatch."""
    colors = (profile_cfg.get("theme") or {}).get("colors") or {}
    ivory = _hex(colors.get("bg_ivory", "#FAF6EE"))
    cream = _hex(colors.get("bg_cream", "#F5EFE4"))
    paper = _hex(colors.get("bg_paper", "#FFFDF8"))
    butter = _hex(colors.get("bg_butter", "#F5DB79"))
    charcoal = _hex(colors.get("text_charcoal", "#202020"))
    muted = _hex(colors.get("text_secondary", "#6E6A63"))
    cobalt = _hex(colors.get("accent_cobalt", "#4B69F0"))
    coral = _hex(colors.get("accent_coral", "#ED665B"))

    w, h = 900, 142
    f_mono = _font(FONT_MONO, 11)
    f_title = _font(FONT_SANS_BOLD, 20)
    f_body = _font(FONT_BODY, 12.5)

    bot = _load_sticker(stickers_dir / "ai-companion-bot.png", 118)
    frames: list[Image.Image] = []
    durations: list[int] = []
    total_frames = 18

    for i in range(total_frames):
        img = Image.new("RGBA", (w, h), ivory + (255,))
        draw = ImageDraw.Draw(img)

        draw.ellipse([38, 16, 176, 128], fill=cream)
        bob = int(math.sin((i / total_frames) * 2 * math.pi) * 5)
        if bot is not None:
            img.paste(bot, (50, 12 + bob), bot)

        _draw_star(draw, 190, 36 - bob, 8, 3.5, i * 20, butter)
        _draw_star(draw, 846, 102 + bob, 9, 4, -i * 20, coral)

        draw.text((224, 28), "SUNDAY STUDIO LETTER  ·  AUTOMATED WEEKLY", fill=cobalt, font=f_mono)
        draw.text((224, 52), "The Weekly AI Dispatch", fill=charcoal, font=f_title)
        draw.text((224, 86), "One concise digest each week from real repository updates — never noisy,", fill=muted, font=f_body)
        draw.text((224, 104), "always grounded in verified activity.", fill=muted, font=f_body)

        # Gentle pulse pill
        dot = coral if i % 4 < 2 else cobalt
        draw.rounded_rectangle([710, 24, 858, 48], radius=12, fill=paper)
        draw.ellipse([722, 32, 730, 40], fill=dot)
        draw.text((738, 29), "WEEKLY EDITION", fill=charcoal, font=_font(FONT_MONO, 10))

        frames.append(img.convert("RGB"))
        durations.append(140)

    _save_gif(frames, durations, out_path)
