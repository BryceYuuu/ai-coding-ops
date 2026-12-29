# Global Agent Instructions Template (`~/.codex/AGENTS.md`)

> Keep total combined `AGENTS.md` size well below OpenAI Codex CLI's default `project_doc_max_bytes` cap (**32 KiB**).  
> Official references:
> - OpenAI Codex `AGENTS.md` docs: https://learn.chatgpt.com/docs/agent-configuration/agents-md
> - `AGENTS.md` specification: https://agents.md/

## Cross-Project Memory Routing

- Start by reading `memory-vault/00-index/entrypoint.md` only when cross-project context or preferences are needed.
- Never bulk-load raw session archives or full daily log folders.
- Current user prompt always overrides stored memory; flag conflicts explicitly.
- Separate confirmed facts, historical decisions, and unverified inferences.
- Never write passwords, tokens, API keys, or private credentials into memory notes.

## Headless Chrome / Chromium Rule

Official references:
- Chrome for Developers (Headless mode): https://developer.chrome.com/docs/automation-and-testing/headless
- Chromium User Data Directory docs: https://chromium.googlesource.com/chromium/src/+/HEAD/docs/user_data_dir.md

Whenever invoking Chrome, Chromium, or Chrome for Testing with `--headless` (`--dump-dom`, `--screenshot`, `--print-to-pdf`, or remote debugging):

1. Create an isolated temp directory with `mktemp -d` and pass `--user-data-dir="$profile"`. Never omit `--user-data-dir`.
2. Kill the Chrome process and remove the temp directory on exit, including errors/timeouts (`trap` in shell, `finally` in Python/JS), or call `scripts/chrome-headless-safe.sh`.
3. Never leave background headless Chrome processes orphaned when a task ends.

```bash
profile=$(mktemp -d)
trap 'rm -rf "$profile"' EXIT
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless=new \
  --user-data-dir="$profile" \
  --dump-dom "file:///path/to/page.html"
```
