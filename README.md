# ai-coding-ops

[English README](README.en.md)

面向同时使用 **OpenAI Codex CLI**、**Claude Code** 等本地 AI 编程工具的独立开发者，提供一套零依赖、可直接运行的运维脚本与按需记忆模板——全部来自真实项目踩坑沉淀，无付费依赖，每条外部机制均附官方一手文档来源。

---

## 包含工具与脚本（全部零第三方依赖）

| 路径 | 解决什么问题 | 一行命令直接用 |
| :--- | :--- | :--- |
| `scripts/chrome-headless-safe.sh` | 根治 macOS / Linux 下无头 Chrome 省略 `--user-data-dir` 导致的数十 GB `scoped_dir*` 缓存泄漏与孤儿进程 | `./scripts/chrome-headless-safe.sh --dump-dom "https://example.com"` |
| `scripts/audit-chrome-headless-leak.sh` | 只读扫描本机 `Chrome-headless` 残留目录体积与未退出无头进程（不自动删文件） | `./scripts/audit-chrome-headless-leak.sh` |
| `scripts/check-site-geo.py` | 一键审计站点的 `noindex`、`robots.txt`（拆分海外 AI 搜索爬虫、国内搜索/大模型爬虫 `Baiduspider`/`Bytespider`/`YisouSpider`/`Sogou`/`360Spider` 与训练爬虫）、`sitemap.xml`、子页 `canonical` 继承污染（如 Next.js App Router 根 `layout.tsx` 误设 `/`）及 JSON-LD `GeoCoordinates` 经纬度合法区间 | `python3 scripts/check-site-geo.py https://example.com /about` |
| `scripts/check-links.py` | 零依赖并发扫描 Markdown 知识库/文档中的 404 死链（自动跳过代码块，HEAD 失败自动回退 GET） | `python3 scripts/check-links.py README.md docs/` |
| `scripts/check-secrets.py` | 在提交或同步 Markdown 记忆库 / 历史日志前扫描常见 API Key / Token / 私钥泄露 | `python3 scripts/check-secrets.py ./templates` |
| `templates/AGENTS.md` / `templates/CLAUDE.md` | 对齐官方文档体积上限的全局规则最小模板 | 复制到 `~/.codex/AGENTS.md` 或 `~/.claude/CLAUDE.md` |
| `templates/obsidian-memory-vault/` | 指针式按需加载 Obsidian 跨项目记忆库起步骨架（50 行内最小入口，禁止整库加载） | 直接复制作为你的本地记忆库根目录 |

---

## 快速验证

仓库自带端到端冒烟测试（验证全部 shell 语法、密钥扫描正负样本、Next.js 根 `canonical` 继承坑捕获以及写反的经纬度 JSON-LD 检测）：

```bash
chmod +x scripts/*.sh scripts/*.py tests/smoke.sh
./tests/smoke.sh
```

---

## 官方文档上限与技术依据（一手来源）

本仓库所有模板与脚本设计均对照以下官方文档：

1. **OpenAI Codex CLI `AGENTS.md`**：合并指令受 `project_doc_max_bytes` 限制（默认 **32 KiB**），层级从 `~/.codex/AGENTS.md` 向下覆盖至当前子目录。
   - 来源：[OpenAI Codex `AGENTS.md` 官方文档](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [`AGENTS.md` 开放规范](https://agents.md/)
2. **Anthropic Claude Code `CLAUDE.md` & Auto Memory**：官方建议 `CLAUDE.md` 控制在 **200 行以内**；自动记忆 `MEMORY.md` 注入上限约为前 **200 行或 25 KB**，`@` 导入文件会在每次会话启动时加载。
   - 来源：[Claude Code Memory 官方文档](https://code.claude.com/docs/en/memory) · [Claude Code 101 指南](https://academy.claude.com/courses/claude-code-101/the-claude-md-file)
3. **Headless Chrome 与 `--user-data-dir` 隔离**：Chrome 112+ 的 `--headless=new` 运行完整 Chrome 引擎，自动化调用应使用独立 `--user-data-dir` 并在退出时清理。
   - 来源：[Chrome for Developers Headless 文档](https://developer.chrome.com/docs/automation-and-testing/headless) · [Chromium `docs/user_data_dir.md`](https://chromium.googlesource.com/chromium/src/+/HEAD/docs/user_data_dir.md)
4. **AI 搜索爬虫与训练爬虫拆分 & Next.js `alternates.canonical`**：OpenAI 在 `robots.txt` 中独立控制 `OAI-SearchBot`（搜索）与 `GPTBot`（模型训练）；Next.js App Router 应在页面级声明 `alternates.canonical` 而非根布局硬编码 `/`。
   - 来源：[OpenAI Crawlers 官方文档](https://developers.openai.com/api/docs/bots) · [Next.js `generateMetadata` 官方文档](https://nextjs.org/docs/app/api-reference/functions/generate-metadata)

---

## 中文深度技术排查手册（仓库内置）

- [2026–2027 国内外主流 AI 搜索引擎爬虫与工程化 GEO 排查手册](docs/china-ai-search-geo-playbook.md)
- [macOS 无头 Chrome（`--headless=new`）数十 GB 磁盘泄漏排查与根治手册](docs/macos-headless-chrome-troubleshooting.md)

---

## 配套详细实测复盘

- 中文长文：[同时用 Codex 和 Claude Code 写了 20 多个项目后，我靠一套 Obsidian 架构和 5 行脚本解决了记忆乱套与 31GB 磁盘泄漏](https://zhuanlan.zhihu.com/p/2120939974124106565)（知乎专栏）
- 中文长文：[我拿 7 个主流 AI 实测了自己的开源项目和个人名字，扒出它们到底在抄谁的作业](https://zhuanlan.zhihu.com/p/2120929427609613265)（知乎专栏）
- English Field Note: [Running Codex and Claude Code Across 20+ Projects: Obsidian Memory Layout & 31 GB Headless Chrome Leak](https://dev.to/humanpatch/running-codex-and-claude-code-across-20-projects-a-pointer-first-obsidian-memory-layout-and-the-3n83) (Dev.to · [Hashnode](https://bryceyu.hashnode.dev/running-codex-and-claude-code-across-20-projects-a-pointer-first-obsidian-memory-layout-and-the-31-gb-headless-chrome-leak))
- English Field Note: [What 7 AI Search Engines Actually Cite: Empirical Logs From Testing an Indie Web Project and a Common Developer Name](https://dev.to/humanpatch/what-7-ai-search-engines-actually-cite-empirical-logs-from-testing-an-indie-web-project-and-a-230b) (Dev.to · [Hashnode](https://bryceyu.hashnode.dev/what-7-ai-search-engines-actually-cite-empirical-logs-from-testing-an-indie-web-project-and-a-common-developer-name))

---

## License

MIT License. See [LICENSE](LICENSE).

## 作者 / Author

Created by **Bryce Yu (野生Bryce)** · [GitHub](https://github.com/BryceYuuu) · [YouTube](https://www.youtube.com/@humanpatch3) · [X](https://x.com/humanpatch_) · [Threads](https://www.threads.com/@bryceyzy) · [Dev.to](https://dev.to/humanpatch)
