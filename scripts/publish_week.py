#!/usr/bin/env python3
"""Deterministic weekly publish gate with success marker.

Wraps _publish_from_outputs so a CI workflow can gate on the presence
of a marker file rather than trusting an agent exit code.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from main_manual import _publish_from_outputs
from modules.un_schedule import resolve_un_schedule


def publish_marker_path(out_dir: Path, country: str) -> Path:
    """Return the path of the success-marker file for a given country output dir."""
    return out_dir / f"{country}.published"


def run(week_number: int, no_audio: bool = False, out_dir: Path | None = None) -> int:
    """Resolve country, publish, write marker on success.

    Args:
        week_number: UN schedule week (1–52+).
        no_audio: If True, skip audio attachment.
        out_dir: Override for the outputs directory (used in tests).

    Returns:
        0 on successful publish, 1 otherwise.
    """
    entry = resolve_un_schedule(week_number=week_number)
    country = entry.country_name

    if out_dir is None:
        out_dir = ROOT / "outputs"

    # Ensure the output dir exists BEFORE publishing so the success path only
    # needs to write the marker. Otherwise a mkdir failure after a real publish
    # would report failure for content that actually went out.
    out_dir.mkdir(parents=True, exist_ok=True)

    marker = publish_marker_path(out_dir, country)

    # Delete any stale marker from a previous run
    if marker.exists():
        marker.unlink()

    success = _publish_from_outputs(country, week_number, skip_audio=no_audio)

    if success:
        marker.write_text("ok\n")
        return 0

    return 1


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Publish the weekly country media post and write a success marker."
    )
    parser.add_argument(
        "--week-number",
        type=int,
        required=True,
        help="UN schedule week number.",
    )
    parser.add_argument(
        "--no-audio",
        action="store_true",
        help="Skip audio attachment when publishing.",
    )
    args = parser.parse_args()
    raise SystemExit(run(args.week_number, no_audio=args.no_audio))


if __name__ == "__main__":
    main()
