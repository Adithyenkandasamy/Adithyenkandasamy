"""Automated tests for incremental dataset diffing, README markers, ASCII box widths, and AI safety."""

from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from generator.github_client import GitHubClient
from generator.languages import collect_languages_dataset
from generator.logger import _redact
from generator.profile import compute_uptime, parse_contributions
from generator.store import replace_readme_marker, save_dataset_if_changed
from generator.weekly_ai import run_weekly_ai
from preview.validate import validate_ascii_boxes
from renderer.ascii_linux import BOX_INNER_WIDTH, ascii_box
from renderer.common import validate_svg
from renderer.neofetch_svg import render_neofetch_svg

ROOT_DIR = Path(__file__).resolve().parent.parent


class IncrementalArchitectureTests(unittest.TestCase):
    def test_ascii_box_has_uniform_width(self) -> None:
        rendered = "```text\n" + ascii_box("test", ["short line", "another line that is long enough to wrap or pad cleanly"]) + "\n```"
        self.assertEqual(validate_ascii_boxes(rendered), 1)
        for line in rendered.splitlines()[1:-1]:
            self.assertEqual(len(line), BOX_INNER_WIDTH + 2)

    def test_neofetch_svg_renders_real_uptime_and_loc(self) -> None:
        from datetime import datetime, timezone
        self.assertEqual(compute_uptime("2024-07-06T10:47:02Z", datetime(2027, 1, 2, tzinfo=timezone.utc)), "2 years, 5 months, 27 days")
        cfg = json.loads((ROOT_DIR / "config" / "profile.json").read_text(encoding="utf-8"))
        pdata = {
            "username": "Adithyenkandasamy",
            "uptime": "2 years, 5 months, 27 days",
            "public_repos": 139,
            "contributed_repos": 16,
            "total_stars": 5,
            "total_commits": 1670,
            "followers": 32,
            "loc": {"available": True, "net_loc": 2238950, "additions": 2856935, "deletions": 617985},
            "synced_at": "2027-01-02 14:15 UTC",
        }
        svg_dark = render_neofetch_svg(cfg, pdata, ROOT_DIR / "data" / "avatar_ascii.txt", mode="dark")
        svg_light = render_neofetch_svg(cfg, pdata, ROOT_DIR / "data" / "avatar_ascii.txt", mode="light")
        validate_svg(svg_dark, "neofetch-dark.svg")
        validate_svg(svg_light, "neofetch-light.svg")
        self.assertIn("2,856,935++", svg_dark)
        self.assertIn("617,985--", svg_dark)

    def test_save_dataset_ignores_timestamp_only_change(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "profile.json"
            first = {"public_repos": 10, "followers": 5, "synced_at": "2027-01-01 00:00 UTC"}
            second = {"public_repos": 10, "followers": 5, "synced_at": "2027-01-01 06:00 UTC"}
            third = {"public_repos": 11, "followers": 5, "synced_at": "2027-01-01 12:00 UTC"}

            self.assertTrue(save_dataset_if_changed(path, first))
            self.assertFalse(save_dataset_if_changed(path, second))
            self.assertTrue(save_dataset_if_changed(path, third))

    def test_replace_readme_marker_preserves_surrounding_manual_text(self) -> None:
        original = (
            "# Manual Header\n\n"
            "Custom note.\n\n"
            "<!-- PROFILE:START -->\nold block\n<!-- PROFILE:END -->\n\n"
            "<!-- PROJECTS:START -->\nkeep projects intact\n<!-- PROJECTS:END -->\n"
        )
        updated, changed = replace_readme_marker(original, "PROFILE", "new block")
        self.assertTrue(changed)
        self.assertIn("# Manual Header", updated)
        self.assertIn("keep projects intact", updated)
        self.assertIn("new block", updated)

        updated2, changed2 = replace_readme_marker(updated, "PROFILE", "new block")
        self.assertFalse(changed2)
        self.assertEqual(updated, updated2)

    def test_weekly_ai_failure_preserves_previous_valid_report_and_recovery_clears_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            shutil.copytree(ROOT_DIR / "config", tmp_root / "config")
            (tmp_root / "data").mkdir(parents=True)

            prior_report = {
                "worked_on": "Previous valid report summary.",
                "repositories": ["RESQ"],
                "technologies": ["Python"],
                "important_activity": "3 commits pushed.",
                "ai_observation": "Steady backend progress.",
                "learning_direction": "Add unit tests.",
                "window_start": "2026-12-20",
                "window_end": "2026-12-27",
                "provider": "GROQ (llama-3.3-70b-versatile)",
                "generated_at": "2026-12-27 03:00 UTC",
            }
            (tmp_root / "data" / "weekly_summary.json").write_text(
                json.dumps(prior_report, indent=2), encoding="utf-8"
            )
            (tmp_root / "README.md").write_text(
                "<!-- WEEKLY_AI:START -->\nPrevious valid log\n<!-- WEEKLY_AI:END -->\n",
                encoding="utf-8",
            )

            with patch("generator.weekly_ai.GitHubClient.get_public_events", return_value=[]):
                with patch("generator.weekly_ai.GitHubClient.get_all_public_repositories", return_value=[]):
                    with patch.dict("os.environ", {"AI_PROVIDER": "groq", "GROQ_API_KEY": "gsk_dummy"}, clear=False):
                        with patch("generator.weekly_ai._call_groq", return_value=(None, "Groq HTTP 503")):
                            updated = run_weekly_ai(root_dir=tmp_root)

            self.assertFalse(updated)
            saved = json.loads((tmp_root / "data" / "weekly_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(saved["worked_on"], "Previous valid report summary.")
            self.assertIn("last_error", saved)

            recovered_payload = {
                "worked_on": "Previous valid report summary.",
                "repositories": ["RESQ"],
                "technologies": ["Python"],
                "important_activity": "3 commits pushed.",
                "ai_observation": "Steady backend progress.",
                "learning_direction": "Add unit tests.",
            }
            with patch("generator.weekly_ai.GitHubClient.get_public_events", return_value=[]):
                with patch("generator.weekly_ai.GitHubClient.get_all_public_repositories", return_value=[]):
                    with patch.dict("os.environ", {"AI_PROVIDER": "groq", "GROQ_API_KEY": "gsk_dummy"}, clear=False):
                        with patch("generator.weekly_ai._call_groq", return_value=(recovered_payload, None)):
                            updated_retry = run_weekly_ai(root_dir=tmp_root)

            self.assertTrue(updated_retry)
            recovered = json.loads((tmp_root / "data" / "weekly_summary.json").read_text(encoding="utf-8"))
            self.assertNotIn("last_error", recovered)

    def test_parse_contributions_streaks_and_fallback(self) -> None:
        empty = parse_contributions(None)
        self.assertFalse(empty["available"])
        self.assertIsNone(empty["current_streak"])

        raw = {
            "totalCommitContributions": 12,
            "totalPullRequestContributions": 2,
            "totalIssueContributions": 1,
            "contributionCalendar": {
                "totalContributions": 15,
                "weeks": [
                    {
                        "contributionDays": [
                            {"date": "2026-12-28", "contributionCount": 2, "contributionLevel": "FIRST_QUARTILE"},
                            {"date": "2026-12-29", "contributionCount": 4, "contributionLevel": "SECOND_QUARTILE"},
                            {"date": "2026-12-30", "contributionCount": 0, "contributionLevel": "NONE"},
                            {"date": "2026-12-31", "contributionCount": 5, "contributionLevel": "THIRD_QUARTILE"},
                            {"date": "2027-01-01", "contributionCount": 4, "contributionLevel": "SECOND_QUARTILE"},
                            {"date": "2027-01-02", "contributionCount": 0, "contributionLevel": "NONE"},
                        ]
                    }
                ],
            },
        }
        parsed = parse_contributions(raw)
        self.assertTrue(parsed["available"])
        self.assertEqual(parsed["active_days"], 4)
        self.assertEqual(parsed["current_streak"], 2)
        self.assertEqual(parsed["longest_streak"], 2)

    def test_languages_aggregation_excludes_forks_and_computes_percentages(self) -> None:
        client = MagicMock()
        repos = [
            {"is_fork": False, "languages": {"Python": 750, "HTML": 250}},
            {"is_fork": True, "languages": {"Rust": 9999}},
        ]
        res = collect_languages_dataset(client, repos, max_items=6, include_forks=False)
        self.assertTrue(res["available"])
        self.assertEqual(res["total_bytes"], 1000)
        self.assertEqual(res["languages"][0]["name"], "Python")
        self.assertEqual(res["languages"][0]["percent"], 75.0)
        self.assertEqual(len(res["languages"]), 2)

    def test_github_client_handles_rate_limit_and_secret_redaction(self) -> None:
        client = GitHubClient(use_cache=False, max_retries=0)
        mock_resp = MagicMock(status_code=403, ok=False, headers={"X-RateLimit-Remaining": "0"})
        with patch.object(client.session, "request", return_value=mock_resp):
            self.assertIsNone(client.get_user("Adithyenkandasamy"))
        self.assertEqual(_redact("token=gsk_abc12345678901234567890"), "token=[REDACTED]")


if __name__ == "__main__":
    unittest.main()
