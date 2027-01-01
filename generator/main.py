"""Orchestrate GitHub data collection, AI insights, SVG/GIF rendering, validation, and README assembly."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from generator.activity import collect_activity
from generator.ai_insights import generate_ai_insights
from generator.contributions import collect_contributions
from generator.github_client import GitHubClient
from generator.languages import collect_languages
from generator.profile import collect_profile_telemetry
from generator.repositories import collect_projects, collect_repository_radar
from renderer.activity import render_activity
from renderer.ai_panel import render_ai_insights
from renderer.analytics import render_analytics
from renderer.common import validate_svg
from renderer.contributions import render_contributions
from renderer.footer import render_footer
from renderer.gif_engine import render_ai_neural_gif, render_boot_gif, render_snake_gif
from renderer.hero import render_hero
from renderer.profile import render_profile
from renderer.projects import render_projects, render_repository_radar
from renderer.social import render_social_button
from renderer.system import render_system
from renderer.tech_stack import render_tech_stack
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
    telemetry: dict[str, Any],
    radar_repos: list[dict[str, Any]],
    projects: list[dict[str, Any]],
    ai_data: dict[str, Any],
) -> str:
    links = profile_cfg.get("links") or {}
    dev = profile_cfg.get("developer") or {}
    name = dev.get("name") or "Adithyen K"
    last_sync = telemetry.get("last_updated_utc") or "UTC"
    ai_mode = ai_data.get("mode") or "DETERMINISTIC FALLBACK"

    radar_links = " &nbsp;·&nbsp; ".join(
        f'<a href="{r["url"]}"><code>{r["name"]}</code></a>'
        for r in radar_repos
        if r.get("url")
    )
    proj_links = " &nbsp;·&nbsp; ".join(
        f'<a href="{p["url"]}"><code>{p["name"]}</code></a>'
        for p in projects
        if p.get("url")
    )

    lines: list[str] = [
        '<div align="center">',
        "",
        "<!-- 1. ASCII Hero Banner -->",
        f'<img src="assets/hero.svg" width="100%" alt="{name} — Cyber Terminal Hero" />',
        "",
        "<!-- 2. Animated Boot Sequence -->",
        '<img src="assets/boot.gif" width="100%" alt="Developer OS Boot Sequence" />',
        "",
        "<!-- 3. Live System Information -->",
        '<img src="assets/system.svg" width="100%" alt="System Information Panel" />',
        "",
        "<!-- 4. Developer Profile & Current Operations -->",
        '<img src="assets/profile.svg" width="100%" alt="Developer Profile and Current Operations" />',
        "",
        "<!-- 5. AI Intelligence Command Layer -->",
        '<img src="assets/ai-neural.gif" width="100%" alt="AI Neural &amp; Matrix Stream Animation" />',
        "",
        '<img src="assets/ai-insights.svg" width="100%" alt="AI Intelligence Engine Insights" />',
        "",
        "<!-- 6. Technology Matrix -->",
        '<img src="assets/tech-stack.svg" width="100%" alt="Technology Matrix" />',
        "",
        "<!-- 7. GitHub Analytics -->",
        '<img src="assets/analytics.svg" width="100%" alt="GitHub Analytics and Language Distribution" />',
        "",
        "<!-- 8. Contribution Matrix & Contribution Snake -->",
        '<img src="assets/contributions.svg" width="100%" alt="GitHub Contribution Matrix" />',
        "",
        '<img src="assets/snake.gif" width="100%" alt="Contribution Matrix Snake Animation" />',
        "",
        "<!-- 9. Repository Radar -->",
        '<img src="assets/repositories.svg" width="100%" alt="Live Repository Radar" />',
        "",
    ]
    if radar_links:
        lines.append(f"<p><strong>Radar Links:</strong> {radar_links}</p>")
        lines.append("")

    lines.extend(
        [
            "<!-- 10. Featured Projects Showcase -->",
            '<img src="assets/projects.svg" width="100%" alt="Featured Projects ASCII Cards" />',
            "",
        ]
    )
    if proj_links:
        lines.append(f"<p><strong>Featured Repositories:</strong> {proj_links}</p>")
        lines.append("")

    lines.extend(
        [
            "<!-- 11. Activity Timeline -->",
            '<img src="assets/activity.svg" width="100%" alt="Recent GitHub Activity Timeline" />',
            "",
            "<!-- 12. Terminal Console (Simulated) -->",
            '<img src="assets/terminal.svg" width="100%" alt="Simulated Developer Terminal Console" />',
            "",
            "<!-- 13. Social Connections -->",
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
            f'  &nbsp;\n  <a href="{links["portfolio"]}"><img src="assets/btn_portfolio.svg" alt="Portfolio" /></a>'
        )

    lines.extend(
        [
            "</p>",
            "",
            "<!-- 14. ASCII Footer -->",
            '<img src="assets/footer.svg" width="100%" alt="BUILD BREAK LEARN REPEAT — End of Transmission" />',
            "",
            f"<sub>Telemetry mode: scheduled GitHub Actions sync (6h stats / daily contributions / weekly AI insights · {ai_mode}) · Last updated: {last_sync} · Terminal &amp; boot sequences are decorative animations.</sub>",
            "",
            "</div>",
            "",
        ]
    )
    return "\n".join(lines)


def run(
    use_cache: bool = True,
    refresh_ai: bool = False,
    skip_gifs: bool = False,
) -> None:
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

    print(f"[info] Syncing GitHub telemetry for @{username} (token={'yes' if client.has_token else 'no'})")
    user = client.get_user(username)
    repos = client.get_all_public_repositories(username)
    raw_contrib = client.get_contributions_graphql(username)
    events = client.get_public_events(username, per_page=30)

    contrib_cfg = profile_cfg.get("contributions") or {}
    lang_cfg = profile_cfg.get("languages") or {}
    repo_cfg = profile_cfg.get("repositories") or {}
    act_cfg = profile_cfg.get("activity") or {}

    contrib_data = collect_contributions(raw_contrib, max_weeks=int(contrib_cfg.get("weeks", 53)))
    telemetry = collect_profile_telemetry(profile_cfg, user, repos, contrib_data)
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
        events=events,
    )
    radar_repos = collect_repository_radar(
        repos,
        project_data,
        limit=int(repo_cfg.get("radar_limit", 6)),
    )
    activity_data = collect_activity(events, username=username, max_items=int(act_cfg.get("max_items", 8)))
    ai_data = generate_ai_insights(
        profile_cfg,
        telemetry,
        lang_data,
        contrib_data,
        radar_repos,
        activity_data,
        cache_dir=ROOT_DIR / ".cache" / "ai",
        force_refresh=refresh_ai,
    )

    assets_dir = ROOT_DIR / "assets"
    write_svg(assets_dir / "hero.svg", render_hero(profile_cfg))
    write_svg(assets_dir / "system.svg", render_system(profile_cfg, telemetry))
    write_svg(assets_dir / "profile.svg", render_profile(profile_cfg))
    write_svg(assets_dir / "ai-insights.svg", render_ai_insights(profile_cfg, ai_data))
    write_svg(assets_dir / "tech-stack.svg", render_tech_stack(profile_cfg))
    write_svg(assets_dir / "analytics.svg", render_analytics(profile_cfg, telemetry, lang_data))
    write_svg(assets_dir / "contributions.svg", render_contributions(profile_cfg, contrib_data))
    write_svg(assets_dir / "repositories.svg", render_repository_radar(profile_cfg, radar_repos))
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
        render_social_button(
            profile_cfg,
            "LINKEDIN",
            "in/adithyen-k",
            accent=(profile_cfg.get("theme") or {}).get("colors", {}).get("cyan_accent"),
        ),
    )
    if (profile_cfg.get("links") or {}).get("portfolio_enabled"):
        write_svg(
            assets_dir / "btn_portfolio.svg",
            render_social_button(profile_cfg, "PORTFOLIO", "portfolio"),
        )

    if not skip_gifs:
        render_boot_gif(profile_cfg, assets_dir / "boot.gif")
        render_snake_gif(profile_cfg, contrib_data, assets_dir / "snake.gif")
        render_ai_neural_gif(profile_cfg, radar_repos, ai_data, assets_dir / "ai-neural.gif")

    readme_text = build_readme(profile_cfg, telemetry, radar_repos, project_data, ai_data)
    (ROOT_DIR / "README.md").write_text(readme_text, encoding="utf-8")
    print(f"[ok] Generated SVGs, GIFs, AI ({ai_data.get('mode')}), and README.md")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate ADITHYEN CYBER TERMINAL profile dashboard.")
    parser.add_argument("--no-cache", action="store_true", help="Bypass GitHub API disk cache.")
    parser.add_argument("--refresh-ai", action="store_true", help="Force refresh weekly AI insights.")
    parser.add_argument("--skip-gifs", action="store_true", help="Skip regenerating GIF assets.")
    args = parser.parse_args()
    run(
        use_cache=not args.no_cache,
        refresh_ai=args.refresh_ai,
        skip_gifs=args.skip_gifs,
    )


if __name__ == "__main__":
    main()
