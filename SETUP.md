# ADITHYEN CYBER TERMINAL — Setup & Deployment Guide

This repository generates an AI-powered ASCII cyberpunk GitHub profile operating system (`README.md` + `assets/*.svg` + `assets/*.gif`) backed by live GitHub REST and GraphQL telemetry.

---

## 1. Create the GitHub Profile Repository

1. Create a public GitHub repository named **`Adithyenkandasamy/Adithyenkandasamy`** (matching your GitHub username).
2. Push this codebase to the `main` branch.
3. GitHub automatically displays `README.md` at the top of your profile.

---

## 2. Configuration (`config/profile.json` & `config/projects.json`)

- **Developer Identity, Theme & AI Settings**: Edit [`config/profile.json`](config/profile.json)
  - `github.username`: GitHub account to query
  - `developer.tech_stack`: Dynamic technology groups (`LANGUAGES`, `FRONTEND`, `BACKEND`, `DATABASE`, `CLOUD`, `DEVOPS`)
  - `ai.provider`: `auto`, `groq`, `gemini`, or `none`
  - `links.portfolio` / `links.portfolio_enabled`: Enable once your live portfolio URL is ready
- **Featured Projects**: Edit [`config/projects.json`](config/projects.json)
  - Set `"repo": "owner/name"` for public GitHub repositories to enrich them with live stars, forks, language, push timestamps, and URLs.
  - Leave `"repo": null` for private or unpublished projects without inventing URLs.

---

## 3. Environment Variables & AI Providers

Copy [`.env.example`](.env.example) to `.env` for local runs (never commit `.env`):

```bash
cp .env.example .env
```

- **`GITHUB_TOKEN`**: Required locally for the GraphQL 53-week contribution calendar and bulk language byte counts. Automatically supplied by GitHub Actions; locally falls back to `gh auth token` if `gh` is logged in.
- **`GROQ_API_KEY` / `GEMINI_API_KEY`**: Optional LLM provider keys used by [`generator/ai_insights.py`](generator/ai_insights.py).
  - `AI_PROVIDER=auto` selects Groq if `GROQ_API_KEY` is set, otherwise Gemini if `GEMINI_API_KEY` is set, otherwise **Deterministic Fallback** (zero external AI calls, purely factual GitHub telemetry summary).
  - Weekly insights are cached for 168 hours in `.cache/ai/weekly_insights.json` unless `--refresh-ai` or `AI_REFRESH=true` is set.

---

## 4. Run Locally & Validate

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Optional: export GitHub token from gh CLI
export GITHUB_TOKEN="$(gh auth token)"

# Generate all SVGs, animated GIFs, AI insights, and README.md
python3 -m generator.main

# Force fresh API calls & regenerate weekly AI insights
python3 -m generator.main --no-cache --refresh-ai

# Validate all SVGs, GIFs, README asset links, and secret hygiene
python3 preview/validate.py
```

### Local Visual Preview

```bash
python3 -m http.server 8080
# Open http://localhost:8080/preview/index.html
```

---

## 5. GitHub Actions Automation

The workflow at [`.github/workflows/update-profile.yml`](.github/workflows/update-profile.yml) runs:
- **Every 6 hours** (`0 */6 * * *`) — profile stats, languages, repository radar, activity, visuals
- **Daily (`0 0 * * *`)** — contribution heatmap & `assets/snake.gif`
- **Weekly (`0 2 * * 1`)** — refreshes AI insights (`--refresh-ai`)
- **Manually (`workflow_dispatch`)** — optional `refresh_ai` toggle
- **On push to `main`** when `config/**`, `generator/**`, `renderer/**`, `requirements.txt`, or the workflow changes

### Repository Secrets & Permissions

1. **Settings → Actions → General → Workflow permissions**: Enable **Read and write permissions**.
2. **(Optional) Settings → Secrets and variables → Actions**:
   - Add `GROQ_API_KEY` or `GEMINI_API_KEY` as Repository Secrets for LLM-generated weekly insights.
   - Optionally set `AI_PROVIDER` (`auto`, `groq`, `gemini`, `none`) as a Repository Variable.
   - If neither AI key is configured, the workflow cleanly uses the deterministic fallback without failing.

---

## 6. Real-Time vs. Scheduled vs. Decorative Elements

- **Scheduled Live Data (6h / Daily)**: Public repos, stars, forks, followers, language bytes, recent events, contribution calendar, `snake.gif` path, and `Last updated` UTC timestamps.
- **Weekly Scheduled Data**: AI developer insights & weekly summary (`ai-insights.svg`).
- **Decorative / Simulated Animations**: `boot.gif`, `ai-neural.gif`, and `terminal.svg` simulated commands (`[ SIMULATED // DECORATIVE ]`).

---

## 7. Troubleshooting

- **Missing Contribution Calendar / Snake shows `AWAITING GITHUB_TOKEN`**: Ensure `GITHUB_TOKEN` is exported locally (`gh auth token`) or Actions permissions are enabled.
- **AI panel shows `DETERMINISTIC FALLBACK`**: Either no `GROQ_API_KEY` / `GEMINI_API_KEY` is configured or the provider returned a transient error; the dashboard falls back safely without exposing keys or failing the build.
- **Validation failure**: Run `python3 preview/validate.py` to inspect exact XML, GIF frame count, broken link, or secret scan errors.
