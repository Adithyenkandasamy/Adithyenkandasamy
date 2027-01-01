"""AI Intelligence Engine supporting Groq, Gemini, weekly caching, and factual deterministic fallback."""

from __future__ import annotations

import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests


def _extract_json_block(text: str) -> dict[str, Any] | None:
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if len(lines) >= 3:
            text = "\n".join(lines[1:-1]).strip()
            if text.startswith("json"):
                text = text[4:].strip()
    try:
        parsed = json.loads(text)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end > start:
            try:
                parsed = json.loads(text[start : end + 1])
                return parsed if isinstance(parsed, dict) else None
            except json.JSONDecodeError:
                return None
        return None


def _build_telemetry_context(
    telemetry: dict[str, Any],
    languages: dict[str, Any],
    contrib: dict[str, Any],
    radar_repos: list[dict[str, Any]],
    activity: dict[str, Any],
) -> dict[str, Any]:
    return {
        "username": telemetry.get("username"),
        "public_repos": telemetry.get("public_repos"),
        "followers": telemetry.get("followers"),
        "total_stars": telemetry.get("total_stars"),
        "active_repos_30d": telemetry.get("active_repos_30d"),
        "total_contributions_1y": contrib.get("total_contributions"),
        "current_streak_days": contrib.get("current_streak"),
        "longest_streak_days": contrib.get("longest_streak"),
        "top_languages": [
            {"name": l["name"], "percent": l["percent"]}
            for l in (languages.get("languages") or [])[:5]
        ],
        "recently_active_repos": [
            {
                "name": r["name"],
                "language": r["language"],
                "updated_at": r["updated_at"],
                "description": r["description"],
            }
            for r in radar_repos[:6]
        ],
        "recent_events": [
            {"kind": e["kind"], "label": e["label"], "date": e["date"]}
            for e in (activity.get("items") or [])[:6]
        ],
    }


def _call_groq(
    api_key: str,
    model: str,
    prompt: str,
    timeout: int = 20,
) -> dict[str, Any] | None:
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "temperature": 0.2,
        "max_tokens": 500,
        "response_format": {"type": "json_object"},
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a factual developer telemetry analyst. Return strict JSON only. "
                    "Never invent repositories, metrics, skills, or features not present in the input."
                ),
            },
            {"role": "user", "content": prompt},
        ],
    }
    for attempt in range(2):
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
            if resp.status_code in (429, 500, 502, 503, 504) and attempt == 0:
                time.sleep(1.2)
                continue
            if not resp.ok:
                print(f"[warn] Groq API HTTP {resp.status_code}")
                return None
            body = resp.json()
            content = body["choices"][0]["message"]["content"]
            return _extract_json_block(content)
        except (requests.RequestException, KeyError, IndexError, ValueError) as exc:
            print(f"[warn] Groq request error: {exc}")
            return None
    return None


def _call_gemini(
    api_key: str,
    model: str,
    prompt: str,
    timeout: int = 20,
) -> dict[str, Any] | None:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
    }
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 500,
            "responseMimeType": "application/json",
        },
    }
    for attempt in range(2):
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
            if resp.status_code in (429, 500, 502, 503, 504) and attempt == 0:
                time.sleep(1.2)
                continue
            if not resp.ok:
                print(f"[warn] Gemini API HTTP {resp.status_code}")
                return None
            body = resp.json()
            content = body["candidates"][0]["content"]["parts"][0]["text"]
            return _extract_json_block(content)
        except (requests.RequestException, KeyError, IndexError, ValueError) as exc:
            print(f"[warn] Gemini request error: {exc}")
            return None
    return None


def _deterministic_fallback(
    telemetry: dict[str, Any],
    languages: dict[str, Any],
    contrib: dict[str, Any],
    radar_repos: list[dict[str, Any]],
    activity: dict[str, Any],
) -> dict[str, Any]:
    langs = languages.get("languages") or []
    top_lang_summary = (
        ", ".join(f"{l['name']} ({l['percent']}%)" for l in langs[:3])
        if langs
        else "language distribution pending"
    )
    active_30d = telemetry.get("active_repos_30d")
    pub_repos = telemetry.get("public_repos") or 0

    insights = [
        f"Codebase weight centers on {top_lang_summary}.",
    ]
    if active_30d is not None:
        insights.append(
            f"{active_30d} of {pub_repos} public repositories received pushes in the last 30 days."
        )
    if contrib.get("available"):
        insights.append(
            f"Logged {contrib.get('total_contributions')} contributions across {contrib.get('active_days')} active days (peak streak: {contrib.get('longest_streak')}d)."
        )
    else:
        insights.append(
            f"Profile tracks {pub_repos} public repositories and {telemetry.get('followers') or 0} followers."
        )

    recent_names = [r["name"] for r in radar_repos[:4]]
    ev_items = activity.get("items") or []
    if recent_names:
        weekly_summary = (
            f"Recent public activity targets {', '.join(recent_names[:3])}"
            + (f" with {len(ev_items)} logged public events." if ev_items else ".")
        )
    else:
        weekly_summary = "Public repository telemetry synced; awaiting next push cycle."

    missing_desc_count = sum(
        1 for r in radar_repos if r.get("description", "").startswith("Public repository")
    )
    next_areas: list[str] = []
    if missing_desc_count > 0:
        next_areas.append(
            f"Add concise descriptions & architecture notes to {missing_desc_count} active radar repos."
        )
    if langs:
        next_areas.append(
            f"Deepen automated test coverage & CI checks across {langs[0]['name']} services."
        )
    next_areas.append("Publish open-source PRs and system-design benchmarks on featured stacks.")

    return {
        "mode": "DETERMINISTIC FALLBACK",
        "model": "local-telemetry-analyzer",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "developer_insights": insights[:3],
        "weekly_summary": weekly_summary,
        "recently_active_repos": recent_names[:4],
        "recommended_next_areas": next_areas[:3],
    }


def _validate_ai_payload(raw: dict[str, Any] | None) -> dict[str, Any] | None:
    if not raw:
        return None
    insights = raw.get("developer_insights")
    weekly = raw.get("weekly_summary")
    active = raw.get("recently_active_repos")
    recs = raw.get("recommended_next_areas")
    if (
        not isinstance(insights, list)
        or not isinstance(weekly, str)
        or not isinstance(active, list)
        or not isinstance(recs, list)
    ):
        return None
    clean_insights = [str(x).strip() for x in insights if str(x).strip()][:3]
    clean_active = [str(x).strip() for x in active if str(x).strip()][:4]
    clean_recs = [str(x).strip() for x in recs if str(x).strip()][:3]
    if not clean_insights or not weekly.strip() or not clean_recs:
        return None
    return {
        "developer_insights": clean_insights,
        "weekly_summary": weekly.strip(),
        "recently_active_repos": clean_active,
        "recommended_next_areas": clean_recs,
    }


def generate_ai_insights(
    profile_cfg: dict[str, Any],
    telemetry: dict[str, Any],
    languages: dict[str, Any],
    contrib: dict[str, Any],
    radar_repos: list[dict[str, Any]],
    activity: dict[str, Any],
    cache_dir: str | Path = ".cache/ai",
    force_refresh: bool = False,
) -> dict[str, Any]:
    """Generate weekly factual developer insights via Groq/Gemini or deterministic fallback."""
    ai_cfg = profile_cfg.get("ai") or {}
    provider = (os.environ.get("AI_PROVIDER") or ai_cfg.get("provider") or "auto").strip().lower()
    groq_key = os.environ.get("GROQ_API_KEY", "").strip()
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    groq_model = os.environ.get("GROQ_MODEL") or ai_cfg.get("groq_model") or "llama-3.3-70b-versatile"
    gemini_model = os.environ.get("GEMINI_MODEL") or ai_cfg.get("gemini_model") or "gemini-2.5-flash"
    ttl_seconds = int(ai_cfg.get("weekly_cache_ttl_hours", 168)) * 3600
    env_refresh = os.environ.get("AI_REFRESH", "").strip().lower() in ("1", "true", "yes")
    should_refresh = force_refresh or env_refresh

    cache_path = Path(cache_dir) / "weekly_insights.json"
    if not should_refresh and cache_path.exists():
        try:
            cached = json.loads(cache_path.read_text(encoding="utf-8"))
            if time.time() - cached.get("cached_at", 0) <= ttl_seconds and cached.get("data"):
                return cached["data"]
        except (OSError, json.JSONDecodeError):
            pass

    selected_provider: str | None = None
    if provider == "none":
        selected_provider = None
    elif provider == "groq" and groq_key:
        selected_provider = "groq"
    elif provider == "gemini" and gemini_key:
        selected_provider = "gemini"
    elif provider == "auto":
        if groq_key:
            selected_provider = "groq"
        elif gemini_key:
            selected_provider = "gemini"

    if selected_provider is None:
        return _deterministic_fallback(telemetry, languages, contrib, radar_repos, activity)

    context = _build_telemetry_context(telemetry, languages, contrib, radar_repos, activity)
    prompt = (
        "Analyze ONLY the verified GitHub telemetry JSON below and return a JSON object with keys:\n"
        '- "developer_insights": array of 3 short factual sentences (<110 chars each)\n'
        '- "weekly_summary": single concise sentence (<140 chars) summarizing recent activity\n'
        '- "recently_active_repos": array of up to 4 exact repository names from the input\n'
        '- "recommended_next_areas": array of 3 concise actionable next steps (<100 chars each)\n\n'
        f"Telemetry:\n{json.dumps(context)}"
    )

    raw_resp: dict[str, Any] | None = None
    used_model = ""
    if selected_provider == "groq":
        used_model = groq_model
        raw_resp = _call_groq(groq_key, groq_model, prompt)
    elif selected_provider == "gemini":
        used_model = gemini_model
        raw_resp = _call_gemini(gemini_key, gemini_model, prompt)

    validated = _validate_ai_payload(raw_resp)
    if not validated:
        return _deterministic_fallback(telemetry, languages, contrib, radar_repos, activity)

    result = {
        "mode": f"AI // {selected_provider.upper()}",
        "model": used_model,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        **validated,
    }
    try:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(
            json.dumps({"cached_at": time.time(), "data": result}),
            encoding="utf-8",
        )
    except OSError:
        pass
    return result
