"""Weekly AI Developer Summary generator (runs weekly only; preserves valid prior output on failure)."""

from __future__ import annotations

import argparse
import json
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import requests

from generator.github_client import GitHubClient
from generator.logger import get_logger
from generator.store import load_dataset, replace_readme_marker, save_dataset_if_changed
from renderer.common import validate_svg
from renderer.editorial import render_weekly_ai_svg

ROOT_DIR = Path(__file__).resolve().parent.parent
log = get_logger("weekly_ai")


def _extract_json(text: str) -> dict[str, Any] | None:
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if len(lines) >= 3:
            text = "\n".join(lines[1:-1]).strip()
            if text.startswith("json"):
                text = text[4:].strip()
    try:
        obj = json.loads(text)
        return obj if isinstance(obj, dict) else None
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start != -1 and end > start:
            try:
                obj = json.loads(text[start : end + 1])
                return obj if isinstance(obj, dict) else None
            except json.JSONDecodeError:
                return None
        return None


def _collect_weekly_window(
    client: GitHubClient,
    username: str,
    window_days: int = 7,
) -> dict[str, Any]:
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=window_days)

    events = client.get_public_events(username, per_page=60)
    repos = client.get_all_public_repositories(username)

    weekly_events: list[dict[str, str]] = []
    contributed_repos: list[str] = []
    seen_repos: set[str] = set()

    for ev in events:
        ts_raw = ev.get("created_at") or ""
        try:
            dt = datetime.fromisoformat(ts_raw.replace("Z", "+00:00"))
        except ValueError:
            continue
        if dt < cutoff:
            continue
        repo_name = ((ev.get("repo") or {}).get("name")) or ""
        ev_type = (ev.get("type") or "Event").replace("Event", "")
        weekly_events.append({"type": ev_type, "repo": repo_name, "date": ts_raw[:10]})
        if repo_name and repo_name not in seen_repos:
            seen_repos.add(repo_name)
            contributed_repos.append(repo_name)

    updated_repos: list[dict[str, Any]] = []
    explored_tech: list[str] = []
    seen_tech: set[str] = set()

    for r in repos:
        ts_raw = r.get("pushed_at") or r.get("updated_at") or ""
        try:
            dt = datetime.fromisoformat(ts_raw.replace("Z", "+00:00"))
        except ValueError:
            continue
        if dt < cutoff:
            continue
        langs = list((r.get("languages") or {}).keys())
        if not langs and r.get("primary_language"):
            langs = [r["primary_language"]]
        for lang in langs:
            if lang not in seen_tech:
                seen_tech.add(lang)
                explored_tech.append(lang)
        updated_repos.append(
            {
                "name": r.get("name"),
                "description": r.get("description") or "",
                "languages": langs[:4],
                "pushed_at": ts_raw[:10],
            }
        )

    return {
        "window_start": cutoff.strftime("%Y-%m-%d"),
        "window_end": now.strftime("%Y-%m-%d"),
        "event_count": len(weekly_events),
        "weekly_events": weekly_events[:25],
        "contributed_repos": contributed_repos[:10],
        "updated_repos": updated_repos[:10],
        "technologies_explored": explored_tech[:8],
    }


def _call_groq(api_key: str, model: str, prompt: str) -> tuple[dict[str, Any] | None, str | None]:
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {
        "model": model,
        "temperature": 0.2,
        "max_tokens": 550,
        "response_format": {"type": "json_object"},
        "messages": [
            {
                "role": "system",
                "content": (
                    "You write concise, factual weekly engineering reports in JSON. "
                    "Never invent repositories, skills, or achievements. "
                    "If weekly activity is sparse or empty, explicitly say so."
                ),
            },
            {"role": "user", "content": prompt},
        ],
    }
    last_err = None
    for attempt in range(3):
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=20)
            if resp.status_code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(1.5 * (attempt + 1))
                continue
            if not resp.ok:
                return None, f"Groq HTTP {resp.status_code}"
            content = resp.json()["choices"][0]["message"]["content"]
            parsed = _extract_json(content)
            if parsed is None:
                return None, "Groq returned invalid JSON"
            return parsed, None
        except (requests.RequestException, KeyError, IndexError, ValueError) as exc:
            last_err = str(exc)
            if attempt < 2:
                time.sleep(1.5 * (attempt + 1))
    return None, last_err or "Groq request failed"


def _call_gemini(api_key: str, model: str, prompt: str) -> tuple[dict[str, Any] | None, str | None]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    headers = {"Content-Type": "application/json", "x-goog-api-key": api_key}
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 550,
            "responseMimeType": "application/json",
        },
    }
    last_err = None
    for attempt in range(3):
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=20)
            if resp.status_code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(1.5 * (attempt + 1))
                continue
            if not resp.ok:
                return None, f"Gemini HTTP {resp.status_code}"
            content = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
            parsed = _extract_json(content)
            if parsed is None:
                return None, "Gemini returned invalid JSON"
            return parsed, None
        except (requests.RequestException, KeyError, IndexError, ValueError) as exc:
            last_err = str(exc)
            if attempt < 2:
                time.sleep(1.5 * (attempt + 1))
    return None, last_err or "Gemini request failed"


def _validate_report(raw: dict[str, Any] | None) -> dict[str, Any] | None:
    if not raw:
        return None
    required_str = ("worked_on", "important_activity", "ai_observation", "learning_direction")
    for key in required_str:
        val = raw.get(key)
        if not isinstance(val, str) or not val.strip():
            return None
    repos = raw.get("repositories")
    techs = raw.get("technologies")
    if not isinstance(repos, list) or not isinstance(techs, list):
        return None
    return {
        "worked_on": raw["worked_on"].strip(),
        "repositories": [str(r).strip() for r in repos if str(r).strip()][:5],
        "technologies": [str(t).strip() for t in techs if str(t).strip()][:6],
        "important_activity": raw["important_activity"].strip(),
        "ai_observation": raw["ai_observation"].strip(),
        "learning_direction": raw["learning_direction"].strip(),
    }


def _deterministic_weekly_report(window: dict[str, Any]) -> dict[str, Any]:
    repos = [r["name"] for r in window["updated_repos"] if r.get("name")]
    if not repos:
        repos = [r.split("/")[-1] for r in window["contributed_repos"]]
    techs = window["technologies_explored"]

    if window["event_count"] == 0 and not window["updated_repos"]:
        return {
            "worked_on": f"No public GitHub commits or events recorded between {window['window_start']} and {window['window_end']}.",
            "repositories": [],
            "technologies": [],
            "important_activity": "Insufficient recent public activity in the past 7 days.",
            "ai_observation": "Repository activity was quiet publicly (work may be local or private).",
            "learning_direction": "Ship a small documented milestone or PR on an active repository next week.",
        }

    repo_list_txt = ", ".join(repos[:4]) if repos else "public repositories"
    tech_txt = ", ".join(techs[:4]) if techs else "configured repository languages"
    return {
        "worked_on": f"Active development across {len(window['updated_repos'])} public repositories ({repo_list_txt}).",
        "repositories": repos[:5],
        "technologies": techs[:6],
        "important_activity": f"Logged {window['event_count']} public GitHub events between {window['window_start']} and {window['window_end']}.",
        "ai_observation": f"Recent engineering focus centered on {tech_txt}.",
        "learning_direction": "Add concise repository descriptions and automated tests to this week's active builds.",
    }


def _format_weekly_markdown(report: dict[str, Any]) -> str:
    repos_md = ", ".join(f"`{r}`" for r in report.get("repositories") or []) or "_None recorded this week_"
    tech_md = ", ".join(f"`{t}`" for t in report.get("technologies") or []) or "_None detected this week_"
    return "\n".join(
        [
            '<div align="center">',
            '  <img src="assets/visualizations/weekly-ai.svg" width="100%" alt="Weekly AI Developer Report" />',
            "</div>",
            "",
            f"- **What I worked on:** {report['worked_on']}",
            f"- **Repositories:** {repos_md}",
            f"- **Technologies explored:** {tech_md}",
            f"- **Important activity:** {report['important_activity']}",
            f"- **AI observation:** {report['ai_observation']}",
            f"- **Next direction:** {report['learning_direction']}",
            f"- <sub>Report window: `{report['window_start']}` → `{report['window_end']}` · Provider: `{report['provider']}` · Generated: `{report['generated_at']}`</sub>",
        ]
    )


def run_weekly_ai(root_dir: Path = ROOT_DIR) -> bool:
    """Generate weekly AI report incrementally; preserves prior valid data on AI failure."""
    profile_cfg = json.loads((root_dir / "config" / "profile.json").read_text(encoding="utf-8"))
    gh_cfg = profile_cfg.get("github") or {}
    ai_cfg = profile_cfg.get("ai") or {}
    act_cfg = profile_cfg.get("activity") or {}

    username = gh_cfg.get("username") or "Adithyenkandasamy"
    client = GitHubClient(
        api_base=gh_cfg.get("api_base", "https://api.github.com"),
        graphql_url=gh_cfg.get("graphql_url", "https://api.github.com/graphql"),
        cache_dir=root_dir / ".cache" / "github",
        cache_ttl_seconds=int((profile_cfg.get("automation") or {}).get("cache_ttl_seconds", 900)),
        use_cache=True,
    )

    data_path = root_dir / "data" / "weekly_summary.json"
    previous = load_dataset(data_path)
    window = _collect_weekly_window(client, username, window_days=int(act_cfg.get("weekly_window_days", 7)))

    provider = (os.environ.get("AI_PROVIDER") or ai_cfg.get("provider") or "auto").strip().lower()
    groq_key = os.environ.get("GROQ_API_KEY", "").strip()
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    groq_model = os.environ.get("GROQ_MODEL") or ai_cfg.get("groq_model") or "llama-3.3-70b-versatile"
    gemini_model = os.environ.get("GEMINI_MODEL") or ai_cfg.get("gemini_model") or "gemini-2.5-flash"

    chosen = None
    if provider == "groq" and groq_key:
        chosen = "groq"
    elif provider == "gemini" and gemini_key:
        chosen = "gemini"
    elif provider == "auto":
        if groq_key:
            chosen = "groq"
        elif gemini_key:
            chosen = "gemini"

    validated: dict[str, Any] | None = None
    used_provider = "DETERMINISTIC FALLBACK"
    error_msg: str | None = None

    if chosen is not None:
        prompt = (
            "Generate a factual weekly developer report JSON from ONLY the 7-day GitHub data below.\n"
            "Return exact keys:\n"
            '- "worked_on": string (<140 chars)\n'
            '- "repositories": array of exact repo names worked on\n'
            '- "technologies": array of exact technologies explored\n'
            '- "important_activity": string (<140 chars)\n'
            '- "ai_observation": string (<140 chars)\n'
            '- "learning_direction": string (<130 chars)\n'
            "If activity is empty or sparse, state that clearly instead of inventing achievements.\n\n"
            f"Weekly Data:\n{json.dumps(window)}"
        )
        if chosen == "groq":
            raw, error_msg = _call_groq(groq_key, groq_model, prompt)
            used_provider = f"GROQ ({groq_model})"
        else:
            raw, error_msg = _call_gemini(gemini_key, gemini_model, prompt)
            used_provider = f"GEMINI ({gemini_model})"

        validated = _validate_report(raw)
        if validated is None:
            error_msg = error_msg or "AI response failed schema validation"
            log.warning("Weekly AI generation failed", extra={"fields": {"provider": used_provider, "error": error_msg}})
            if previous and previous.get("worked_on"):
                # Strictly keep previous valid report & record failure metadata
                previous_copy = dict(previous)
                previous_copy["last_error"] = {
                    "message": error_msg,
                    "failed_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
                }
                data_path.write_text(json.dumps(previous_copy, indent=2) + "\n", encoding="utf-8")
                log.info("Preserved previous valid weekly_summary.json without overwriting content")
                return False
            # No prior valid report exists yet -> fall back cleanly
            validated = _deterministic_weekly_report(window)
            used_provider = "DETERMINISTIC FALLBACK"
    else:
        validated = _deterministic_weekly_report(window)

    payload = {
        **validated,
        "window_start": window["window_start"],
        "window_end": window["window_end"],
        "provider": used_provider,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }

    had_prior_error = bool(previous and "last_error" in previous)
    changed = save_dataset_if_changed(
        data_path,
        payload,
        ignore_keys=("generated_at", "last_error"),
        force=had_prior_error,
    )
    svg_path = root_dir / "assets" / "visualizations" / "weekly-ai.svg"
    if changed or not svg_path.exists():
        svg_text = render_weekly_ai_svg(
            profile_cfg,
            payload,
            stickers_dir=root_dir / "assets" / "stickers",
        )
        validate_svg(svg_text, label="weekly-ai.svg")
        svg_path.parent.mkdir(parents=True, exist_ok=True)
        svg_path.write_text(svg_text + "\n", encoding="utf-8")

        readme_path = root_dir / "README.md"
        if readme_path.exists():
            cur = readme_path.read_text(encoding="utf-8")
            updated, rm_changed = replace_readme_marker(
                cur,
                "WEEKLY_AI",
                _format_weekly_markdown(payload),
            )
            if rm_changed:
                readme_path.write_text(updated, encoding="utf-8")
        log.info("Updated weekly AI report", extra={"fields": {"provider": used_provider}})
        return True

    log.info("Weekly AI report unchanged; skipped regeneration")
    return False


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate weekly AI developer report.")
    parser.parse_args()
    run_weekly_ai(ROOT_DIR)


if __name__ == "__main__":
    main()
