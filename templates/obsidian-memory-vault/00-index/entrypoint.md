---
type: memory-entrypoint
status: active
---

# Agent Memory Entrypoint (Pointer-First)

Read this file first, then open **only** the 1–2 specific files needed. Never bulk-load archives.

## Read Order

1. For cross-project preferences or collaboration rules: read `10-personal/preferences.md` or `10-personal/workflow.md`.
2. For a specific repository: look up the exact path in `20-projects/project-index.md` and read only that project's snapshot.
3. For major superseded choices: read `50-decisions/decision-log.md`.
4. Do NOT bulk-load `80-raw-sources/` or full daily logs.

## Hard Guardrails

- Current user instruction always overrides stored memory.
- Separate **confirmed facts**, **historical decisions**, and **unverified inferences**.
- Never promote a single-project constraint into a global preference automatically.
- Memory provides context, never live codebase or network state.
- Zero secrets: never write API keys, tokens, passwords, or private IDs into Markdown notes (run `scripts/check-secrets.py` before syncing).
