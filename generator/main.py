"""Orchestrate GitHub data collection, SVG rendering, validation, and README generation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from generator.activity import collect_activity
from generator.contributions import collect_contributions
from generator.github_client import GitHubClient
from generator.languages import collect_languages
from generator.repositories import collect_projects
from generator.statistics import collect_statistics
from renderer.activity import render_activity
from renderer.common import validate_svg
from renderer.contributions import render_contributions
from renderer.footer import render_footer
from renderer.hero import render_hero
from renderer.languages import render_languages
from renderer.profile import render_profile
from renderer.projects import render_projects
from renderer.social import render_social_button
from renderer.stats import render_stats
from renderer.terminal import render_terminal

ROOT_DIR = Path(__file__).resolve().parent.parent


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_svg(path: Path, content: str) -> None:
    validate_svg(content, label=path.name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content + "\n", encoding="utf-8")


def build_readme(
    profile_cfg: dict[str, Any],
    projects: list[dict[str, Any]],
    root_dir: Path,
    check_external: bool = True,
) -> str:
    links = profile_cfg.get("links") or {}
    integrations = profile_cfg.get("integrations") or {}
    dev = profile_cfg.get("developer") or {}
    name = dev.get("name") or "Adithyen K"

    lines: list[str] = [
        '<div align="center">',
        "",
        f'<img src="assets/hero.svg" width="100%" alt="{name} — Cyber Terminal Header" />',
        "",
    ]

    # Optional external integrations with strict availability check
    pv_cfg = integrations.get("profile_views") or {}
    if pv_cfg.get("enabled") and pv_cfg.get("url"):
        if not check_external or GitHubClient.check_url_available(pv_cfg["url"], timeout=3):
            lines.append(
                f'<img src="{pv_cfg["url"]}" alt="Profile Views" />'
            )
            lines.append("")

    lines.extend(
        [
            '<img src="assets/profile.svg" width="100%" alt="System Overview &amp; Technical Architecture" />',
            "",
            '<img src="assets/stats.svg" width="100%" alt="Live GitHub Statistics" />',
            "",
            '<img src="assets/contributions.svg" width="100%" alt="Contribution Matrix" />',
            "",
        ]
    )

    snake_cfg = integrations.get("snake") or {}
    snake_rel = snake_cfg.get("asset_path") or ""
    if snake_cfg.get("enabled") and snake_rel and (root_dir / snake_rel).exists():
        lines.extend(
            [
                f'<img src="{snake_rel}" width="100%" alt="Contribution Grid Snake Animation" />',
                "",
            ]
        )

    lines.extend(
        [
            '<img src="assets/languages.svg" width="100%" alt="Language Distribution" />',
            "",
            '<img src="assets/projects.svg" width="100%" alt="Featured Projects" />',
            "",
        ]
    )

    # Clickable project quick-links for live GitHub repositories
    live_links = [
        f'<a href="{p["url"]}"><code>{p["name"]}</code></a>'
        for p in projects
        if p.get("url")
    ]
    if live_links:
        lines.append(
            "<p><strong>Live Repositories:</strong> " + " &nbsp;·&nbsp; ".join(live_links) + "</p>"
        )
        lines.append("")

    lines.extend(
        [
            '<img src="assets/activity.svg" width="100%" alt="Recent Activity Timeline" />',
            "",
        ]
    )

    trophy_cfg = integrations.get("trophy") or {}
    if trophy_cfg.get("enabled") and trophy_cfg.get("url"):
        if not check_external or GitHubClient.check_url_available(trophy_cfg["url"], timeout=3):
            lines.extend(
                [
                    f'<img src="{trophy_cfg["url"]}" width="100%" alt="GitHub Trophies" />',
                    "",
                ]
            )

    lines.extend(
        [
            '<img src="assets/terminal.svg" width="100%" alt="Developer Terminal Session" />',
            "",
            "<!-- Social Navigation -->",
            '<p align="center">',
        ]
    )

    if links.get("github"):
        lines.append(
            f'  <a href="{links["github"]}"><img src="assets/btn_github.svg" alt="GitHub Profile" /></a>'
        )
    if links.get("linkedin"):
        lines.append(
            f'  &nbsp;\n  <a href="{links["linkedin"]}"><img src="assets/btn_linkedin.svg" alt="LinkedIn Profile" /></a>'
        )
    if links.get("portfolio_enabled") and links.get("portfolio"):
        lines.append(
            f'  &nbsp;\n  <a href="{links["portfolio"]}"><img src="assets/btn_portfolio.svg" alt="Developer Portfolio" /></a>'
        )

    lines.extend(
        [
            "</p>",
            "",
            '<img src="assets/footer.svg" width="100%" alt="BUILD BREAK LEARN REPEAT" />',
            "",
            "</div>",
            "",
        ]
    )
    return "\n".join(lines)


def run(use_cache: bool = True, check_external: bool = True) -> None:
    profile_cfg = load_json(ROOT_DIR / "config" / "profile.json")
    projects_cfg = load_json(ROOT_DIR / "config" / "projects.json")

    gh_cfg = profile_cfg.get("github") or {}
    username = gh_cfg.get("username") or "Adithyenkandasamy"
    auto_cfg = profile_cfg.get("automation") or {}

    client = GitHubClient(
        api_base=gh_cfg.get("api_base", "https://api.github.com"),
        graphql_url=gh_cfg.get("graphql_url", "https://api.github.com/graphql"),
        cache_dir=ROOT_DIR / ".cache" / "github",
        cache_ttl_seconds=int(auto_cfg.get("cache_ttl_seconds", 900)),
        use_cache=use_cache,
    )

    print(f"[info] Fetching GitHub profile data for @{username} (token={'yes' if client.has_token else 'no'})")
    user = client.get_user(username)
    repos = client.get_all_public_repositories(username)
    raw_contrib = client.get_contributions_graphql(username)
    events = client.get_public_events(username, per_page=30)

    contrib_cfg = profile_cfg.get("contributions") or {}
    lang_cfg = profile_cfg.get("languages") or {}
    act_cfg = profile_cfg.get("activity") or {}

    contrib_data = collect_contributions(raw_contrib, max_weeks=int(contrib_cfg.get("weeks", 53)))
    stats_data = collect_statistics(user, repos, contrib_data)
    lang_data = collect_languages(
        client,
        repos,
        max_items=int(lang_cfg.get("max_items", 6)),
        include_forks=bool(lang_cfg.get("include_forks", False)),
        exclude_languages=list(lang_cfg.get("exclude_languages") or []),
    )
    project_data = collect_projects(
        client,
        list(projects_cfg.get("featured_projects") or []),
        repos,
    )
    activity_data = collect_activity(events, username=username, max_items=int(act_cfg.get("max_items", 7)))

    assets_dir = ROOT_DIR / "assets"
    write_svg(assets_dir / "hero.svg", render_hero(profile_cfg))
    write_svg(assets_dir / "profile.svg", render_profile(profile_cfg))
    write_svg(assets_dir / "stats.svg", render_stats(profile_cfg, stats_data))
    write_svg(assets_dir / "contributions.svg", render_contributions(profile_cfg, contrib_data))
    write_svg(assets_dir / "languages.svg", render_languages(profile_cfg, lang_data))
    write_svg(assets_dir / "projects.svg", render_projects(profile_cfg, project_data))
    write_svg(assets_dir / "activity.svg", render_activity(profile_cfg, activity_data))
    write_svg(assets_dir / "terminal.svg", render_terminal(profile_cfg))
    write_svg(assets_dir / "footer.svg", render_footer(profile_cfg))

    write_svg(
        assets_dir / "btn_github.svg",
        render_social_button(profile_cfg, "GITHUB", f"@{username}"),
    )
    write_svg(
        assets_dir / "btn_linkedin.svg",
        render_social_button(profile_cfg, "LINKEDIN", "in/adithyen-k"),
    )
    if (profile_cfg.get("links") or {}).get("portfolio_enabled"):
        write_svg(
            assets_dir / "btn_portfolio.svg",
            render_social_button(profile_cfg, "PORTFOLIO", "adithyen.dev"),
        )

    readme_text = build_readme(profile_cfg, project_data, ROOT_DIR, check_external=check_external)
    (ROOT_DIR / "README.md").write_text(readme_text, encoding="utf-8")
    print("[ok] Generated and validated all SVG assets and README.md")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate dynamic GitHub profile dashboard assets and README.md.")
    parser.add_argument("--no-cache", action="store_true", help="Bypass local API disk cache.")
    parser.add_argument(
        "--skip-external-checks",
        action="store_true",
        help="Skip probing optional third-party badge services.",
    )
    args = parser.parse_args()
    run(use_cache=not args.no_cache, check_external=not args.skip_external_checks)


if __name__ == "__main__":
    main()
