# ai-coding-ops

[中文文档](README.md)

Zero-dependency operational scripts and minimal cross-agent memory templates for developers running **OpenAI Codex CLI**, **Claude Code**, and local coding agents across multiple projects. Built directly from real failure modes (a 31 GB macOS headless Chrome `scoped_dir*` leak, instruction truncation, Next.js root `canonical` inheritance bugs, and swapped JSON-LD coordinates), with primary official documentation linked for every external rule.

---

## What Is Included

| File | Purpose | Quick Run |
| :--- | :--- | :--- |
| `scripts/chrome-headless-safe.sh` | Wraps `--headless=new` Chrome/Chromium with `mktemp -d` + `trap` cleanup to prevent orphaned `scoped_dir*` disk leaks and zombie processes | `./scripts/chrome-headless-safe.sh --dump-dom "https://example.com"` |
| `scripts/audit-chrome-headless-leak.sh` | Read-only check of macOS/Linux headless Chrome cache footprint and active headless processes | `./scripts/audit-chrome-headless-leak.sh` |
| `scripts/check-site-geo.py` | Audits `X-Robots-Tag` / `<meta name="robots">`, `robots.txt` retrieval vs training bots, `sitemap.xml`, subpage `<link rel="canonical">` inheritance, and `GeoCoordinates` lat/lng bounds | `python3 scripts/check-site-geo.py https://example.com /about` |
| `scripts/check-links.py` | Zero-dependency concurrent Markdown dead-link checker for curated knowledge repos (skips code fences, HEAD-to-GET fallback) | `python3 scripts/check-links.py README.en.md docs/` |
| `scripts/check-secrets.py` | Scans Markdown memory vaults and logs for common API key / token / private key patterns before committing | `python3 scripts/check-secrets.py ./templates` |
| `templates/AGENTS.md` & `templates/CLAUDE.md` | Concise global instruction templates sized safely below documented CLI caps | Copy into `~/.codex/AGENTS.md` / `~/.claude/CLAUDE.md` |
| `templates/obsidian-memory-vault/` | Pointer-first Obsidian starter structure (<50-line entrypoint, no bulk archive loading) | Copy as your local cross-project memory root |

---

## Run Smoke Tests

```bash
chmod +x scripts/*.sh scripts/*.py tests/smoke.sh
./tests/smoke.sh
```

The smoke suite validates shell syntax, CLI `--help` output, secret-scanner true-positive/true-negative detection, and offline HTML auditing against both a broken subpage (root canonical `/` + swapped latitude `118.778`) and a clean subpage.

---

## Primary Official References

- OpenAI Codex CLI `AGENTS.md` (default `project_doc_max_bytes` cap: **32 KiB**): https://learn.chatgpt.com/docs/agent-configuration/agents-md · https://agents.md/
- Anthropic Claude Code Memory & `CLAUDE.md` (recommended **<200 lines**, auto memory ~**200 lines / 25 KB**): https://code.claude.com/docs/en/memory · https://academy.claude.com/courses/claude-code-101/the-claude-md-file
- Chrome for Developers Headless mode (`--headless=new`): https://developer.chrome.com/docs/automation-and-testing/headless
- Chromium User Data Directory (`docs/user_data_dir.md`): https://chromium.googlesource.com/chromium/src/+/HEAD/docs/user_data_dir.md
- OpenAI Crawlers (`OAI-SearchBot / Baiduspider / Bytespider / YisouSpider` vs `GPTBot`): https://developers.openai.com/api/docs/bots
- Next.js App Router `generateMetadata` & `alternates.canonical`: https://nextjs.org/docs/app/api-reference/functions/generate-metadata

---

## Companion Write-Ups

- [Running Codex and Claude Code Across 20+ Projects: Obsidian Memory Layout & 31 GB Headless Chrome Leak](https://dev.to/humanpatch/running-codex-and-claude-code-across-20-projects-a-pointer-first-obsidian-memory-layout-and-the-3n83) (Dev.to · [Hashnode](https://bryceyu.hashnode.dev/running-codex-and-claude-code-across-20-projects-a-pointer-first-obsidian-memory-layout-and-the-31-gb-headless-chrome-leak))
- [What 7 AI Search Engines Actually Cite: Empirical Logs From Testing an Indie Web Project and a Common Developer Name](https://dev.to/humanpatch/what-7-ai-search-engines-actually-cite-empirical-logs-from-testing-an-indie-web-project-and-a-230b) (Dev.to · [Hashnode](https://bryceyu.hashnode.dev/what-7-ai-search-engines-actually-cite-empirical-logs-from-testing-an-indie-web-project-and-a-common-developer-name))

---

## License

MIT License. See [LICENSE](LICENSE).

## Author

Created by **Bryce Yu (野生Bryce)** · [GitHub](https://github.com/BryceYuuu) · [YouTube](https://www.youtube.com/@humanpatch3) · [X](https://x.com/humanpatch_) · [Threads](https://www.threads.com/@bryceyzy) · [Dev.to](https://dev.to/humanpatch)

## English Engineering Reference Guides (Included)

- [2026–2027 Engineering GEO Checklist: Crawlability, Next.js Canonicals, Bot Splitting & JSON-LD](docs/en/ai-search-geo-checklist.md)
- [Diagnosing and Fixing 30GB+ macOS Headless Chrome (`--headless=new`) Disk Leaks](docs/en/macos-headless-chrome-31gb-leak.md)

---

