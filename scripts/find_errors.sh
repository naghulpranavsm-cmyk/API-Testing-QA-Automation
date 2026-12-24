#!/usr/bin/env bash
# Usage: find_errors.sh [log_file]
set -euo pipefail
LOG="${1:-logs/application.log}"
[[ -f "$LOG" ]] || { echo "Log file not found: $LOG"; exit 0; }
grep -E " ERROR |Authentication error|Database error" "$LOG" || echo "No errors found"
