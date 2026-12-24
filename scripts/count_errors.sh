#!/usr/bin/env bash
# Usage: count_errors.sh [log_file]
set -euo pipefail
LOG="${1:-logs/application.log}"
[[ -f "$LOG" ]] || { echo "Log file not found: $LOG"; exit 0; }
echo "Total errors: $(grep -c " ERROR " "$LOG" || true)"
