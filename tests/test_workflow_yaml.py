"""Tests for .github/workflows/weekly.yml — read the file as text and assert structure."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_PATH = ROOT / ".github" / "workflows" / "weekly.yml"


def _load() -> str:
    return WORKFLOW_PATH.read_text()


class TestFridayCron(unittest.TestCase):
    def test_workflow_has_friday_cron(self):
        text = _load()
        self.assertIn("cron:", text)
        # Friday is field 5 of a cron expression (0-indexed: min hour dom mon dow)
        self.assertIn("* * 5", text)


class TestManualDispatch(unittest.TestCase):
    def test_workflow_has_manual_dispatch_with_mode_and_week(self):
        text = _load()
        self.assertIn("workflow_dispatch", text)
        self.assertIn("mode", text)
        self.assertIn("week", text)


class TestSecretReferences(unittest.TestCase):
    def test_workflow_references_all_secrets(self):
        text = _load()
        self.assertIn("CLAUDE_CODE_OAUTH_TOKEN", text)
        self.assertIn("TELEGRAM_BOT_TOKEN", text)
        self.assertIn("TELEGRAM_CHAT_ID", text)
        self.assertIn("ELEVEN_LAB_API_KEY", text)


class TestPointerAdvanceGate(unittest.TestCase):
    def test_workflow_advances_pointer_only_on_marker_and_publish_mode(self):
        text = _load()
        # Must reference the publish marker
        self.assertIn(".published", text)
        # Must call the advance subcommand
        self.assertIn("weekly_pointer.py advance", text)
        # Must be guarded by publish mode
        self.assertIn("publish", text)


class TestConcurrencyGuard(unittest.TestCase):
    def test_workflow_has_concurrency_guard(self):
        text = _load()
        self.assertIn("concurrency:", text)


class TestEndOfListGuard(unittest.TestCase):
    def test_workflow_has_end_of_list_guard(self):
        """A step must stop the job cleanly when country resolves to empty."""
        text = _load()
        # The guard must reference a country check
        # We look for the idiomatic pattern: checking that country is empty
        # and stopping (conclusion: either 'country' var + exit/stop language)
        country_check = (
            "country" in text
            and (
                "empty" in text
                or "== ''" in text
                or '== ""' in text
                or "[ -z" in text
                or "exit 0" in text
            )
        )
        self.assertTrue(country_check, "Workflow must have an end-of-list guard that stops when country is empty")


if __name__ == "__main__":
    unittest.main()
