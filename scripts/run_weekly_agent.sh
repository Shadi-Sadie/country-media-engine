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

# Build the full command
CMD="claude -p \"${PROMPT}\" --permission-mode bypassPermissions"

# DRY_RUN mode: print and exit without invoking claude
if [ "${DRY_RUN:-}" = "1" ]; then
    echo "$CMD"
    exit 0
fi

# Real execution: invoke claude and propagate its exit code
eval "$CMD"
