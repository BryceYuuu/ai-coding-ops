# macOS 无头 Chrome（`--headless=new`）数十 GB 磁盘泄漏排查与根治手册

在 macOS 上使用 Claude Code、OpenAI Codex CLI、Playwright、Puppeteer 或命令行脚本频繁调用无头 Chrome 时，常会遇到系统磁盘「系统数据」莫名暴涨 20–50 GB 的情况。本手册给出只读定位命令、官方机制依据与零依赖根治方案。

## 1. 只读自查（不删除任何文件）

```bash
./scripts/audit-chrome-headless-leak.sh
```

或直接运行只读命令检查残留目录体积与孤儿无头进程：

```bash
du -sh ~/Library/Caches/Google/Chrome-headless* \
       ~/Library/Application\ Support/Google/Chrome-headless* \
       /var/folders/*/*/*/scoped_dir* 2>/dev/null
ps aux | grep -i '[h]eadless'
```

## 2. 泄漏根因（官方文档依据）

- 按 [Chrome for Developers Headless 官方文档](https://developer.chrome.com/docs/automation-and-testing/headless)，Chrome 112+ 的 `--headless=new` 运行完整 Chrome 浏览器引擎；
- 按 [Chromium `user_data_dir.md`](https://chromium.googlesource.com/chromium/src/+/HEAD/docs/user_data_dir.md)，自动化任务应显式传入独立的 `--user-data-dir` 并在结束时清理。若省略该参数，或进程因脚本超时、终端关闭、强杀信号中途退出，自动创建的临时目录（`scoped_dir*`）不会被回收，单次即可滞留数十至数百 MB 缓存文件。

## 3. 零依赖根治方式

所有命令行无头调用统一改经本仓库包装脚本执行：

```bash
./scripts/chrome-headless-safe.sh --dump-dom "https://example.com"
```

其核心机制是用 `mktemp -d` 为每次调用分配独立临时目录传给 `--user-data-dir`，并注册 `trap 'rm -rf "$TMP_PROFILE"' EXIT INT TERM` 确保正常退出或 `Ctrl+C` 中断时即时清理。

**已知边界**：若进程遭遇 `kill -9`（`SIGKILL`），shell 无法捕获退出信号，仍可能留下个别临时目录；建议每两周运行一次 `scripts/audit-chrome-headless-leak.sh` 巡检。

## 参考来源

- Chrome for Developers — Headless mode：https://developer.chrome.com/docs/automation-and-testing/headless
- Chromium Source Docs — User Data Directory：https://chromium.googlesource.com/chromium/src/+/HEAD/docs/user_data_dir.md

---

作者：**野生Bryce（Bryce Yu）** · [GitHub](https://github.com/BryceYuuu) · [知乎专栏](https://www.zhihu.com/column/c_2122468056270103870) · [Dev.to](https://dev.to/humanpatch)
