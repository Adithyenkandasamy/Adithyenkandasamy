"""Automated tests for incremental dataset diffing, marker-only README patching, and AI failure safety."""

from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from generator.store import replace_readme_marker, save_dataset_if_changed
from generator.weekly_ai import run_weekly_ai

ROOT_DIR = Path(__file__).resolve().parent.parent


class IncrementalArchitectureTests(unittest.TestCase):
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
            "Custom editorial note.\n\n"
            "<!-- PROFILE:START -->\nold block\n<!-- PROFILE:END -->\n\n"
            "<!-- PROJECTS:START -->\nkeep projects intact\n<!-- PROJECTS:END -->\n"
        )
        updated, changed = replace_readme_marker(original, "PROFILE", "new block")
        self.assertTrue(changed)
        self.assertIn("# Manual Header", updated)
        self.assertIn("Custom editorial note.", updated)
        self.assertIn("keep projects intact", updated)
        self.assertIn("new block", updated)

        # No-op when marker already matches
        updated2, changed2 = replace_readme_marker(updated, "PROFILE", "new block")
        self.assertFalse(changed2)
        self.assertEqual(updated, updated2)

    def test_weekly_ai_failure_preserves_previous_valid_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            shutil.copytree(ROOT_DIR / "config", tmp_root / "config")
            (tmp_root / "data").mkdir(parents=True)
            (tmp_root / "assets" / "stickers").mkdir(parents=True)
            (tmp_root / "assets" / "visualizations").mkdir(parents=True)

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
                "<!-- WEEKLY_AI:START -->\nPrevious valid SVG\n<!-- WEEKLY_AI:END -->\n",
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
            self.assertIn("Groq HTTP 503", saved["last_error"]["message"])
            self.assertIn("Previous valid SVG", (tmp_root / "README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
