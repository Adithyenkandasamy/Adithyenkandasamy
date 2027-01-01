"""Pure-Python Pillow animated GIF generators for boot sequence, contribution snake, and neural matrix."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from renderer.common import truncate, validate_gif

FONT_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
)


def _load_font(size: int) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def _hex(value: str) -> tuple[int, int, int]:
    v = value.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))


def _save_gif(frames: list[Image.Image], durations: list[int], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    quantized = [f.convert("P", palette=Image.Palette.ADAPTIVE, colors=64) for f in frames]
    quantized[0].save(
        out_path,
        save_all=True,
        append_images=quantized[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    validate_gif(out_path)


def render_boot_gif(profile_cfg: dict[str, Any], out_path: Path) -> None:
    """Generate assets/boot.gif showing the cyber-OS terminal boot sequence."""
    colors = (profile_cfg.get("theme") or {}).get("colors") or {}
    bg = _hex(colors.get("main_bg", "#030805"))
    sec = _hex(colors.get("secondary_bg", "#07130B"))
    card = _hex(colors.get("card_bg", "#0B1910"))
    green = _hex(colors.get("primary_green", "#00FF66"))
    sec_green = _hex(colors.get("secondary_green", "#00B84D"))
    muted = _hex(colors.get("muted_green", "#387A50"))
    white = _hex(colors.get("primary_text", "#E8F5EC"))
    cyan = _hex(colors.get("cyan_accent", "#00E5FF"))
    border = _hex(colors.get("border", "#173A26"))

    w, h = 900, 192
    font_sm = _load_font(12)
    font_md = _load_font(14)

    steps = [
        ("INITIALIZING SYSTEM...", "[ OK ]"),
        ("LOADING PROFILE...", "[ OK ]"),
        ("CONNECTING TO GITHUB...", "[ OK ]"),
        ("SCANNING REPOSITORIES...", "[ OK ]"),
        ("LOADING CONTRIBUTION DATA...", "[ OK ]"),
        ("SYSTEM READY.", "[ ONLINE ]"),
    ]

    frames: list[Image.Image] = []
    durations: list[int] = []
    total_frames = 14

    for idx in range(total_frames):
        img = Image.new("RGB", (w, h), bg)
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle([1, 1, w - 2, h - 2], radius=10, fill=card, outline=border, width=2)
        draw.rounded_rectangle([2, 2, w - 3, 28], radius=8, fill=sec)
        draw.line([2, 28, w - 3, 28], fill=border, width=1)
        draw.text((16, 8), "BOOTLOADER // ADITHYEN CYBER OS v2027", fill=cyan, font=font_sm)
        draw.text((w - 150, 8), "KERNEL: LINUX/PY", fill=muted, font=font_sm)

        visible_count = min(len(steps), (idx // 2) + 1)
        y = 40
        for s_idx in range(visible_count):
            msg, status = steps[s_idx]
            is_last = s_idx == len(steps) - 1
            msg_color = green if is_last else white
            st_color = green if (s_idx < visible_count - 1 or idx >= 11) else cyan
            draw.text((22, y), f"> {msg}", fill=msg_color, font=font_md)
            if s_idx < visible_count - 1 or idx >= 10:
                draw.text((w - 118, y), status, fill=st_color, font=font_md)
            y += 20

        # Progress bar
        pct = min(100, int(((idx + 1) / (total_frames - 2)) * 100))
        blocks = int((pct / 100.0) * 32)
        bar = "[" + ("#" * blocks) + ("-" * (32 - blocks)) + f"] {pct:3d}%"
        draw.text((22, h - 28), f"BOOT PROGRESS {bar}", fill=sec_green if pct < 100 else green, font=font_sm)

        # Blinking cursor
        if idx % 2 == 0:
            draw.rectangle([w - 30, h - 28, w - 21, h - 14], fill=green)

        frames.append(img)
        durations.append(160 if idx < total_frames - 1 else 1400)

    _save_gif(frames, durations, out_path)


def render_snake_gif(
    profile_cfg: dict[str, Any],
    contrib: dict[str, Any],
    out_path: Path,
) -> None:
    """Generate assets/snake.gif traversing the real 53x7 GitHub contribution matrix."""
    colors = (profile_cfg.get("theme") or {}).get("colors") or {}
    levels_cfg = (profile_cfg.get("theme") or {}).get("contribution_levels") or {}
    bg = _hex(colors.get("main_bg", "#030805"))
    card = _hex(colors.get("card_bg", "#0B1910"))
    green = _hex(colors.get("primary_green", "#00FF66"))
    sec_green = _hex(colors.get("secondary_green", "#00B84D"))
    muted = _hex(colors.get("muted_green", "#387A50"))
    cyan = _hex(colors.get("cyan_accent", "#00E5FF"))
    border = _hex(colors.get("border", "#173A26"))
    lvl_colors = {i: _hex(levels_cfg.get(str(i), "#0B1910")) for i in range(5)}

    w, h = 900, 166
    font_sm = _load_font(11)
    weeks = (contrib.get("weeks") or [])[-53:]
    cols = len(weeks) if weeks else 53
    rows = 7

    # Build grid matrix of actual contribution levels
    grid = [[0 for _ in range(cols)] for _ in range(rows)]
    for c, week in enumerate(weeks):
        for r, day in enumerate(week[:rows]):
            grid[r][c] = int(day.get("level") or 0)

    # Serpentine traversal path across columns
    path: list[tuple[int, int]] = []
    for c in range(cols):
        r_iter = range(rows) if c % 2 == 0 else range(rows - 1, -1, -1)
        for r in r_iter:
            path.append((r, c))

    step_stride = max(1, len(path) // 36)
    snake_len = 10
    frames: list[Image.Image] = []
    durations: list[int] = []

    x0, y0 = 54, 40
    cell, pitch = 12, 15

    if not contrib.get("available") or not weeks:
        # Clean factual notice (2 frames for valid animated GIF) without fake commits
        for blink in range(2):
            img = Image.new("RGB", (w, h), bg)
            draw = ImageDraw.Draw(img)
            draw.rounded_rectangle([1, 1, w - 2, h - 2], radius=10, fill=card, outline=border, width=2)
            draw.text((24, 14), "CONTRIBUTION SNAKE // AWAITING GITHUB_TOKEN", fill=cyan, font=font_sm)
            draw.text(
                (24, 78),
                "Provide GITHUB_TOKEN to animate across real contribution calendar cells.",
                fill=green if blink == 0 else muted,
                font=font_sm,
            )
            frames.append(img)
            durations.append(700)
        _save_gif(frames, durations, out_path)
        return

    for step_idx in range(0, len(path), step_stride):
        img = Image.new("RGB", (w, h), bg)
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle([1, 1, w - 2, h - 2], radius=10, fill=card, outline=border, width=2)
        draw.text(
            (22, 12),
            f"CONTRIBUTION SNAKE // REAL MATRIX ({contrib.get('total_contributions', 0)} CONTRIBUTIONS)",
            fill=cyan,
            font=font_sm,
        )

        eaten = set(path[: step_idx + 1])
        snake_body = path[max(0, step_idx - snake_len + 1) : step_idx + 1]
        snake_set = {pos: idx for idx, pos in enumerate(snake_body)}

        for c in range(cols):
            for r in range(rows):
                px = x0 + c * pitch
                py = y0 + r * pitch
                if (r, c) in snake_set:
                    s_pos = snake_set[(r, c)]
                    if s_pos == len(snake_body) - 1:
                        fill = cyan
                    elif s_pos >= len(snake_body) - 4:
                        fill = green
                    else:
                        fill = sec_green
                    draw.rounded_rectangle([px, py, px + cell, py + cell], radius=2, fill=fill)
                else:
                    lvl = grid[r][c]
                    if (r, c) in eaten and lvl > 0:
                        fill = lvl_colors[0]
                    else:
                        fill = lvl_colors.get(lvl, lvl_colors[0])
                    draw.rounded_rectangle(
                        [px, py, px + cell, py + cell],
                        radius=2,
                        fill=fill,
                        outline=(19, 41, 28) if lvl == 0 else None,
                    )

        frames.append(img)
        durations.append(105)

    _save_gif(frames, durations, out_path)


def render_ai_neural_gif(
    profile_cfg: dict[str, Any],
    radar_repos: list[dict[str, Any]],
    ai_data: dict[str, Any],
    out_path: Path,
) -> None:
    """Generate assets/ai-neural.gif — Matrix rain + Neural Network + Repository Scanner."""
    colors = (profile_cfg.get("theme") or {}).get("colors") or {}
    bg = _hex(colors.get("main_bg", "#030805"))
    card = _hex(colors.get("card_bg", "#0B1910"))
    green = _hex(colors.get("primary_green", "#00FF66"))
    sec_green = _hex(colors.get("secondary_green", "#00B84D"))
    muted = _hex(colors.get("muted_green", "#387A50"))
    white = _hex(colors.get("primary_text", "#E8F5EC"))
    cyan = _hex(colors.get("cyan_accent", "#00E5FF"))
    amber = _hex(colors.get("amber_accent", "#FFB000"))
    border = _hex(colors.get("border", "#173A26"))

    w, h = 900, 166
    font_xs = _load_font(10)
    font_sm = _load_font(12)

    repo_names = [r["name"] for r in radar_repos[:4]] or ["Url_Shortner_HLD", "RESQ"]
    mode_lbl = str(ai_data.get("mode") or "DETERMINISTIC FALLBACK")
    glyphs = "01AI#λΣ<>/"

    # Neural net node coordinates (3 layers)
    layers = [
        [(330, 56), (330, 88), (330, 120)],
        [(430, 44), (430, 72), (430, 100), (430, 128)],
        [(530, 62), (530, 104)],
    ]

    frames: list[Image.Image] = []
    durations: list[int] = []
    total_frames = 20

    for f_idx in range(total_frames):
        img = Image.new("RGB", (w, h), bg)
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle([1, 1, w - 2, h - 2], radius=10, fill=card, outline=border, width=2)

        # Panel dividers
        draw.line([285, 14, 285, h - 14], fill=border, width=1)
        draw.line([575, 14, 575, h - 14], fill=border, width=1)

        # 1. Matrix Rain (Left)
        draw.text((16, 12), "MATRIX STREAM", fill=sec_green, font=font_xs)
        for col in range(14):
            cx = 18 + col * 18
            head_row = (f_idx + col * 3) % 8
            for row in range(7):
                cy = 32 + row * 16
                ch = glyphs[(f_idx + col + row) % len(glyphs)]
                dist = (head_row - row) % 8
                if dist == 0:
                    c_col = white
                elif dist <= 2:
                    c_col = green
                elif dist <= 4:
                    c_col = sec_green
                else:
                    c_col = muted
                draw.text((cx, cy), ch, fill=c_col, font=font_xs)

        # 2. Neural Network Animation (Center)
        draw.text((302, 12), "AI NEURAL LAYER", fill=cyan, font=font_xs)
        for l_idx in range(len(layers) - 1):
            for n1_i, (x1, y1) in enumerate(layers[l_idx]):
                for n2_i, (x2, y2) in enumerate(layers[l_idx + 1]):
                    active_edge = (f_idx + n1_i + n2_i + l_idx) % 4 == 0
                    draw.line(
                        [x1, y1, x2, y2],
                        fill=cyan if active_edge else border,
                        width=2 if active_edge else 1,
                    )
        for l_idx, layer in enumerate(layers):
            for n_i, (nx, ny) in enumerate(layer):
                pulse = (f_idx + l_idx + n_i) % 3 == 0
                nc = green if pulse else (cyan if l_idx == 1 else sec_green)
                r = 6 if pulse else 4
                draw.ellipse([nx - r, ny - r, nx + r, ny + r], fill=nc, outline=white if pulse else border)

        # 3. Repository Scanner & AI Processing Indicator (Right)
        draw.text((594, 12), "REPO SCANNER // AI ENGINE", fill=amber, font=font_xs)
        active_repo = repo_names[(f_idx // 5) % len(repo_names)]
        spinner = "|/-\\"[f_idx % 4]
        draw.text((594, 38), f"[{spinner}] MODE: {truncate(mode_lbl, 22)}", fill=cyan, font=font_xs)
        draw.text((594, 58), f"SCANNING: {truncate(active_repo, 24)}", fill=white, font=font_sm)

        # Sweeping scan bar
        bar_x, bar_y, bar_w = 594, 86, 278
        draw.rounded_rectangle([bar_x, bar_y, bar_x + bar_w, bar_y + 12], radius=3, fill=bg, outline=border)
        sweep_w = 64
        offset = int((0.5 + 0.5 * math.sin((f_idx / total_frames) * 2 * math.pi)) * (bar_w - sweep_w))
        draw.rounded_rectangle(
            [bar_x + offset, bar_y + 2, bar_x + offset + sweep_w, bar_y + 10],
            radius=2,
            fill=green,
        )

        # Active status dots
        for r_i, r_name in enumerate(repo_names[:3]):
            ry = 112 + r_i * 15
            is_cur = r_name == active_repo
            draw.text(
                (594, ry),
                f"{'>' if is_cur else ' '} {truncate(r_name, 26)}",
                fill=green if is_cur else muted,
                font=font_xs,
            )

        frames.append(img)
        durations.append(120)

    _save_gif(frames, durations, out_path)
