#!/usr/bin/env python3
"""
check-secrets.py
Zero-dependency secret pattern scanner for Markdown memory vaults, transcripts,
and dotfiles before committing or syncing.

Usage:
  ./scripts/check-secrets.py path/to/vault_or_file [more_paths...]
"""

import os
import re
import sys

PATTERNS = [
    ("OpenAI / Anthropic style API key", re.compile(r"\bsk-(?:proj-|ant-)?[A-Za-z0-9_-]{20,}\b")),
    ("GitHub personal access token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b")),
    ("GitHub fine-grained token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{30,}\b")),
    ("AWS Access Key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Google API Key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("Slack Token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b")),
    ("Private Key Header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
]


def scan_file(filepath: str):
    hits = []
    try:
        with open(filepath, encoding="utf-8", errors="ignore") as f:
            for idx, line in enumerate(f, 1):
                for label, pat in PATTERNS:
                    if pat.search(line):
                        hits.append((filepath, idx, label))
    except OSError:
        pass
    return hits


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip())
        sys.exit(0)

    all_hits = []
    files_scanned = 0
    for target in sys.argv[1:]:
        if os.path.isfile(target):
            files_scanned += 1
            all_hits.extend(scan_file(target))
        elif os.path.isdir(target):
            for root, dirs, files in os.walk(target):
                dirs[:] = [d for d in dirs if d not in (".git", "node_modules", ".venv")]
                for fn in files:
                    files_scanned += 1
                    all_hits.extend(scan_file(os.path.join(root, fn)))

    if all_hits:
        print(f"FAIL: Found {len(all_hits)} potential secret(s) across {files_scanned} file(s):")
        for fp, ln, label in all_hits:
            print(f"  - {fp}:{ln} [{label}]")
        sys.exit(1)

    print(f"PASS: 0 secret patterns matched across {files_scanned} file(s).")
    sys.exit(0)


if __name__ == "__main__":
    main()
