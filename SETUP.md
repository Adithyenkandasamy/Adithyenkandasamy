# ADITHYEN® — The Digital Playground (Setup & Architecture Guide)

This repository turns your GitHub profile into an editorial extension of [adhii-webpage.vercel.app](https://adhii-webpage.vercel.app), combining warm paper cards, custom anime-inspired stickers, looping studio animations, incremental GitHub data syncs, and a once-weekly AI developer dispatch.

---

## 1. Architecture Overview

### Incremental Data Store (`data/`)
Every dataset is stored independently and compared by content hash (ignoring volatile `synced_at` timestamps):
- `data/profile.json` — user profile, repos, stars, forks, followers, 53-week contribution calendar
- `data/repositories.json` — featured builds & recently updated repositories
- `data/languages.json` — byte-accurate language distribution
- `data/activity.json` — recent public GitHub events
- `data/weekly_summary.json` — weekly AI developer report

Only changed datasets trigger regeneration of their corresponding SVG in `assets/visualizations/` and marker replacement inside `README.md` (`<!-- PROFILE:START -->`, `<!-- LANGUAGES:START -->`, `<!-- CONTRIBUTIONS:START -->`, `<!-- PROJECTS:START -->`, `<!-- WEEKLY_AI:START -->`, `<!-- ACTIVITY:START -->`). Manual text outside markers is always preserved.

---

## 2. Two Independent Workflows

1. **GitHub Data Sync** ([`.github/workflows/github-data-sync.yml`](.github/workflows/github-data-sync.yml))
   - Runs every 6 hours, on `repository_dispatch` (`github-data-sync`), manual dispatch, or generator/config pushes.
   - Updates `profile`, `repositories`, `languages`, and `activity` **without** invoking AI.
2. **Weekly AI Report** ([`.github/workflows/weekly-ai-report.yml`](.github/workflows/weekly-ai-report.yml))
   - Runs once per week (Mondays 03:00 UTC), on `repository_dispatch` (`weekly-ai-report`), or manual dispatch.
   - Summarizes the last 7 days of real commits and repository updates via Groq or Gemini (`GROQ_API_KEY` / `GEMINI_API_KEY`).
   - If the AI provider fails, preserves the prior valid `data/weekly_summary.json` and logs failure metadata without overwriting valid README content.

---

## 3. Running Locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# GitHub token (for GraphQL contribution calendar & bulk language stats)
export GITHUB_TOKEN="$(gh auth token)"

# 1. Incremental GitHub Data Sync
python3 -m generator.sync_github

# 2. Weekly AI Summary (optional: set GROQ_API_KEY or GEMINI_API_KEY first)
python3 -m generator.weekly_ai

# 3. Validate datasets, stickers, GIFs, SVGs, markers, and secret hygiene
python3 preview/validate.py

# 4. Run automated tests
python3 -m unittest discover -s tests -v
```

### Local Visual Preview
```bash
python3 -m http.server 8080
# Open http://localhost:8080/preview/index.html
```

---

## 4. GitHub Repository Setup

1. **Settings → Actions → General → Workflow permissions**: Enable **Read and write permissions**.
2. **Settings → Secrets and variables → Actions**:
   - Add `GROQ_API_KEY` or `GEMINI_API_KEY` under **Repository secrets**.
   - Optionally set `AI_PROVIDER` (`auto`, `groq`, `gemini`, `none`) under **Repository variables**.
3. Run both workflows manually once from the **Actions** tab to verify live syncs on GitHub.
