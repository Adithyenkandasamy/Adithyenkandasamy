"""Creative editorial SVG compositions for ADITHYEN® — The Digital Playground."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from renderer.common import (
    CANVAS_WIDTH,
    esc,
    format_num,
    get_colors,
    get_fonts,
    ivory_canvas_open,
    sticker_data_uri,
    tape_strip,
    truncate,
    wrap_lines,
)


def render_about_spread_svg(profile_cfg: dict[str, Any], stickers_dir: Path) -> str:
    """Section 4: Compact editorial introduction with pull-quote and mascot sticker."""
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)
    dev = profile_cfg.get("developer") or {}

    ink = colors.get("text_charcoal", "#202020")
    muted = colors.get("text_secondary", "#6E6A63")
    cobalt = colors.get("accent_cobalt", "#4B69F0")
    coral = colors.get("accent_coral", "#ED665B")
    butter = colors.get("bg_butter", "#F5DB79")
    cream = colors.get("bg_cream", "#F5EFE4")
    border = colors.get("border_soft", "#E2D9CA")

    display = fonts.get("display", "sans-serif")
    body = fonts.get("body", "sans-serif")
    mono = fonts.get("mono", "monospace")

    quote = dev.get("about_quote") or "Engineering should feel thoughtful, tactile, and alive."
    paragraphs = list(dev.get("about_paragraphs") or [])[:2]

    w, h = CANVAS_WIDTH, 214
    parts = [ivory_canvas_open(w, h, "About Adithyen K", colors)]

    # Subtle organic paper shapes
    parts.append(f'<ellipse cx="180" cy="120" rx="140" ry="68" fill="{cream}" opacity="0.85" />')
    parts.append(f'<text x="42" y="42" fill="{cobalt}" font-family="{esc(mono)}" font-size="11" font-weight="700" letter-spacing="1.8">01  /  ABOUT ME</text>')

    # Highlighter mark behind pull quote
    parts.append(f'<rect x="42" y="102" width="248" height="16" rx="6" fill="{butter}" opacity="0.72" />')
    q_lines = wrap_lines(f'"{quote}"', width=28, max_lines=3)
    qy = 80
    for line in q_lines:
        parts.append(f'<text x="42" y="{qy}" fill="{ink}" font-family="{esc(display)}" font-size="22" font-weight="800" letter-spacing="-0.4">{esc(line)}</text>')
        qy += 28

    parts.append(f'<line x1="398" y1="42" x2="398" y2="178" stroke="{border}" stroke-width="1.2" />')

    py = 66
    for para in paragraphs:
        for line in wrap_lines(para, width=52, max_lines=3):
            parts.append(f'<text x="424" y="{py}" fill="{ink}" font-family="{esc(body)}" font-size="13.5">{esc(line)}</text>')
            py += 20
        py += 10

    parts.append(f'<circle cx="430" cy="170" r="4" fill="{coral}" />')
    parts.append(f'<text x="442" y="174" fill="{muted}" font-family="{esc(mono)}" font-size="10.5">BASED IN INDIA  ·  BUILDING SYSTEMS &amp; INTERFACES</text>')

    uri = sticker_data_uri(stickers_dir / "builder-mascot-stamp.png", max_dim=112)
    if uri:
        parts.append(tape_strip(812, 34, w=48, h=14, angle=-8, fill=butter))
        parts.append(
            f'<image href="{uri}" x="760" y="42" width="108" height="108" filter="url(#sticker-shadow)" transform="rotate(5 814 96)" />'
        )

    parts.append("</svg>")
    return "\n".join(parts)


def _tech_glyph(kind: str, cx: int, cy: int, accent: str) -> str:
    if kind == "PY":
        return (
            f'<circle cx="{cx - 4}" cy="{cy - 3}" r="5" fill="{accent}" />'
            f'<circle cx="{cx + 4}" cy="{cy + 3}" r="5" fill="#F5DB79" />'
        )
    if kind == "FA":
        return f'<polygon points="{cx + 2},{cy - 9} {cx - 6},{cy + 1} {cx},{cy + 1} {cx - 2},{cy + 9} {cx + 6},{cy - 1} {cx},{cy - 1}" fill="{accent}" />'
    if kind == "RE":
        return (
            f'<ellipse cx="{cx}" cy="{cy}" rx="9" ry="4" fill="none" stroke="{accent}" stroke-width="1.6" transform="rotate(30 {cx} {cy})" />'
            f'<ellipse cx="{cx}" cy="{cy}" rx="9" ry="4" fill="none" stroke="{accent}" stroke-width="1.6" transform="rotate(-30 {cx} {cy})" />'
            f'<circle cx="{cx}" cy="{cy}" r="2.2" fill="{accent}" />'
        )
    if kind in ("PG", "RD"):
        return (
            f'<ellipse cx="{cx}" cy="{cy - 5}" rx="8" ry="3.2" fill="{accent}" />'
            f'<path d="M {cx - 8} {cy - 5} L {cx - 8} {cy + 4} A 8 3.2 0 0 0 {cx + 8} {cy + 4} L {cx + 8} {cy - 5}" fill="none" stroke="{accent}" stroke-width="1.6" />'
        )
    if kind in ("DK", "K8"):
        return (
            f'<rect x="{cx - 7}" y="{cy - 6}" width="6" height="6" rx="1.2" fill="{accent}" />'
            f'<rect x="{cx + 1}" y="{cy - 6}" width="6" height="6" rx="1.2" fill="{accent}" opacity="0.7" />'
            f'<rect x="{cx - 3}" y="{cy + 1}" width="6" height="6" rx="1.2" fill="{accent}" opacity="0.85" />'
        )
    if kind == "AZ":
        return f'<path d="M {cx - 7} {cy + 4} Q {cx - 9} {cy - 3} {cx - 2} {cy - 4} Q {cx + 2} {cy - 9} {cx + 7} {cy - 2} Q {cx + 10} {cy + 4} {cx + 5} {cy + 4} Z" fill="{accent}" />'
    if kind == "AI":
        return f'<polygon points="{cx},{cy - 9} {cx + 2.5},{cy - 2.5} {cx + 9},{cy} {cx + 2.5},{cy + 2.5} {cx},{cy + 9} {cx - 2.5},{cy + 2.5} {cx - 9},{cy} {cx - 2.5},{cy - 2.5}" fill="{accent}" />'
    return f'<rect x="{cx - 7}" y="{cy - 7}" width="14" height="14" rx="4" fill="{accent}" />'


def render_tech_playground_svg(profile_cfg: dict[str, Any], stickers_dir: Path) -> str:
    """Section 5: Scrapbook composition of custom illustrated die-cut technology stickers."""
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)
    dev = profile_cfg.get("developer") or {}

    ink = colors.get("text_charcoal", "#202020")
    muted = colors.get("text_secondary", "#6E6A63")
    paper = colors.get("bg_paper", "#FFFDF8")
    cream = colors.get("bg_cream", "#F5EFE4")
    cobalt = colors.get("accent_cobalt", "#4B69F0")
    coral = colors.get("accent_coral", "#ED665B")
    butter = colors.get("bg_butter", "#F5DB79")
    pink = colors.get("accent_pink", "#EBAFC1")

    display = fonts.get("display", "sans-serif")
    mono = fonts.get("mono", "monospace")

    techs = list(dev.get("playground_tech") or [])
    w, h = CANVAS_WIDTH, 312
    parts = [ivory_canvas_open(w, h, "Technology Playground", colors)]

    # Playful organic scrapbook blobs
    parts.append(f'<ellipse cx="260" cy="180" rx="190" ry="86" fill="{cream}" />')
    parts.append(f'<ellipse cx="660" cy="170" rx="180" ry="82" fill="{butter}" opacity="0.22" />')

    parts.append(f'<text x="42" y="42" fill="{coral}" font-family="{esc(mono)}" font-size="11" font-weight="700" letter-spacing="1.8">02  /  TECHNOLOGY PLAYGROUND</text>')
    parts.append(f'<text x="42" y="70" fill="{ink}" font-family="{esc(display)}" font-size="22" font-weight="800">Tools in the Studio Sticker Book.</text>')

    # Scattered scrapbook coordinates for 11 stickers (2 organic staggered rows)
    slots = [
        (54, 108, -4),
        (194, 100, 3),
        (338, 110, -2),
        (476, 98, 4),
        (618, 108, -3),
        (108, 198, 3),
        (246, 206, -4),
        (386, 196, 2),
        (524, 206, -3),
        (660, 196, 4),
        (754, 106, -5),
    ]
    tint_dots = [butter, pink, "#C7D2FE", "#FFD7BA", "#D8E4CE"]

    for idx, tech in enumerate(techs[:11]):
        sx, sy, angle = slots[idx]
        name = str(tech.get("name") or "")
        accent = str(tech.get("accent") or cobalt)
        glyph = str(tech.get("glyph") or "TC")
        sw = max(112, len(name) * 7.8 + 54)
        sh = 54
        cx, cy = sx + sw / 2, sy + sh / 2
        dot_bg = tint_dots[idx % len(tint_dots)]

        parts.append(f'<g transform="rotate({angle} {cx:.1f} {cy:.1f})" filter="url(#sticker-shadow)">')
        # Outer thick white die-cut sticker outline
        parts.append(f'<rect x="{sx - 4}" y="{sy - 4}" width="{sw + 8}" height="{sh + 8}" rx="18" fill="#FFFFFF" />')
        parts.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="14" fill="{paper}" stroke="{accent}" stroke-width="1.4" />')
        parts.append(f'<circle cx="{sx + 24}" cy="{sy + 27}" r="15" fill="{dot_bg}" opacity="0.65" />')
        parts.append(_tech_glyph(glyph, sx + 24, sy + 27, accent))
        parts.append(f'<text x="{sx + 46}" y="{sy + 32}" fill="{ink}" font-family="{esc(display)}" font-size="13.5" font-weight="800">{esc(name)}</text>')
        parts.append("</g>")

    uri = sticker_data_uri(stickers_dir / "workspace-rocket.png", max_dim=106)
    if uri:
        parts.append(
            f'<image href="{uri}" x="780" y="182" width="100" height="82" filter="url(#sticker-shadow)" transform="rotate(6 830 223)" />'
        )
    parts.append(f'<text x="42" y="290" fill="{muted}" font-family="{esc(mono)}" font-size="10">COLLECTIBLE STUDIO STICKERS  ·  BACKEND · FRONTEND · CLOUD · AI</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def render_projects_showcase_svg(
    profile_cfg: dict[str, Any],
    repos_data: dict[str, Any],
    stickers_dir: Path,
) -> str:
    """Section 6: Four varied editorial project compositions (Polaroid, Sticky Note, Spotlight, Column)."""
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)

    ink = colors.get("text_charcoal", "#202020")
    muted = colors.get("text_secondary", "#6E6A63")
    paper = colors.get("bg_paper", "#FFFDF8")
    cream = colors.get("bg_cream", "#F5EFE4")
    butter = colors.get("bg_butter", "#F5DB79")
    cobalt = colors.get("accent_cobalt", "#4B69F0")
    coral = colors.get("accent_coral", "#ED665B")
    orange = colors.get("accent_orange", "#FFAD73")
    sage = colors.get("accent_sage", "#A9B99A")
    border = colors.get("border_soft", "#E2D9CA")

    display = fonts.get("display", "sans-serif")
    body = fonts.get("body", "sans-serif")
    mono = fonts.get("mono", "monospace")

    projects = list(repos_data.get("featured_projects") or [])
    w, h = CANVAS_WIDTH, 668
    parts = [ivory_canvas_open(w, h, "Selected Works Showcase", colors)]

    parts.append(f'<text x="42" y="42" fill="{cobalt}" font-family="{esc(mono)}" font-size="11" font-weight="700" letter-spacing="1.8">03  /  PROJECT SHOWCASE</text>')
    parts.append(f'<text x="42" y="72" fill="{ink}" font-family="{esc(display)}" font-size="24" font-weight="800">Selected Builds &amp; Systems.</text>')

    def _get_sticker(name: str, dim: int = 86) -> str | None:
        return sticker_data_uri(stickers_dir / name, max_dim=dim)

    def _pills(px0: int, py0: int, max_x: int, techs: list[str], pill_bg: str) -> str:
        out = []
        px = float(px0)
        for t in techs:
            pw = len(t) * 6.0 + 16
            if px + pw > max_x:
                break
            out.append(
                f'<rect x="{px:.1f}" y="{py0}" width="{pw:.1f}" height="20" rx="10" fill="{pill_bg}" stroke="{border}" stroke-width="0.9" />'
                f'<text x="{px + pw / 2:.1f}" y="{py0 + 13.5}" text-anchor="middle" fill="{ink}" font-family="{esc(mono)}" font-size="9.5" font-weight="600">{esc(t)}</text>'
            )
            px += pw + 6
        return "".join(out)

    # 1. URL Shortener — Polaroid Cutout Composition (Top-Left, slightly tilted)
    if len(projects) >= 1:
        p = projects[0]
        parts.append('<g transform="rotate(-1.2 238 228)" filter="url(#paper-shadow)">')
        parts.append(f'<rect x="38" y="102" width="406" height="248" rx="10" fill="{paper}" stroke="{border}" stroke-width="1" />')
        parts.append(f'<rect x="52" y="116" width="378" height="156" rx="8" fill="{cream}" />')
        parts.append("</g>")
        parts.append(tape_strip(160, 102, w=74, h=16, angle=-5, fill=cobalt))
        parts.append(f'<text x="66" y="142" fill="{cobalt}" font-family="{esc(mono)}" font-size="9.5" font-weight="700">01 · BACKEND ARCHITECTURE</text>')
        parts.append(f'<text x="66" y="168" fill="{ink}" font-family="{esc(display)}" font-size="20" font-weight="800">{esc(p["name"])}</text>')
        for i, line in enumerate(wrap_lines(p.get("description") or "", 42, 2)):
            parts.append(f'<text x="66" y="{190 + i * 16}" fill="{muted}" font-family="{esc(body)}" font-size="11.5">{esc(line)}</text>')
        for i, feat in enumerate((p.get("verified_features") or [])[:2]):
            parts.append(f'<text x="66" y="{230 + i * 15}" fill="{ink}" font-family="{esc(body)}" font-size="10.5">• {esc(truncate(feat, 46))}</text>')
        uri = _get_sticker(p.get("sticker") or "anime-dev-hero.png", 86)
        if uri:
            parts.append(f'<image href="{uri}" x="342" y="122" width="82" height="82" filter="url(#sticker-shadow)" transform="rotate(6 383 163)" />')
        parts.append(_pills(54, 286, 428, p.get("technologies") or [], paper))
        meta = f'github.com/{p["repo"]} · ★ {p.get("stars") or 0}' if p.get("is_live") and p.get("repo") else "Public Architecture"
        parts.append(f'<text x="54" y="330" fill="{cobalt}" font-family="{esc(mono)}" font-size="10" font-weight="700">{esc(meta)}</text>')

    # 2. MessMate — Warm Butter-Yellow Sticky Note (Top-Right, tilted +1.5deg)
    if len(projects) >= 2:
        p = projects[1]
        parts.append('<g transform="rotate(1.4 662 232)" filter="url(#paper-shadow)">')
        parts.append(f'<rect x="468" y="106" width="392" height="242" rx="6" fill="#FDF3CE" stroke="#EAD99A" stroke-width="1" />')
        parts.append("</g>")
        parts.append(f'<circle cx="664" cy="116" r="7" fill="{coral}" filter="url(#sticker-shadow)" />')
        parts.append(f'<text x="490" y="142" fill="{coral}" font-family="{esc(mono)}" font-size="9.5" font-weight="700">02 · MOBILE PRODUCT</text>')
        parts.append(f'<text x="490" y="168" fill="{ink}" font-family="{esc(display)}" font-size="20" font-weight="800">{esc(p["name"])}</text>')
        for i, line in enumerate(wrap_lines(p.get("description") or "", 40, 2)):
            parts.append(f'<text x="490" y="{190 + i * 16}" fill="{ink}" font-family="{esc(body)}" font-size="11.5">{esc(line)}</text>')
        for i, feat in enumerate((p.get("verified_features") or [])[:2]):
            parts.append(f'<text x="490" y="{230 + i * 15}" fill="{muted}" font-family="{esc(body)}" font-size="10.5">• {esc(truncate(feat, 44))}</text>')
        uri = _get_sticker(p.get("sticker") or "messmate-bento.png", 90)
        if uri:
            parts.append(f'<image href="{uri}" x="758" y="122" width="84" height="84" filter="url(#sticker-shadow)" transform="rotate(-5 800 164)" />')
        parts.append(_pills(490, 280, 844, p.get("technologies") or [], paper))
        parts.append(f'<text x="490" y="324" fill="{muted}" font-family="{esc(mono)}" font-size="10">STATUS: IN STUDIO (PRIVATE REPO)</text>')

    # 3. RESQ — Coral Editorial Feature Strip (Bottom-Left)
    if len(projects) >= 3:
        p = projects[2]
        parts.append(f'<rect x="38" y="384" width="424" height="252" rx="16" fill="{paper}" stroke="{coral}" stroke-width="1.5" filter="url(#paper-shadow)" />')
        parts.append(f'<path d="M 38 400 Q 120 374 220 400 L 220 384 L 54 384 Q 38 384 38 400 Z" fill="{coral}" opacity="0.22" />')
        parts.append(f'<rect x="56" y="406" width="128" height="20" rx="10" fill="{coral}" />')
        parts.append(f'<text x="120" y="419.5" text-anchor="middle" fill="#FFFFFF" font-family="{esc(mono)}" font-size="9.5" font-weight="700">03 · REAL-TIME AI</text>')
        parts.append(f'<text x="56" y="452" fill="{ink}" font-family="{esc(display)}" font-size="22" font-weight="800">{esc(p["name"])}</text>')
        for i, line in enumerate(wrap_lines(p.get("description") or "", 42, 2)):
            parts.append(f'<text x="56" y="{474 + i * 16}" fill="{muted}" font-family="{esc(body)}" font-size="11.5">{esc(line)}</text>')
        for i, feat in enumerate((p.get("verified_features") or [])[:2]):
            parts.append(f'<text x="56" y="{516 + i * 15}" fill="{ink}" font-family="{esc(body)}" font-size="10.5">• {esc(truncate(feat, 48))}</text>')
        uri = _get_sticker(p.get("sticker") or "workspace-rocket.png", 92)
        if uri:
            parts.append(f'<image href="{uri}" x="358" y="400" width="90" height="82" filter="url(#sticker-shadow)" transform="rotate(6 403 441)" />')
        parts.append(_pills(56, 562, 444, p.get("technologies") or [], cream))
        meta = f'github.com/{p["repo"]} · ★ {p.get("stars") or 0}' if p.get("is_live") and p.get("repo") else "Real-time Dispatch"
        parts.append(f'<text x="56" y="610" fill="{coral}" font-family="{esc(mono)}" font-size="10" font-weight="700">{esc(meta)}</text>')

    # 4. Magizh Innovation — Open Sage Editorial Column (Bottom-Right, borderless paper collage)
    if len(projects) >= 4:
        p = projects[3]
        parts.append(f'<rect x="486" y="392" width="374" height="244" rx="18" fill="#E8EFE1" />')
        parts.append(tape_strip(673, 392, w=84, h=16, angle=3, fill=orange))
        parts.append(f'<text x="508" y="424" fill="#465D38" font-family="{esc(mono)}" font-size="9.5" font-weight="700">04 · EVENT PLATFORM</text>')
        parts.append(f'<text x="508" y="452" fill="{ink}" font-family="{esc(display)}" font-size="21" font-weight="800">{esc(p["name"])}</text>')
        for i, line in enumerate(wrap_lines(p.get("description") or "", 38, 2)):
            parts.append(f'<text x="508" y="{474 + i * 16}" fill="{ink}" font-family="{esc(body)}" font-size="11.5">{esc(line)}</text>')
        for i, feat in enumerate((p.get("verified_features") or [])[:2]):
            parts.append(f'<text x="508" y="{516 + i * 15}" fill="{muted}" font-family="{esc(body)}" font-size="10.5">• {esc(truncate(feat, 44))}</text>')
        uri = _get_sticker(p.get("sticker") or "magizh-event.png", 92)
        if uri:
            parts.append(f'<image href="{uri}" x="752" y="408" width="90" height="90" filter="url(#sticker-shadow)" transform="rotate(-6 797 453)" />')
        parts.append(_pills(508, 562, 842, p.get("technologies") or [], paper))
        parts.append(f'<text x="508" y="610" fill="#465D38" font-family="{esc(mono)}" font-size="10" font-weight="700">STATUS: STUDIO ARCHIVE (CONFIGURABLE)</text>')

    parts.append("</svg>")
    return "\n".join(parts)


def render_snapshot_svg(
    profile_cfg: dict[str, Any],
    profile_data: dict[str, Any],
    repos_data: dict[str, Any],
) -> str:
    """Section 7: Compact 4-stat Developer Snapshot (no charts, no repetitive cards)."""
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)

    ink = colors.get("text_charcoal", "#202020")
    muted = colors.get("text_secondary", "#6E6A63")
    cobalt = colors.get("accent_cobalt", "#4B69F0")
    coral = colors.get("accent_coral", "#ED665B")
    butter = colors.get("bg_butter", "#F5DB79")
    sage = colors.get("accent_sage", "#A9B99A")
    border = colors.get("border_soft", "#E2D9CA")

    display = fonts.get("display", "sans-serif")
    body = fonts.get("body", "sans-serif")
    mono = fonts.get("mono", "monospace")

    recent_names = [r["name"] for r in (repos_data.get("recent_repositories") or [])[:3] if r.get("name")]
    recent_line = " · ".join(recent_names) if recent_names else "none recently"

    stats = [
        ("PUBLIC REPOS", format_num(profile_data.get("public_repos")), "repositories", cobalt),
        ("STARS RECEIVED", format_num(profile_data.get("total_stars")), "community stars", coral),
        ("FOLLOWERS", format_num(profile_data.get("followers")), "developers", butter),
        ("RECENTLY UPDATED", format_num(profile_data.get("active_repos_30d")), "active in 30d", sage),
    ]

    w, h = CANVAS_WIDTH, 186
    parts = [ivory_canvas_open(w, h, "Developer Snapshot", colors)]
    parts.append(f'<text x="42" y="38" fill="{cobalt}" font-family="{esc(mono)}" font-size="11" font-weight="700" letter-spacing="1.8">04  /  DEVELOPER SNAPSHOT</text>')
    parts.append(f'<text x="{w - 42}" y="38" text-anchor="end" fill="{muted}" font-family="{esc(mono)}" font-size="10">SYNCED {esc(profile_data.get("synced_at", ""))}</text>')

    col_w = 204
    for idx, (label, val, sub, accent) in enumerate(stats):
        cx = 42 + idx * col_w
        parts.append(f'<circle cx="{cx + 22}" cy="92" r="24" fill="{accent}" opacity="0.28" />')
        parts.append(f'<text x="{cx + 12}" y="102" fill="{ink}" font-family="{esc(display)}" font-size="34" font-weight="800">{esc(val)}</text>')
        parts.append(f'<text x="{cx + 12}" y="122" fill="{ink}" font-family="{esc(mono)}" font-size="10" font-weight="700">{esc(label)}</text>')
        parts.append(f'<text x="{cx + 12}" y="138" fill="{muted}" font-family="{esc(body)}" font-size="10.5">{esc(sub)}</text>')
        if idx < 3:
            parts.append(f'<line x1="{cx + col_w - 14}" y1="62" x2="{cx + col_w - 14}" y2="142" stroke="{border}" stroke-width="1" />')

    parts.append(f'<text x="42" y="168" fill="{muted}" font-family="{esc(mono)}" font-size="10.5">LATEST PUSHES: {esc(truncate(recent_line, 74))}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def render_weekly_ai_svg(
    profile_cfg: dict[str, Any],
    weekly_data: dict[str, Any],
    stickers_dir: Path | None = None,
) -> str:
    """Section 8: Editorial Weekly AI Dispatch newsletter."""
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)

    ink = colors.get("text_charcoal", "#202020")
    muted = colors.get("text_secondary", "#6E6A63")
    paper = colors.get("bg_paper", "#FFFDF8")
    cream = colors.get("bg_cream", "#F5EFE4")
    butter = colors.get("bg_butter", "#F5DB79")
    cobalt = colors.get("accent_cobalt", "#4B69F0")
    coral = colors.get("accent_coral", "#ED665B")
    pink = colors.get("accent_pink", "#EBAFC1")
    border = colors.get("border_soft", "#E2D9CA")

    display = fonts.get("display", "sans-serif")
    body = fonts.get("body", "sans-serif")
    mono = fonts.get("mono", "monospace")

    w, h = CANVAS_WIDTH, 314
    parts = [ivory_canvas_open(w, h, "Weekly AI Dispatch", colors)]

    # Open magazine newsletter sheet
    parts.append(f'<rect x="34" y="24" width="{w - 68}" height="{h - 44}" rx="14" fill="{paper}" stroke="{border}" stroke-width="1" filter="url(#paper-shadow)" />')
    parts.append(tape_strip(450, 24, w=92, h=16, angle=-2, fill=pink))

    parts.append(f'<text x="58" y="58" fill="{coral}" font-family="{esc(mono)}" font-size="10.5" font-weight="700" letter-spacing="1.6">05  /  WEEKLY AI DISPATCH</text>')
    parts.append(f'<text x="58" y="86" fill="{ink}" font-family="{esc(display)}" font-size="22" font-weight="800">Notes from the Studio Week.</text>')
    parts.append(
        f'<text x="58" y="106" fill="{muted}" font-family="{esc(mono)}" font-size="10">WINDOW {esc(weekly_data.get("window_start", ""))} -&gt; {esc(weekly_data.get("window_end", ""))}  ·  {esc(weekly_data.get("provider", "DETERMINISTIC FALLBACK"))}</text>'
    )
    parts.append(f'<line x1="58" y1="118" x2="{w - 58}" y2="118" stroke="{border}" stroke-width="1" />')

    # Summary paragraph
    parts.append(f'<text x="58" y="142" fill="{cobalt}" font-family="{esc(mono)}" font-size="10" font-weight="700">SUMMARY</text>')
    for i, line in enumerate(wrap_lines(weekly_data.get("worked_on") or "", width=88, max_lines=2)):
        parts.append(f'<text x="58" y="{160 + i * 17}" fill="{ink}" font-family="{esc(body)}" font-size="13" font-weight="600">{esc(line)}</text>')

    # Projects & Technologies pills
    parts.append(f'<text x="58" y="206" fill="{cobalt}" font-family="{esc(mono)}" font-size="10" font-weight="700">PROJECTS</text>')
    px = 132.0
    for r in (weekly_data.get("repositories") or [])[:4]:
        pw = len(r) * 6.2 + 16
        if px + pw > 450:
            break
        parts.append(
            f'<rect x="{px:.1f}" y="192" width="{pw:.1f}" height="20" rx="10" fill="{cream}" stroke="{border}" stroke-width="0.9" />'
            f'<text x="{px + pw / 2:.1f}" y="205.5" text-anchor="middle" fill="{ink}" font-family="{esc(mono)}" font-size="9.5">{esc(r)}</text>'
        )
        px += pw + 6

    parts.append(f'<text x="470" y="206" fill="{coral}" font-family="{esc(mono)}" font-size="10" font-weight="700">TECH</text>')
    tx = 516.0
    for t in (weekly_data.get("technologies") or [])[:4]:
        tw = len(t) * 6.2 + 16
        if tx + tw > w - 58:
            break
        parts.append(
            f'<rect x="{tx:.1f}" y="192" width="{tw:.1f}" height="20" rx="10" fill="{cream}" stroke="{border}" stroke-width="0.9" />'
            f'<text x="{tx + tw / 2:.1f}" y="205.5" text-anchor="middle" fill="{ink}" font-family="{esc(mono)}" font-size="9.5">{esc(t)}</text>'
        )
        tx += tw + 6

    # Highlighted AI Observation callout
    parts.append(f'<rect x="58" y="228" width="{w - 116}" height="46" rx="10" fill="{cream}" />')
    parts.append(f'<rect x="58" y="228" width="5" height="46" rx="2.5" fill="{butter}" />')
    parts.append(f'<text x="74" y="246" fill="{muted}" font-family="{esc(mono)}" font-size="9.5" font-weight="700">AI OBSERVATION</text>')
    obs_lines = wrap_lines(weekly_data.get("ai_observation") or "", width=86, max_lines=1)
    if obs_lines:
        parts.append(f'<text x="74" y="264" fill="{ink}" font-family="{esc(body)}" font-size="12">{esc(obs_lines[0])}</text>')

    parts.append("</svg>")
    return "\n".join(parts)


def _interest_doodle(kind: str, cx: int, cy: int, accent: str, ink: str) -> str:
    if kind == "server":
        return (
            f'<rect x="{cx - 18}" y="{cy - 16}" width="36" height="12" rx="4" fill="#FFFDF8" stroke="{ink}" stroke-width="1.5" />'
            f'<rect x="{cx - 18}" y="{cy + 2}" width="36" height="12" rx="4" fill="#FFFDF8" stroke="{ink}" stroke-width="1.5" />'
            f'<circle cx="{cx - 10}" cy="{cy - 10}" r="2.5" fill="{accent}" />'
            f'<circle cx="{cx - 10}" cy="{cy + 8}" r="2.5" fill="{accent}" />'
        )
    if kind == "mesh":
        return (
            f'<line x1="{cx - 14}" y1="{cy - 8}" x2="{cx + 14}" y2="{cy - 8}" stroke="{ink}" stroke-width="1.5" />'
            f'<line x1="{cx - 14}" y1="{cy - 8}" x2="{cx}" y2="{cy + 12}" stroke="{ink}" stroke-width="1.5" />'
            f'<line x1="{cx + 14}" y1="{cy - 8}" x2="{cx}" y2="{cy + 12}" stroke="{ink}" stroke-width="1.5" />'
            f'<circle cx="{cx - 14}" cy="{cy - 8}" r="5" fill="{accent}" stroke="{ink}" stroke-width="1.4" />'
            f'<circle cx="{cx + 14}" cy="{cy - 8}" r="5" fill="#FFFDF8" stroke="{ink}" stroke-width="1.4" />'
            f'<circle cx="{cx}" cy="{cy + 12}" r="5" fill="{accent}" stroke="{ink}" stroke-width="1.4" />'
        )
    if kind == "cloud":
        return (
            f'<path d="M {cx - 14} {cy + 8} Q {cx - 20} {cy - 4} {cx - 6} {cy - 6} Q {cx} {cy - 18} {cx + 10} {cy - 6} Q {cx + 22} {cy - 4} {cx + 16} {cy + 8} Z" fill="#FFFDF8" stroke="{ink}" stroke-width="1.5" />'
            f'<circle cx="{cx + 4}" cy="{cy + 1}" r="3" fill="{accent}" />'
        )
    return (
        f'<polygon points="{cx},{cy - 16} {cx + 4},{cy - 4} {cx + 16},{cy} {cx + 4},{cy + 4} {cx},{cy + 16} {cx - 4},{cy + 4} {cx - 16},{cy} {cx - 4},{cy - 4}" fill="{accent}" stroke="{ink}" stroke-width="1.3" />'
    )


def render_exploring_svg(profile_cfg: dict[str, Any]) -> str:
    """Section 9: Currently Exploring decorative editorial vignettes."""
    colors = get_colors(profile_cfg)
    fonts = get_fonts(profile_cfg)
    dev = profile_cfg.get("developer") or {}

    ink = colors.get("text_charcoal", "#202020")
    muted = colors.get("text_secondary", "#6E6A63")
    cream = colors.get("bg_cream", "#F5EFE4")
    accent_map = {
        "cobalt": colors.get("accent_cobalt", "#4B69F0"),
        "coral": colors.get("accent_coral", "#ED665B"),
        "orange": colors.get("accent_orange", "#FFAD73"),
        "sage": colors.get("accent_sage", "#A9B99A"),
    }

    display = fonts.get("display", "sans-serif")
    body = fonts.get("body", "sans-serif")
    mono = fonts.get("mono", "monospace")

    items = list(dev.get("exploring") or [])[:4]
    w, h = CANVAS_WIDTH, 224
    parts = [ivory_canvas_open(w, h, "Currently Exploring", colors)]
    parts.append(f'<text x="42" y="40" fill="{accent_map["coral"]}" font-family="{esc(mono)}" font-size="11" font-weight="700" letter-spacing="1.8">06  /  CURRENTLY EXPLORING</text>')
    parts.append(f'<text x="42" y="68" fill="{ink}" font-family="{esc(display)}" font-size="22" font-weight="800">Curiosities on the Desk.</text>')

    col_w = 204
    for idx, item in enumerate(items):
        cx = 42 + idx * col_w
        ac = accent_map.get(item.get("accent", "cobalt"), accent_map["cobalt"])
        parts.append(f'<ellipse cx="{cx + 36}" cy="122" rx="34" ry="26" fill="{cream}" />')
        parts.append(f'<circle cx="{cx + 50}" cy="112" r="14" fill="{ac}" opacity="0.25" />')
        parts.append(_interest_doodle(item.get("kind", "spark"), cx + 36, 122, ac, ink))
        parts.append(f'<text x="{cx}" y="172" fill="{ink}" font-family="{esc(display)}" font-size="14" font-weight="800">{esc(item.get("title", ""))}</text>')
        for l_i, line in enumerate(wrap_lines(item.get("note", ""), width=24, max_lines=2)):
            parts.append(f'<text x="{cx}" y="{190 + l_i * 15}" fill="{muted}" font-family="{esc(body)}" font-size="11">{esc(line)}</text>')

    parts.append("</svg>")
    return "\n".join(parts)
