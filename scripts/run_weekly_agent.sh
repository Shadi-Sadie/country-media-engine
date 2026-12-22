#!/usr/bin/env bash
set -euo pipefail

usage() {
    echo "Usage: $0 <week_number> <mode>" >&2
    echo "  mode must be 'publish' or 'prepare'" >&2
    exit 2
}

# Validate argument count
if [ "$#" -ne 2 ]; then
    usage
fi

WEEK_NUMBER="$1"
MODE="$2"

# Validate week number is a positive integer
if ! [[ "$WEEK_NUMBER" =~ ^[0-9]+$ ]]; then
    echo "Error: week_number must be a positive integer, got: '$WEEK_NUMBER'" >&2
    usage
fi

# Validate mode
if [ "$MODE" != "publish" ] && [ "$MODE" != "prepare" ]; then
    echo "Error: mode must be 'publish' or 'prepare', got: '$MODE'" >&2
    usage
fi

# Build mode-specific publish instruction
if [ "$MODE" = "publish" ]; then
    PUBLISH_INSTRUCTION="After preparation and image review are complete, publish the post by running: python scripts/publish_week.py --week-number ${WEEK_NUMBER}"
else
    PUBLISH_INSTRUCTION="Stop after preparation and image review are complete. Do NOT publish."
fi

# Build the agent prompt
PROMPT="Read weekly_workflow.txt and execute the WEEK-BASED workflow for week number ${WEEK_NUMBER}. Perform the IMAGE REVIEW judgment loop described in weekly_workflow.txt. ${PUBLISH_INSTRUCTION}"

# DRY_RUN mode: print a representative command line and exit without invoking claude
if [ "${DRY_RUN:-}" = "1" ]; then
    echo "claude -p \"${PROMPT}\" --permission-mode bypassPermissions"
    exit 0
fi

# Real execution: exec claude so the exit code is exactly the CLI's, and the
# prompt is passed as a single properly-quoted argument.
exec claude -p "$PROMPT" --permission-mode bypassPermissions
