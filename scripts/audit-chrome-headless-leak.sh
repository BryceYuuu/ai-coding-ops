#!/usr/bin/env bash
# audit-chrome-headless-leak.sh
# Read-only diagnostic for orphaned headless Chrome/Chromium profile folders
# (scoped_dir*) and leftover headless browser processes on macOS & Linux.
#
# Does NOT delete any files. Inspect output before cleaning manually.
#
# Official reference:
# - Chromium User Data Directory docs: https://chromium.googlesource.com/chromium/src/+/HEAD/docs/user_data_dir.md

set -euo pipefail

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  sed -n '2,9p' "$0" | sed 's/^# \{0,1\}//'
  exit 0
fi

echo "=== Headless Chrome Profile / Cache Footprint (Read-Only) ==="
paths=(
  "$HOME/Library/Caches/Google/Chrome-headless"
  "$HOME/Library/Application Support/Google/Chrome-headless"
  "$HOME/Library/Caches/Chromium"
  "$HOME/.cache/google-chrome"
  "$HOME/.config/google-chrome"
)

found_any=0
for p in "${paths[@]}"; do
  if [[ -d "$p" ]]; then
    found_any=1
    size="$(du -sh "$p" 2>/dev/null | awk '{print $1}')"
    scoped_count="$(find "$p" -maxdepth 3 -type d -name 'scoped_dir*' 2>/dev/null | wc -l | tr -d ' ')"
    echo "  $size  $p  (scoped_dir* dirs: $scoped_count)"
  fi
done

if [[ "$found_any" -eq 0 ]]; then
  echo "  No standard Chrome-headless cache directories found."
fi

echo ""
echo "=== Running Headless Chrome/Chromium Processes ==="
ps aux | grep -iE 'chrome.*--headless|chromium.*--headless' | grep -v grep || echo "  None."
