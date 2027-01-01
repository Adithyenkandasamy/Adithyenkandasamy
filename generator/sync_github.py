"""Incremental GitHub Data Sync for ADITHYEN® — The Digital Playground."""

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
from renderer.animations import render_ai_mascot_header_gif, render_hero_magazine_gif
from renderer.common import validate_svg
from renderer.editorial import (
    render_about_spread_svg,
    render_exploring_svg,
    render_projects_showcase_svg,
    render_snapshot_svg,
    render_tech_playground_svg,
)
from renderer.editorial_chrome import render_editorial_footer_svg, render_pill_button_svg

ROOT_DIR = Path(__file__).resolve().parent.parent
log = get_logger("sync_github")


def _write_svg(path: Path, svg_text: str) -> None:
    validate_svg(svg_text, label=path.name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg_text + "\n", encoding="utf-8")


def _format_snapshot_section(profile_data: dict[str, Any], repos_data: dict[str, Any]) -> str:
    recent = ", ".join(
        f"`{r['name']}`" for r in (repos_data.get("recent_repositories") or [])[:3] if r.get("name")
    )
    return "\n".join(
        [
            '<div align="center">',
            '  <img src="assets/visualizations/snapshot.svg" width="100%" alt="Developer Snapshot" />',
            "</div>",
            "",
            f"<sub>Recently updated: {recent or 'pending'} · Last GitHub sync: `{profile_data.get('synced_at', '')}`</sub>",
        ]
    )


def _format_projects_section(repos_data: dict[str, Any]) -> str:
    featured = repos_data.get("featured_projects") or []
    links: list[str] = []
    for proj in featured:
        if proj.get("url"):
            links.append(f'<a href="{proj["url"]}"><strong>{proj["name"]}</strong></a>')
        else:
            links.append(f"<span><strong>{proj['name']}</strong> <em>(private)</em></span>")

    return "\n".join(
        [
            '<div align="center">',
            '  <img src="assets/visualizations/projects-showcase.svg" width="100%" alt="Selected Projects Showcase" />',
            "</div>",
            "",
            f'<p align="center">{" &nbsp;·&nbsp; ".join(links)}</p>',
        ]
    )


def ensure_static_assets(
    profile_cfg: dict[str, Any],
    root_dir: Path,
    rebuild: bool = False,
) -> list[str]:
    """Generate reusable editorial animations and static illustrations only when missing or forced."""
    updated: list[str] = []
    stickers_dir = root_dir / "assets" / "stickers"
    anim_dir = root_dir / "assets" / "animations"
    viz_dir = root_dir / "assets" / "visualizations"

    hero_gif = anim_dir / "hero-magazine.gif"
    mascot_gif = anim_dir / "ai-mascot-header.gif"
    if rebuild or not hero_gif.exists():
        render_hero_magazine_gif(profile_cfg, stickers_dir, hero_gif)
        updated.append(str(hero_gif.relative_to(root_dir)))
    if rebuild or not mascot_gif.exists():
        render_ai_mascot_header_gif(profile_cfg, stickers_dir, mascot_gif)
        updated.append(str(mascot_gif.relative_to(root_dir)))

    colors = (profile_cfg.get("theme") or {}).get("colors") or {}
    static_svgs = {
        viz_dir / "about-spread.svg": render_about_spread_svg(profile_cfg, stickers_dir),
        viz_dir / "tech-playground.svg": render_tech_playground_svg(profile_cfg, stickers_dir),
        viz_dir / "exploring.svg": render_exploring_svg(profile_cfg),
        viz_dir / "btn_portfolio.svg": render_pill_button_svg(
            profile_cfg, "Portfolio", colors.get("accent_coral", "#ED665B")
        ),
        viz_dir / "btn_github.svg": render_pill_button_svg(
            profile_cfg, "GitHub", colors.get("accent_cobalt", "#4B69F0")
        ),
        viz_dir / "btn_linkedin.svg": render_pill_button_svg(
            profile_cfg, "LinkedIn", colors.get("accent_orange", "#FFAD73")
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

    profile_changed = save_dataset_if_changed(data_dir / "profile.json", profile_data, force=force)
    repos_changed = save_dataset_if_changed(data_dir / "repositories.json", repos_data, force=force)
    lang_changed = save_dataset_if_changed(data_dir / "languages.json", lang_data, force=force)
    act_changed = save_dataset_if_changed(data_dir / "activity.json", activity_data, force=force)

    if profile_changed:
        updated_datasets.append("profile")
    if repos_changed:
        updated_datasets.append("repositories")
    if lang_changed:
        updated_datasets.append("languages")
    if act_changed:
        updated_datasets.append("activity")

    # Developer Snapshot (only 4 stats, driven by profile + recent repositories)
    snapshot_svg = viz_dir / "snapshot.svg"
    if profile_changed or repos_changed or force or not snapshot_svg.exists():
        _write_svg(snapshot_svg, render_snapshot_svg(profile_cfg, profile_data, repos_data))
        readme_text, ch = replace_readme_marker(
            readme_text, "PROFILE", _format_snapshot_section(profile_data, repos_data)
        )
        readme_modified = readme_modified or ch

    # Featured Projects Showcase (4 varied editorial layouts)
    projects_svg = viz_dir / "projects-showcase.svg"
    if repos_changed or force or not projects_svg.exists():
        _write_svg(projects_svg, render_projects_showcase_svg(profile_cfg, repos_data, stickers_dir))
        readme_text, ch = replace_readme_marker(
            readme_text, "PROJECTS", _format_projects_section(repos_data)
        )
        readme_modified = readme_modified or ch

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
    parser.add_argument("--force", action="store_true", help="Force regenerate data-driven visuals and markers.")
    parser.add_argument("--rebuild-static", action="store_true", help="Rebuild reusable editorial illustrations and GIFs.")
    args = parser.parse_args()
    run_sync(
        use_cache=not args.no_cache,
        force=args.force,
        rebuild_static=args.rebuild_static,
    )


if __name__ == "__main__":
    main()
