"""Tests for scripts/publish_week.py — stdlib unittest only."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

# Add repo root to sys.path so imports resolve
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import scripts.publish_week as publish_week
from scripts.publish_week import publish_marker_path, run

WEEK_IN_RANGE = 33  # resolves to "Central African Republic"


class TestMarkerPath(unittest.TestCase):
    def test_marker_path_is_country_named(self):
        result = publish_marker_path(Path("outputs"), "Chad")
        self.assertEqual(result, Path("outputs/Chad.published"))


COUNTRY = "Central African Republic"


class TestSuccessfulPublish(unittest.TestCase):
    def test_successful_publish_writes_marker_and_exits_0(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            with patch("scripts.publish_week._publish_from_outputs", return_value=True) as mock_pub:
                exit_code = run(WEEK_IN_RANGE, no_audio=True, out_dir=out_dir)
            self.assertEqual(exit_code, 0)
            marker = publish_marker_path(out_dir, COUNTRY)
            self.assertTrue(marker.exists(), f"Marker file should exist at {marker}")
            # Guard against silent signature drift: verify the publish call args.
            mock_pub.assert_called_once_with(COUNTRY, WEEK_IN_RANGE, skip_audio=True)


class TestFailedPublish(unittest.TestCase):
    def test_failed_publish_writes_no_marker_and_exits_1(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            with patch("scripts.publish_week._publish_from_outputs", return_value=False) as mock_pub:
                exit_code = run(WEEK_IN_RANGE, no_audio=False, out_dir=out_dir)
            self.assertEqual(exit_code, 1)
            marker = publish_marker_path(out_dir, COUNTRY)
            self.assertFalse(marker.exists(), f"Marker file should NOT exist at {marker}")
            mock_pub.assert_called_once_with(COUNTRY, WEEK_IN_RANGE, skip_audio=False)


class TestStaleMarkerRemovedOnFailure(unittest.TestCase):
    def test_failed_publish_removes_preexisting_marker(self):
        """A prior success must not survive a new failure."""
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            marker = publish_marker_path(out_dir, COUNTRY)
            marker.write_text("ok\n")  # pre-existing marker from a prior success
            self.assertTrue(marker.exists())
            with patch("scripts.publish_week._publish_from_outputs", return_value=False):
                exit_code = run(WEEK_IN_RANGE, no_audio=False, out_dir=out_dir)
            self.assertEqual(exit_code, 1)
            self.assertFalse(
                marker.exists(),
                "Stale marker from a prior success must be removed when the new publish fails",
            )


if __name__ == "__main__":
    unittest.main()
