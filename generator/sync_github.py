"""Incremental GitHub Data Sync: updates only changed datasets, visualizations, and README markers."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from generator.activity import collect_activity_dataset
from generator.github_client import GitHubClient
from generator.languages import collect_languages_dataset
from generator.logger import get_logger
from generator.profile import collect_profile_dataset, parse_contributions
from generator.repositories import collect_repositories_dataset
from generator.store import replace_readme_marker, save_dataset_if_changed
from renderer.animations import (
    render_ai_companion_gif,
    render_playground_hero_gif,
    render_sticker_showcase_gif,
)
from renderer.common import validate_svg
from renderer.editorial import (
    render_activity_svg,
    render_contributions_svg,
    render_languages_svg,
    render_profile_stats_svg,
    render_projects_svg,
)
from renderer.editorial_chrome import render_editorial_footer_svg, render_pill_button_svg

ROOT_DIR = Path(__file__).resolve().parent.parent
log = get_logger("sync_github")


def _write_svg(path: Path, svg_text: str) -> None:
    validate_svg(svg_text, label=path.name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg_text + "\n", encoding="utf-8")


def _format_profile_section(profile_data: dict[str, Any]) -> str:
    return "\n".join(
        [
            '<div align="center">',
            '  <img src="assets/visualizations/profile-stats.svg" width="100%" alt="GitHub Snapshot Statistics" />',
            "</div>",
            "",
            f"<sub>Last GitHub sync: `{profile_data.get('synced_at', '')}` · Public repos: **{profile_data.get('public_repos', 0)}** · Followers: **{profile_data.get('followers') if profile_data.get('followers') is not None else '—'}**</sub>",
        ]
    )


def _format_languages_section(lang_data: dict[str, Any]) -> str:
    top = ", ".join(f"`{l['name']}` ({l['percent']}%)" for l in (lang_data.get("languages") or [])[:4])
    return "\n".join(
        [
            '<div align="center">',
            '  <img src="assets/visualizations/languages.svg" width="100%" alt="Programming Language Breakdown" />',
            "</div>",
            "",
            f"<sub>Primary languages by repository bytes: {top or 'pending sync'}.</sub>",
        ]
    )


def _format_contributions_section(profile_data: dict[str, Any]) -> str:
    contrib = profile_data.get("contributions") or {}
    summary = (
        f"Total: **{contrib.get('total_contributions', 0)}** · Active days: **{contrib.get('active_days', 0)}** · Longest streak: **{contrib.get('longest_streak', 0)}d**"
        if contrib.get("available")
        else "Contribution graph populates when `GITHUB_TOKEN` is available."
    )
    return "\n".join(
        [
            '<div align="center">',
            '  <img src="assets/visualizations/contributions.svg" width="100%" alt="GitHub Contribution Scrapbook" />',
            "</div>",
            "",
            f"<sub>{summary}</sub>",
        ]
    )


def _format_projects_section(repos_data: dict[str, Any]) -> str:
    featured = repos_data.get("featured_projects") or []
    links = " &nbsp;·&nbsp; ".join(
        f'<a href="{p["url"]}"><strong>{p["name"]}</strong></a>'
        for p in featured
        if p.get("url")
    )
    recent = repos_data.get("recent_repositories") or []
    recent_links = " &nbsp;·&nbsp; ".join(
        f'<a href="{r["url"]}"><code>{r["name"]}</code></a>'
        for r in recent[:5]
        if r.get("url")
    )
    lines = [
        '<div align="center">',
        '  <img src="assets/visualizations/projects.svg" width="100%" alt="Featured Projects Showcase" />',
        "</div>",
        "",
    ]
    if links:
        lines.append(f"<p align=\"center\"><strong>Featured Repositories:</strong> {links}</p>")
    if recent_links:
        lines.append(f"<p align=\"center\"><strong>Recently Updated:</strong> {recent_links}</p>")
    return "\n".join(lines)


def _format_activity_section(activity_data: dict[str, Any]) -> str:
    return "\n".join(
        [
            '<div align="center">',
            '  <img src="assets/visualizations/activity.svg" width="100%" alt="Recent GitHub Activity" />',
            "</div>",
            "",
            f"<sub>Activity synced: `{activity_data.get('synced_at', '')}`</sub>",
        ]
    )


def ensure_static_assets(
    profile_cfg: dict[str, Any],
    root_dir: Path,
    rebuild: bool = False,
) -> list[str]:
    """Generate reusable animated GIFs and static editorial SVG chrome only when missing or forced."""
    updated: list[str] = []
    stickers_dir = root_dir / "assets" / "stickers"
    anim_dir = root_dir / "assets" / "animations"
    viz_dir = root_dir / "assets" / "visualizations"

    hero_gif = anim_dir / "playground-hero.gif"
    bot_gif = anim_dir / "ai-companion.gif"
    sticker_gif = anim_dir / "sticker-showcase.gif"

    if rebuild or not hero_gif.exists():
        render_playground_hero_gif(profile_cfg, stickers_dir, hero_gif)
        updated.append(str(hero_gif.relative_to(root_dir)))
    if rebuild or not bot_gif.exists():
        render_ai_companion_gif(profile_cfg, stickers_dir, bot_gif)
        updated.append(str(bot_gif.relative_to(root_dir)))
    if rebuild or not sticker_gif.exists():
        render_sticker_showcase_gif(profile_cfg, stickers_dir, sticker_gif)
        updated.append(str(sticker_gif.relative_to(root_dir)))

    colors = (profile_cfg.get("theme") or {}).get("colors") or {}
    static_svgs = {
        viz_dir / "btn_portfolio.svg": render_pill_button_svg(
            profile_cfg, "PORTFOLIO", "adhii-webpage.vercel.app", colors.get("accent_coral", "#ED665B")
        ),
        viz_dir / "btn_github.svg": render_pill_button_svg(
            profile_cfg, "GITHUB", "@Adithyenkandasamy", colors.get("accent_cobalt", "#4B69F0")
        ),
        viz_dir / "btn_linkedin.svg": render_pill_button_svg(
            profile_cfg, "LINKEDIN", "in/adithyen-k", colors.get("accent_orange", "#FFAD73")
        ),
        viz_dir / "footer.svg": render_editorial_footer_svg(profile_cfg),
    }
    for path, content in static_svgs.items():
        if rebuild or not path.exists():
            _write_svg(path, content)
            updated.append(str(path.relative_to(root_dir)))

    return updated


def run_sync(
    root_dir: Path = ROOT_DIR,
    use_cache: bool = True,
    force: bool = False,
    rebuild_static: bool = False,
) -> dict[str, Any]:
    profile_cfg = json.loads((root_dir / "config" / "profile.json").read_text(encoding="utf-8"))
    projects_cfg = json.loads((root_dir / "config" / "projects.json").read_text(encoding="utf-8"))

    gh_cfg = profile_cfg.get("github") or {}
    username = gh_cfg.get("username") or "Adithyenkandasamy"
    auto_cfg = profile_cfg.get("automation") or {}

    static_updates = ensure_static_assets(profile_cfg, root_dir, rebuild=rebuild_static)

    client = GitHubClient(
        api_base=gh_cfg.get("api_base", "https://api.github.com"),
        graphql_url=gh_cfg.get("graphql_url", "https://api.github.com/graphql"),
        cache_dir=root_dir / ".cache" / "github",
        cache_ttl_seconds=int(auto_cfg.get("cache_ttl_seconds", 900)),
        use_cache=use_cache,
    )

    log.info("Starting incremental GitHub data sync", extra={"fields": {"username": username, "has_token": client.has_token}})
    user = client.get_user(username)
    repos = client.get_all_public_repositories(username)
    raw_contrib = client.get_contributions_graphql(username)
    events = client.get_public_events(username, per_page=40)

    contrib_data = parse_contributions(raw_contrib, max_weeks=int((profile_cfg.get("contributions") or {}).get("weeks", 53)))
    profile_data = collect_profile_dataset(profile_cfg, user, repos, contrib_data)
    repos_data = collect_repositories_dataset(client, list(projects_cfg.get("featured_projects") or []), repos)
    lang_data = collect_languages_dataset(
        client,
        repos,
        max_items=int((profile_cfg.get("languages") or {}).get("max_items", 6)),
        include_forks=bool((profile_cfg.get("languages") or {}).get("include_forks", False)),
        exclude_languages=list((profile_cfg.get("languages") or {}).get("exclude_languages") or []),
    )
    activity_data = collect_activity_dataset(
        events,
        username=username,
        max_items=int((profile_cfg.get("activity") or {}).get("max_items", 7)),
    )

    data_dir = root_dir / "data"
    viz_dir = root_dir / "assets" / "visualizations"
    stickers_dir = root_dir / "assets" / "stickers"
    readme_path = root_dir / "README.md"
    readme_text = readme_path.read_text(encoding="utf-8")
    readme_modified = False
    updated_datasets: list[str] = []

    # 1. Profile & Contributions
    profile_changed = save_dataset_if_changed(data_dir / "profile.json", profile_data, force=force)
    stats_svg = viz_dir / "profile-stats.svg"
    contrib_svg = viz_dir / "contributions.svg"
    if profile_changed or force or not stats_svg.exists() or not contrib_svg.exists():
        _write_svg(stats_svg, render_profile_stats_svg(profile_cfg, profile_data, stickers_dir))
        _write_svg(contrib_svg, render_contributions_svg(profile_cfg, profile_data))
        readme_text, ch1 = replace_readme_marker(readme_text, "PROFILE", _format_profile_section(profile_data))
        readme_text, ch2 = replace_readme_marker(readme_text, "CONTRIBUTIONS", _format_contributions_section(profile_data))
        readme_modified = readme_modified or ch1 or ch2
        updated_datasets.append("profile")

    # 2. Languages
    lang_changed = save_dataset_if_changed(data_dir / "languages.json", lang_data, force=force)
    lang_svg = viz_dir / "languages.svg"
    if lang_changed or force or not lang_svg.exists():
        _write_svg(lang_svg, render_languages_svg(profile_cfg, lang_data))
        readme_text, ch = replace_readme_marker(readme_text, "LANGUAGES", _format_languages_section(lang_data))
        readme_modified = readme_modified or ch
        updated_datasets.append("languages")

    # 3. Repositories & Featured Projects
    repos_changed = save_dataset_if_changed(data_dir / "repositories.json", repos_data, force=force)
    proj_svg = viz_dir / "projects.svg"
    if repos_changed or force or not proj_svg.exists():
        _write_svg(proj_svg, render_projects_svg(profile_cfg, repos_data, stickers_dir))
        readme_text, ch = replace_readme_marker(readme_text, "PROJECTS", _format_projects_section(repos_data))
        readme_modified = readme_modified or ch
        updated_datasets.append("repositories")

    # 4. Activity
    act_changed = save_dataset_if_changed(data_dir / "activity.json", activity_data, force=force)
    act_svg = viz_dir / "activity.svg"
    if act_changed or force or not act_svg.exists():
        _write_svg(act_svg, render_activity_svg(profile_cfg, activity_data))
        readme_text, ch = replace_readme_marker(readme_text, "ACTIVITY", _format_activity_section(activity_data))
        readme_modified = readme_modified or ch
        updated_datasets.append("activity")

    if readme_modified:
        readme_path.write_text(readme_text, encoding="utf-8")

    summary = {
        "updated_datasets": updated_datasets,
        "static_updates": static_updates,
        "readme_modified": readme_modified,
    }
    log.info("Incremental sync complete", extra={"fields": summary})
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Incremental GitHub Data Sync for ADITHYEN® Digital Playground.")
    parser.add_argument("--no-cache", action="store_true", help="Bypass GitHub API disk cache.")
    parser.add_argument("--force", action="store_true", help="Force regenerate all data-driven SVGs and markers.")
    parser.add_argument("--rebuild-static", action="store_true", help="Rebuild static stickers/animations/chrome.")
    args = parser.parse_args()
    run_sync(
        use_cache=not args.no_cache,
        force=args.force,
        rebuild_static=args.rebuild_static,
    )


if __name__ == "__main__":
    main()
