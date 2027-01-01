# Adithyen K — Plain ASCII Linux GitHub Profile

A pure plain-ASCII Linux terminal GitHub profile (`README.md`) backed by incremental GitHub REST/GraphQL data syncs and a weekly AI developer log (`GROQ_API_KEY` or `GEMINI_API_KEY`, with automatic deterministic fallback).

---

## Commands

```bash
pip install -r requirements.txt

# Export GitHub token locally for GraphQL contribution/language byte telemetry
export GITHUB_TOKEN="$(gh auth token)"

# Incremental GitHub Data Sync (updates HERO, PROFILE, PROJECTS, ACTIVITY markers only when changed)
python3 -m generator.sync_github

# Weekly AI Dispatch (updates WEEKLY_AI marker; preserves previous valid output if AI fails)
python3 -m generator.weekly_ai

# Validate datasets, markers, ASCII box widths, and secret hygiene
python3 preview/validate.py

# Run unit tests
python3 -m unittest discover -s tests -v
```

---

## GitHub Actions Automation

1. **[`.github/workflows/github-data-sync.yml`](.github/workflows/github-data-sync.yml)** — Runs every 6 hours, on `repository_dispatch`, `workflow_dispatch`, and pushes to `config/`, `generator/`, or `renderer/`.
2. **[`.github/workflows/weekly-ai-report.yml`](.github/workflows/weekly-ai-report.yml)** — Runs weekly on Mondays at `03:00 UTC` (or manually via `workflow_dispatch`). Add `GROQ_API_KEY` or `GEMINI_API_KEY` in **Settings → Secrets and variables → Actions**.
