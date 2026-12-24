#!/usr/bin/env bash
# Usage: generate_log_report.sh [log_file]
set -euo pipefail
LOG="${1:-logs/application.log}"
[[ -f "$LOG" ]] || { echo "Log file not found: $LOG"; exit 0; }
awk '{d=$1; days[d]=1; n[d" "$3]++} END {for (d in days) printf "%s INFO=%d WARNING=%d ERROR=%d\n", d, n[d" INFO"], n[d" WARNING"], n[d" ERROR"]}' "$LOG" | sort
