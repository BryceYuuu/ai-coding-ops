# Diagnosing and Fixing 30GB+ macOS Headless Chrome (`--headless=new`) Disk Leaks

Running headless Chrome from CLI coding agents (OpenAI Codex CLI, Claude Code), Playwright, Puppeteer, or shell screenshot scripts on macOS can silently accumulate tens of gigabytes of orphaned `scoped_dir*` profile directories under system storage.

## 1. Read-Only Audit (Deletes Nothing)

```bash
./scripts/audit-chrome-headless-leak.sh
```

Or run directly in terminal:

```bash
du -sh ~/Library/Caches/Google/Chrome-headless* \
       ~/Library/Application\ Support/Google/Chrome-headless* \
       /var/folders/*/*/*/scoped_dir* 2>/dev/null
ps aux | grep -i '[h]eadless'
```

## 2. Root Cause (Per Official Chrome & Chromium Docs)

- Starting with Chrome 112+, [`--headless=new`](https://developer.chrome.com/docs/automation-and-testing/headless) runs the full Chrome browser engine rather than the legacy lightweight headless binary.
- Per [Chromium's `user_data_dir.md` documentation](https://chromium.googlesource.com/chromium/src/+/HEAD/docs/user_data_dir.md), automated runs should pass an explicit isolated `--user-data-dir` and clean it up on exit. When scripts omit `--user-data-dir` or terminate unexpectedly via timeout, closed terminal, or `SIGKILL`, temporary `scoped_dir*` directories remain stranded on disk at tens to hundreds of megabytes per run.

## 3. Permanent Zero-Dependency Fix

Route CLI headless Chrome invocations through the bundled wrapper:

```bash
./scripts/chrome-headless-safe.sh --dump-dom "https://example.com"
```

The wrapper creates an isolated profile with `mktemp -d`, passes it to `--user-data-dir`, and registers `trap 'rm -rf "$TMP_PROFILE"' EXIT INT TERM` so normal completion and `Ctrl+C` interrupts always delete the temporary profile.

**Known limit**: `kill -9` (`SIGKILL`) bypasses shell traps, so pairing the wrapper with a periodic read-only check (`scripts/audit-chrome-headless-leak.sh`) catches any hard-killed stragglers.

## Official References

- Chrome for Developers — Headless Mode (`--headless=new`): https://developer.chrome.com/docs/automation-and-testing/headless
- Chromium Source Docs — User Data Directory (`--user-data-dir`): https://chromium.googlesource.com/chromium/src/+/HEAD/docs/user_data_dir.md

---

Written by **Bryce Yu (野生Bryce)** · [GitHub](https://github.com/BryceYuuu) · [Dev.to](https://dev.to/humanpatch) · [Hashnode](https://bryceyu.hashnode.dev/) · [X](https://x.com/humanpatch_)
