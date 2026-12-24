#!/usr/bin/env bash
# Usage: find_warnings.sh [log_file]
set -euo pipefail
LOG="${1:-logs/application.log}"
[[ -f "$LOG" ]] || { echo "Log file not found: $LOG"; exit 0; }
grep " WARNING " "$LOG" || echo "No warnings found"
