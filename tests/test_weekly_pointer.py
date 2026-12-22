"""Tests for scripts/weekly_pointer.py — stdlib unittest only."""

import sys
import tempfile
import unittest
from pathlib import Path

# Add repo root to sys.path so imports resolve
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import scripts.weekly_pointer as weekly_pointer
from scripts.weekly_pointer import read_week, resolve_week, advance_week


class TestReadWeek(unittest.TestCase):
    def test_read_week_parses_integer(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("33")
            tmp = Path(f.name)
        try:
            self.assertEqual(read_week(tmp), 33)
        finally:
            tmp.unlink(missing_ok=True)

    def test_read_week_rejects_garbage(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("abc")
            tmp = Path(f.name)
        try:
            with self.assertRaises(ValueError):
                read_week(tmp)
        finally:
            tmp.unlink(missing_ok=True)

    def test_read_week_rejects_empty(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("")
            tmp = Path(f.name)
        try:
            with self.assertRaises(ValueError):
                read_week(tmp)
        finally:
            tmp.unlink(missing_ok=True)


class TestResolveWeek(unittest.TestCase):
    def test_resolve_week_33_is_central_african_republic(self):
        entry = resolve_week(33)
        self.assertIsNotNone(entry)
        self.assertEqual(entry.country_name, "Central African Republic")

    def test_resolve_out_of_range_returns_none(self):
        result = resolve_week(9999)
        self.assertIsNone(result)


class TestAdvanceWeek(unittest.TestCase):
    def test_advance_week_increments_file(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("33")
            tmp = Path(f.name)
        try:
            result = advance_week(tmp)
            self.assertEqual(result, 34)
            self.assertEqual(read_week(tmp), 34)
        finally:
            tmp.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
