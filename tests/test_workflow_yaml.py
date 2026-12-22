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
        """Post-resolve steps must be gated on a non-empty resolved country.

        A bare `exit 0` in a run: block only ends THAT step, so the guard must be
        expressed as a step-level `if:` on the resolve step's country output.
        When country is empty the agent/advance steps are skipped and the job
        ends successfully with no publish.
        """
        text = _load()
        self.assertIn("steps.resolve.outputs.country != ''", text,
                      "Post-resolve steps must be gated with `if: steps.resolve.outputs.country != ''`")
        # The guard must gate BOTH the agent run and the pointer advance.
        self.assertGreaterEqual(
            text.count("steps.resolve.outputs.country != ''"), 2,
            "Both the agent-run step and the advance step must be gated on country != ''",
        )


class TestOverrideDoesNotBypassGuard(unittest.TestCase):
    def test_override_week_resolved_through_resolver(self):
        """A manual week override must be resolved through weekly_pointer.py, not a blind
        sentinel, so an out-of-range override yields an empty country and clean-stops."""
        text = _load()
        self.assertNotIn('COUNTRY="override"', text, "Override must not set a blind sentinel country")
        self.assertIn("WEEK_OVERRIDE", text)
        self.assertIn("--pointer", text)


class TestAdvanceNotOnOverride(unittest.TestCase):
    def test_advance_skipped_on_manual_week_override(self):
        """The cadence pointer must not advance when a manual week override was supplied."""
        text = _load()
        self.assertIn("github.event.inputs.week == ''", text,
                      "Advance step must be gated on the week input being empty (pointer-driven run)")

    def test_advance_schedule_path_is_explicit(self):
        """Scheduled runs must advance via an explicit event check, not null-coercion alone."""
        text = _load()
        self.assertIn("github.event_name == 'schedule' || github.event.inputs.week == ''", text,
                      "No-override clause must make the schedule path explicit")


class TestNoScriptInjection(unittest.TestCase):
    def test_attacker_influenceable_week_routed_through_env(self):
        """The week value (derived from the attacker-influenceable dispatch input) must be
        passed to the shell via env, never interpolated with ${{ }} into the run: body."""
        text = _load()
        self.assertIn("WEEK: ${{ steps.resolve.outputs.week }}", text,
                      "week must be bound to an env var, not inlined into the shell body")
        self.assertIn('bash scripts/run_weekly_agent.sh "$WEEK"', text,
                      "agent must be invoked with the shell var, not a ${{ }} expression")
        self.assertNotIn('run_weekly_agent.sh "${{ steps.resolve.outputs.week }}"', text,
                         "week must not be interpolated directly into the run: body")


if __name__ == "__main__":
    unittest.main()
