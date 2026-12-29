#!/usr/bin/env bash
# Smoke test suite for ai-coding-ops scripts and templates.

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

echo "[1/5] Shell syntax checks..."
bash -n "$ROOT_DIR/scripts/chrome-headless-safe.sh"
bash -n "$ROOT_DIR/scripts/audit-chrome-headless-leak.sh"

echo "[2/5] Help output checks..."
"$ROOT_DIR/scripts/chrome-headless-safe.sh" --help >/dev/null
"$ROOT_DIR/scripts/audit-chrome-headless-leak.sh" --help >/dev/null
python3 "$ROOT_DIR/scripts/check-site-geo.py" --help >/dev/null
python3 "$ROOT_DIR/scripts/check-secrets.py" --help >/dev/null

echo "[3/5] Secret scanner true-negative & true-positive checks..."
python3 "$ROOT_DIR/scripts/check-secrets.py" "$ROOT_DIR/templates" >/dev/null

# Build a synthetic secret token dynamically so this test file itself contains no raw secret pattern
FAKE_PREFIX="ghp_"
FAKE_BODY="1234567890abcdefghij1234567890"
printf 'token=%s%s\n' "$FAKE_PREFIX" "$FAKE_BODY" > "$TMP_DIR/leak.md"
if python3 "$ROOT_DIR/scripts/check-secrets.py" "$TMP_DIR/leak.md" >/dev/null 2>&1; then
  echo "FAIL: check-secrets.py failed to catch synthetic token" >&2
  exit 1
fi

echo "[4/5] GEO HTML audit catches Next.js root canonical bug & swapped GeoCoordinates..."
cat << 'HTML' > "$TMP_DIR/bad-subpage.html"
<!doctype html>
<html>
<head>
  <meta name="robots" content="index, follow" />
  <link rel="canonical" href="https://example.com/" />
  <script type="application/ld+json">
    {"@context":"https://schema.org","@type":"Place","geo":{"@type":"GeoCoordinates","latitude":118.778,"longitude":32.072}}
  </script>
</head>
<body></body>
</html>
HTML

set +e
BAD_OUT="$(python3 "$ROOT_DIR/scripts/check-site-geo.py" --html-file "$TMP_DIR/bad-subpage.html" --expected-path /city/nanjing 2>&1)"
BAD_RC=$?
set -e
if [[ "$BAD_RC" -eq 0 ]]; then
  echo "FAIL: check-site-geo.py should fail on root canonical + swapped latitude" >&2
  exit 1
fi
echo "$BAD_OUT" | grep -q "canonical points to root"
echo "$BAD_OUT" | grep -q "Invalid GeoCoordinates latitude=118.778"

echo "[5/5] GEO HTML audit passes clean subpage..."
cat << 'HTML' > "$TMP_DIR/good-subpage.html"
<!doctype html>
<html>
<head>
  <meta name="robots" content="index, follow" />
  <link rel="canonical" href="https://example.com/city/nanjing" />
  <script type="application/ld+json">
    {"@context":"https://schema.org","@type":"Place","geo":{"@type":"GeoCoordinates","latitude":32.072,"longitude":118.778}}
  </script>
</head>
<body></body>
</html>
HTML
python3 "$ROOT_DIR/scripts/check-site-geo.py" --html-file "$TMP_DIR/good-subpage.html" --expected-path /city/nanjing >/dev/null

echo "ALL 5 SMOKE TESTS PASSED."
