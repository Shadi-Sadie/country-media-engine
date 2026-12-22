#!/usr/bin/env python3
"""Weekly progress pointer — tracks which UN-schedule week to publish next."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from modules.un_schedule import resolve_un_schedule, UnScheduleEntry

DEFAULT_POINTER_PATH = ROOT / "data" / "next_week.txt"


def read_week(path: Path) -> int:
    """Parse the single integer from *path*; raise ValueError on empty/non-integer content."""
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        raise ValueError(f"Week pointer file is empty: {path}")
    try:
        return int(text)
    except ValueError:
        raise ValueError(f"Week pointer file contains non-integer content {text!r}: {path}")


def resolve_week(week: int) -> UnScheduleEntry | None:
    """Return the UnScheduleEntry for *week*, or None when out of range."""
    try:
        return resolve_un_schedule(week_number=week)
    except ValueError:
        return None


def advance_week(path: Path) -> int:
    """Increment the week stored in *path* by 1; return the new value."""
    new_week = read_week(path) + 1
    path.write_text(str(new_week), encoding="utf-8")
    return new_week


def _cmd_current(args: argparse.Namespace) -> None:
    path = Path(args.pointer)
    week = read_week(path)
    entry = resolve_week(week)
    country = entry.country_name if entry is not None else ""
    print(f"week={week}")
    print(f"country={country}")


def _cmd_advance(args: argparse.Namespace) -> None:
    path = Path(args.pointer)
    new_week = advance_week(path)
    print(f"Advanced to week={new_week}")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Weekly progress pointer for the country-media-engine publish pipeline."
    )
    parser.add_argument(
        "--pointer",
        default=str(DEFAULT_POINTER_PATH),
        help="Path to the week pointer file (default: data/next_week.txt)",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("current", help="Print current week and country as KEY=value lines")
    subparsers.add_parser("advance", help="Increment the week pointer by 1")
    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()
    if args.command == "current":
        _cmd_current(args)
    elif args.command == "advance":
        _cmd_advance(args)


if __name__ == "__main__":
    main()
