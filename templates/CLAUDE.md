# Global Claude Code Instructions Template (`~/.claude/CLAUDE.md`)

> Anthropic recommends keeping `CLAUDE.md` concise (**under 200 lines**), and auto memory (`MEMORY.md`) caps active injection around the first **200 lines or 25 KB**. Avoid `@`-importing large archive directories because `@` imports load on every session start.  
> Official references:
> - Claude Code Memory docs: https://code.claude.com/docs/en/memory
> - Claude Code 101 (`CLAUDE.md`): https://academy.claude.com/courses/claude-code-101/the-claude-md-file

## Memory Discipline

- Treat project-root `CLAUDE.md` as the primary context; only look up `memory-vault/00-index/entrypoint.md` for cross-project preferences or prior decisions.
- Never promote a single-project workaround into a global preference without explicit confirmation.
- Verify live codebase state and external URLs directly; never rely on memory as live state.
- Never store API keys, tokens, or passwords in Markdown files.

## Headless Chrome / Chromium Rule

Official references:
- Chrome for Developers (Headless mode): https://developer.chrome.com/docs/automation-and-testing/headless
- Chromium User Data Directory docs: https://chromium.googlesource.com/chromium/src/+/HEAD/docs/user_data_dir.md

Whenever running `--headless` Chrome/Chromium:

- Always pass `--user-data-dir="$profile"` created via `mktemp -d`, and clean up via `trap` / `finally` (or use `scripts/chrome-headless-safe.sh`).
- Never omit `--user-data-dir` (prevents orphaned `scoped_dir*` buildup on macOS).
- Close any remote-debugging Chrome instance before ending the task.
