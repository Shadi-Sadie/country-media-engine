"""Tests for scripts/run_weekly_agent.sh — stdlib unittest only, via subprocess with DRY_RUN=1."""

import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "run_weekly_agent.sh"


def run_script(*args, env_extra=None):
    env = {**os.environ, "DRY_RUN": "1"}
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        [str(SCRIPT)] + list(args),
        env=env,
        capture_output=True,
        text=True,
    )


class TestPublishMode(unittest.TestCase):
    def test_publish_mode_command_mentions_week_and_publish_gate(self):
        result = run_script("33", "publish")
        self.assertEqual(result.returncode, 0)
        self.assertIn("33", result.stdout)
        self.assertIn("weekly_workflow.txt", result.stdout)
        self.assertIn("scripts/publish_week.py", result.stdout)


class TestPrepareMode(unittest.TestCase):
    def test_prepare_mode_command_has_no_publish(self):
        result = run_script("33", "prepare")
        self.assertEqual(result.returncode, 0)
        self.assertIn("weekly_workflow.txt", result.stdout)
        self.assertNotIn("publish_week.py", result.stdout)


class TestRejectsUnknownMode(unittest.TestCase):
    def test_rejects_unknown_mode(self):
        result = run_script("33", "bogus")
        self.assertNotEqual(result.returncode, 0)


class TestRejectsNonNumericWeek(unittest.TestCase):
    def test_rejects_nonnumeric_week(self):
        result = run_script("abc", "publish")
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
