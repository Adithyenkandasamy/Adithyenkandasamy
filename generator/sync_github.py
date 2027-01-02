"""Incremental GitHub Data Sync rendering neofetch dark/light SVGs and README sections."""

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
from renderer.ascii_linux import (
    render_linux_activity,
    render_linux_projects,
)
from renderer.common import validate_svg
from renderer.neofetch_svg import render_neofetch_svg

ROOT_DIR = Path(__file__).resolve().parent.parent
log = get_logger("sync_github")


def _write_svg(path: Path, content: str) -> None:
    validate_svg(content, label=path.name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content + "\n", encoding="utf-8")


def _format_hero_picture() -> str:
    return "\n".join(
        [
            "<div align=\"center\">",
            "  <picture>",
            '    <source media="(prefers-color-scheme: dark)" srcset="assets/neofetch-dark.svg" />',
            '    <source media="(prefers-color-scheme: light)" srcset="assets/neofetch-light.svg" />',
            '    <img src="assets/neofetch-dark.svg" width="100%" alt="adithyen@kandasamy neofetch" />',
            "  </picture>",
            "</div>",
        ]
    )


def run_sync(
    root_dir: Path = ROOT_DIR,
    use_cache: bool = True,
    force: bool = False,
) -> dict[str, Any]:
    profile_cfg = json.loads((root_dir / "config" / "profile.json").read_text(encoding="utf-8"))
    projects_cfg = json.loads((root_dir / "config" / "projects.json").read_text(encoding="utf-8"))

    gh_cfg = profile_cfg.get("github") or {}
    username = gh_cfg.get("username") or "Adithyenkandasamy"
    auto_cfg = profile_cfg.get("automation") or {}

    client = GitHubClient(
        api_base=gh_cfg.get("api_base", "https://api.github.com"),
        graphql_url=gh_cfg.get("graphql_url", "https://api.github.com/graphql"),
        cache_dir=root_dir / ".cache" / "github",
        cache_ttl_seconds=int(auto_cfg.get("cache_ttl_seconds", 900)),
        use_cache=use_cache,
    )

    log.info(
        "Starting real-time GitHub data sync",
        extra={"fields": {"username": username, "has_token": client.has_token}},
    )
    user = client.get_user(username)
    repos = client.get_all_public_repositories(username)
    gql_overview = client.get_user_overview_graphql(username)
    raw_contrib = (gql_overview or {}).get("contributionsCollection")
    events = client.get_public_events(username, per_page=40)

    loc_cache_path = root_dir / "data" / "loc_cache.json"
    loc_stats = client.get_commit_and_loc_totals(
        username,
        (gql_overview or {}).get("id"),
        repos,
        loc_cache_path,
    )

    avatar_ascii_path = root_dir / "data" / "avatar_ascii.txt"
    avatar_json_path = avatar_ascii_path.with_suffix(".json")
    avatar_bytes = None
    if force or not avatar_ascii_path.exists() or not avatar_json_path.exists():
        avatar_url = (gql_overview or {}).get("avatarUrl") or (user or {}).get("avatar_url")
        avatar_bytes = client.fetch_avatar_bytes(avatar_url)

    contrib_data = parse_contributions(
        raw_contrib, max_weeks=int((profile_cfg.get("contributions") or {}).get("weeks", 53))
    )
    profile_data = collect_profile_dataset(
        profile_cfg,
        user,
        repos,
        contrib_data,
        gql_overview=gql_overview,
        loc_stats=loc_stats,
        avatar_ascii_path=avatar_ascii_path,
        avatar_bytes=avatar_bytes,
    )
    repos_data = collect_repositories_dataset(
        client, list(projects_cfg.get("featured_projects") or []), repos
    )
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
    assets_dir = root_dir / "assets"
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

    dark_svg = assets_dir / "neofetch-dark.svg"
    light_svg = assets_dir / "neofetch-light.svg"
    if profile_changed or force or not dark_svg.exists() or not light_svg.exists():
        _write_svg(dark_svg, render_neofetch_svg(profile_cfg, profile_data, avatar_ascii_path, mode="dark"))
        _write_svg(light_svg, render_neofetch_svg(profile_cfg, profile_data, avatar_ascii_path, mode="light"))
        readme_text, ch = replace_readme_marker(readme_text, "HERO", _format_hero_picture())
        readme_modified = readme_modified or ch

    if repos_changed or force:
        readme_text, ch = replace_readme_marker(
            readme_text, "PROJECTS", render_linux_projects(repos_data)
        )
        readme_modified = readme_modified or ch

    if act_changed or force:
        readme_text, ch = replace_readme_marker(
            readme_text, "ACTIVITY", render_linux_activity(activity_data)
        )
        readme_modified = readme_modified or ch

    if readme_modified:
        readme_path.write_text(readme_text, encoding="utf-8")

    summary = {
        "updated_datasets": updated_datasets,
        "readme_modified": readme_modified,
    }
    log.info("Incremental sync complete", extra={"fields": summary})
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Real-time incremental GitHub sync for neofetch README.")
    parser.add_argument("--no-cache", action="store_true", help="Bypass GitHub API disk cache.")
    parser.add_argument("--force", action="store_true", help="Force regenerate all SVGs and markers.")
    args = parser.parse_args()
    run_sync(use_cache=not args.no_cache, force=args.force)


if __name__ == "__main__":
    main()
