#!/usr/bin/env python3
"""
check-links.py
Zero-dependency concurrent Markdown link checker for curated knowledge repos,
READMEs, and field notes.

Extracts http(s) URLs from Markdown files (skipping fenced code blocks and
common localhost/example placeholders), checks HTTP status codes concurrently
with HEAD -> GET fallback, and exits non-zero if dead links are found.

Usage:
  ./scripts/check-links.py README.md docs/
  ./scripts/check-links.py --dry-run README.md
"""

import argparse
import concurrent.futures
import os
import re
import sys
import urllib.error
import urllib.request

URL_RE = re.compile(r'https?://[^\s<>"\'\)\]]+')
SKIP_HOSTS = ("example.com", "example.org", "localhost", "127.0.0.1")


def extract_urls(path: str) -> list[tuple[str, int, str]]:
    found = []
    in_fence = False
    with open(path, encoding="utf-8", errors="replace") as f:
        for lineno, line in enumerate(f, 1):
            stripped = line.strip()
            if stripped.startswith("```") or stripped.startswith("~~~"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for m in URL_RE.finditer(line):
                url = m.group(0).rstrip(".,;:!?`*_")
                if any(h in url.lower() for h in SKIP_HOSTS):
                    continue
                found.append((path, lineno, url))
    return found


def collect_md_files(targets: list[str]) -> list[str]:
    files = []
    for t in targets:
        if os.path.isfile(t):
            files.append(t)
        elif os.path.isdir(t):
            for root, dirs, names in os.walk(t):
                dirs[:] = [d for d in dirs if not d.startswith(".") and d != "node_modules"]
                for n in sorted(names):
                    if n.endswith(".md"):
                        files.append(os.path.join(root, n))
    return files


def check_url(url: str, timeout: int = 12) -> tuple[str, int, str]:
    headers = {"User-Agent": "ai-coding-ops-link-checker/1.0"}
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return url, resp.status, "OK"
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (403, 405, 429):
                continue
            return url, e.code, f"HTTP {e.code}"
        except Exception as e:
            if method == "HEAD":
                continue
            return url, 0, str(e)
    return url, 0, "FAILED"


def main():
    parser = argparse.ArgumentParser(description="Zero-dependency Markdown dead-link checker.")
    parser.add_argument("paths", nargs="+", help="Markdown files or directories to scan")
    parser.add_argument("--workers", type=int, default=8, help="Concurrent request workers (default: 8)")
    parser.add_argument("--timeout", type=int, default=12, help="Per-request timeout in seconds")
    parser.add_argument("--dry-run", action="store_true", help="Extract and list unique URLs without network calls")
    args = parser.parse_args()

    md_files = collect_md_files(args.paths)
    occurrences = []
    for p in md_files:
        occurrences.extend(extract_urls(p))

    unique_urls = sorted({u for _, _, u in occurrences})
    print(f"Scanned {len(md_files)} Markdown file(s); found {len(unique_urls)} unique external URL(s).")
    if args.dry_run:
        for u in unique_urls:
            print(f"  - {u}")
        sys.exit(0)

    failures = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        for url, status, note in pool.map(lambda u: check_url(u, args.timeout), unique_urls):
            if 200 <= status < 400:
                print(f"  PASS [{status}] {url}")
            else:
                print(f"  FAIL [{status}] {url} ({note})")
                failures.append((url, status, note))

    if failures:
        print(f"\nFound {len(failures)} broken/unreachable link(s).")
        sys.exit(1)
    print("\nPASS: All checked links returned healthy HTTP status.")
    sys.exit(0)


if __name__ == "__main__":
    main()
