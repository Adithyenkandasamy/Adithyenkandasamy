# Setup & Customization Guide

This repository powers a self-hosted, cyber-terminal GitHub profile dashboard (`README.md` + `assets/*.svg`) driven by live GitHub REST and GraphQL API data.

---

## 1. Create the GitHub Profile Repository

1. Create a public GitHub repository named **exactly** after your GitHub username (e.g. `Adithyenkandasamy/Adithyenkandasamy`).
2. Initialize or push this codebase to the `main` branch.
3. GitHub automatically renders `README.md` from that repository on your profile page.

---

## 2. Configure Your GitHub Username & Profile

Edit [`config/profile.json`](config/profile.json):

```json
{
  "github": {
    "username": "Adithyenkandasamy"
  },
  "developer": {
    "name": "Adithyen K",
    "handle": "Adithyenkandasamy",
    "title": "SOFTWARE DEVELOPER",
    "subtitle": "BACKEND ENGINEER | FULL STACK DEVELOPER"
  },
  "links": {
    "github": "https://github.com/Adithyenkandasamy",
    "linkedin": "https://www.linkedin.com/in/adithyen-k/",
    "portfolio": "https://your-portfolio-url.com",
    "portfolio_enabled": true
  }
}
```

Set `"portfolio_enabled": true` once your live portfolio URL is ready.

---

## 3. Configure Featured Projects

Edit [`config/projects.json`](config/projects.json):

- Set `"repo": "owner/repo-name"` for public repositories so the generator fetches live stars, forks, primary language, last push date, and URL.
- Leave `"repo": null` (and optionally set `"url"`) for projects that are private or not yet published on GitHub.

---

## 4. How GitHub API Authentication Works

- **Public REST data** (user profile, public repositories, public events) works without a token, subject to GitHub's 60 requests/hour unauthenticated limit.
- **GraphQL data** (the 53-week contribution calendar, annual commit/PR/issue counts, and bulk repository language byte counts) **requires** a GitHub token.
- The client automatically checks:
  1. `GITHUB_TOKEN` environment variable
  2. `GH_TOKEN` environment variable
  3. Authenticated `gh` CLI token (`gh auth token`) for local development

---

## 5. Run the Generator Locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Optional: export a token for full GraphQL contribution calendar access
export GITHUB_TOKEN="$(gh auth token)"

# Generate all SVGs and README.md
python3 -m generator.main

# Force fresh API requests (bypass .cache/github)
python3 -m generator.main --no-cache
```

### Preview Locally

Serve the repository and open `preview/index.html`:

```bash
python3 -m http.server 8080
# Open http://localhost:8080/preview/index.html
```

Use the **Desktop (920px)** / **Mobile (390px)** buttons to verify layout responsiveness.

---

## 6. Configure GitHub Actions

The workflow lives at [`.github/workflows/update-profile.yml`](.github/workflows/update-profile.yml).

1. Go to your repository on GitHub: **Settings → Actions → General**.
2. Under **Workflow permissions**, select **Read and write permissions** (the workflow also declares `permissions: contents: write`).
3. Ensure Actions are enabled on the repository.
4. No manual Personal Access Token is required for public profile stats—GitHub Actions provides `secrets.GITHUB_TOKEN` automatically. (Note: if you later want private contributions included in the count, configure a fine-grained PAT secret with `read:user` and reference it instead.)

---

## 7. Scheduled Updates & Manual Runs

The workflow runs automatically:
- **Every 6 hours** (`0 */6 * * *`) for live statistics, languages, projects, and activity.
- **Daily at 00:00 UTC** (`0 0 * * *`) for contribution calendar and optional contribution snake refreshes.
- **On push to `main`** when `config/**`, `generator/**`, `renderer/**`, or the workflow file changes.
- **Manually** from **Actions → Update Dynamic GitHub Profile Dashboard → Run workflow**.

Automated commits include `[skip ci]` and do not modify generator/config paths, preventing infinite workflow loops.

---

## 8. Customize the Theme

Update `"theme"` in [`config/profile.json`](config/profile.json):
- `"colors"`: adjust `main_bg`, `secondary_bg`, `card_bg`, `primary_green`, `secondary_green`, `muted_green`, `primary_text`, `secondary_text`, and `border`.
- `"contribution_levels"`: customize levels `"0"` through `"4"` on the contribution matrix.
- `"contributions.animate"`: set `false` to disable SMIL pulse animations.

---

## 9. Troubleshooting API Failures

- **Contribution matrix shows `CONTRIBUTION CALENDAR UNAVAILABLE`**: Set `GITHUB_TOKEN` or run `gh auth login` locally; verify GraphQL access is enabled.
- **Rate limit warnings (`403` / `429`)**: Pass a `GITHUB_TOKEN` (raises limit to 5,000 req/hr) or allow `.cache/github` to serve cached responses during local iteration.
- **Optional third-party badges missing**: `profile_views` and `trophy` are probed before insertion so unavailable services never leave broken images in `README.md`.
- **Invalid XML errors**: Every SVG passes `xml.etree.ElementTree.fromstring` validation before being written to `assets/`.
