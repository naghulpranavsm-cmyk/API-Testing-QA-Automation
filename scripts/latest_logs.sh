#!/usr/bin/env bash
# Usage: latest_logs.sh [log_file]
set -euo pipefail
LOG="${1:-logs/application.log}"
[[ -f "$LOG" ]] || { echo "Log file not found: $LOG"; exit 0; }
tail -n "${LINES_TO_SHOW:-20}" "$LOG"
