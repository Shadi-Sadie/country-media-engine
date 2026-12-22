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


class TestSuccessfulPublish(unittest.TestCase):
    def test_successful_publish_writes_marker_and_exits_0(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            with patch("scripts.publish_week._publish_from_outputs", return_value=True) as mock_pub:
                exit_code = run(WEEK_IN_RANGE, no_audio=False, out_dir=out_dir)
            self.assertEqual(exit_code, 0)
            country = "Central African Republic"
            marker = publish_marker_path(out_dir, country)
            self.assertTrue(marker.exists(), f"Marker file should exist at {marker}")


class TestFailedPublish(unittest.TestCase):
    def test_failed_publish_writes_no_marker_and_exits_1(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            with patch("scripts.publish_week._publish_from_outputs", return_value=False) as mock_pub:
                exit_code = run(WEEK_IN_RANGE, no_audio=False, out_dir=out_dir)
            self.assertEqual(exit_code, 1)
            country = "Central African Republic"
            marker = publish_marker_path(out_dir, country)
            self.assertFalse(marker.exists(), f"Marker file should NOT exist at {marker}")


if __name__ == "__main__":
    unittest.main()
