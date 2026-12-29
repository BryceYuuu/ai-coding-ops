#!/usr/bin/env bash
# chrome-headless-safe.sh
# Safe wrapper for running headless Chrome / Chromium on macOS & Linux without
# leaking orphaned scoped_dir* profile directories or background browser processes.
#
# Official references:
# - Chrome for Developers (Headless mode): https://developer.chrome.com/docs/automation-and-testing/headless
# - Chromium User Data Directory docs: https://chromium.googlesource.com/chromium/src/+/HEAD/docs/user_data_dir.md
#
# Usage:
#   ./scripts/chrome-headless-safe.sh --dump-dom "https://example.com"
#   ./scripts/chrome-headless-safe.sh --screenshot=out.png --window-size=1280,800 "https://example.com"
#   ./scripts/chrome-headless-safe.sh --print-to-pdf=out.pdf "file:///path/to/doc.html"

set -euo pipefail

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" || $# -eq 0 ]]; then
  sed -n '2,14p' "$0" | sed 's/^# \{0,1\}//'
  exit 0
fi

find_chrome() {
  if [[ -n "${CHROME_BIN:-}" && -x "${CHROME_BIN}" ]]; then
    printf '%s\n' "${CHROME_BIN}"
    return 0
  fi
  local candidates=(
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    "/Applications/Chromium.app/Contents/MacOS/Chromium"
    "google-chrome"
    "google-chrome-stable"
    "chromium"
    "chromium-browser"
  )
  local c
  for c in "${candidates[@]}"; do
    if [[ -x "$c" ]]; then
      printf '%s\n' "$c"
      return 0
    elif command -v "$c" >/dev/null 2>&1; then
      command -v "$c"
      return 0
    fi
  done
  return 1
}

CHROME_EXEC="$(find_chrome)" || {
  echo "Error: Google Chrome or Chromium binary not found. Set CHROME_BIN=/path/to/chrome." >&2
  exit 1
}

PROFILE_DIR="$(mktemp -d "${TMPDIR:-/tmp}/chrome-headless-safe.XXXXXX")"
CHROME_PID=""

cleanup() {
  local exit_code=$?
  if [[ -n "${CHROME_PID}" ]] && kill -0 "${CHROME_PID}" 2>/dev/null; then
    kill "${CHROME_PID}" 2>/dev/null || true
    wait "${CHROME_PID}" 2>/dev/null || true
  fi
  rm -rf "${PROFILE_DIR}"
  exit "${exit_code}"
}
trap cleanup EXIT INT TERM

"${CHROME_EXEC}" \
  --headless=new \
  --user-data-dir="${PROFILE_DIR}" \
  --no-first-run \
  --no-default-browser-check \
  "$@" &
CHROME_PID=$!
wait "${CHROME_PID}"
