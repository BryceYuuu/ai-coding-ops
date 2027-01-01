# 2026–2027 国内外主流 AI 搜索引擎爬虫与工程化 GEO 排查手册

这份技术文档沉淀自真实开源站点与个人开发者项目的连续盲测日志，梳理国内外主流 AI 搜索引擎（ChatGPT / Gemini / DeepSeek / 豆包 / 通义千问 / Kimi / MiniMax）在实际抓取与引用中的工程要点，不依赖付费工具，全部可复现验证。

## 1. 上线前必须跑通的 4 项基础工程检查

1. **清除意外的 `noindex`**：同时检查 HTTP 响应头 `X-Robots-Tag` 与 HTML `<meta name="robots">`。
2. **修复 Next.js App Router 根 `canonical` 继承污染**：不要在根 `app/layout.tsx` 中硬编码 `alternates.canonical: '/'`，应按 [Next.js `generateMetadata` 官方文档](https://nextjs.org/docs/app/api-reference/functions/generate-metadata) 在页面级声明对应路径的规范网址。
3. **拆分搜索爬虫与训练爬虫**：按 [OpenAI 官方爬虫文档](https://developers.openai.com/api/docs/bots)，`OAI-SearchBot`（联网搜索索引）与 `GPTBot`（模型训练）可独立配置；面向中文用户的站点同时应核验 `Baiduspider`、`Bytespider`、`YisouSpider`、`Sogou web spider` 与 `360Spider` 在 `robots.txt` 与边缘 WAF 中未被误拦截。
4. **校验 JSON-LD 合法性与经纬度区间**：避免 `[lng, lat]` 与 `[lat, lng]` 混淆导致 `GeoCoordinates.latitude` 超出 `[-90, 90]`。

一键运行仓库内置零依赖检查：

```bash
python3 scripts/check-site-geo.py https://example.com /subpage-a /subpage-b
```

## 2. 国内外主流 AI 平台高权重公开信源对照（基于公开引用日志）

| 平台 | 实测高频公开引用底座 | 工程化适配重点 |
| :--- | :--- | :--- |
| **ChatGPT / Google** | 官网正页、GitHub 高星精选列表与衍生独立站、Reddit、Dev.to / Hashnode | 先解 `noindex` 与 `canonical`，放行 `OAI-SearchBot` / `Googlebot`，争取高星开源目录真实收录 |
| **DeepSeek** | GitHub 开源仓库、中文开源周刊 Issue、知乎、稀土掘金 | 提供中英双语 README、明确标注源码协议与复现命令，避免同名实体混淆 |
| **豆包** | 抖音与 B 站实操视频、稀土掘金、垂直技术论坛、腾讯云开发者社区 | 补齐中文技术社区实测文与短录屏演示，避免只留在英文博客 |
| **通义千问** | 夸克/神马检索（`YisouSpider`）、阿里云开发者社区、稀土掘金、知乎问答、中文科技媒体 | 必须建设中文技术社区原创实测文档，纯英文 GitHub 很难直接被召回 |
| **Kimi / MiniMax** | 官网直抓、GitHub 开源周刊、知乎专栏、独立科技媒体 | 除官网与仓库外，需要第三方独立社区/周刊/媒体提及形成交叉印证 |

## 3. 客观边界（避免踩坑）

- 提交 `sitemap.xml` 与放置 `llms.txt` 均不保证自动收录或排名提升，基础可抓取性与真实外部引用才是决定因素；
- 监测 GEO 效果必须把「含品牌名的搜索命中率」与「不含品牌名的自然需求推荐率」分开统计，并剔除登录账号的私有对话记忆，避免误判效果。

## 参考来源

- OpenAI Platform Docs — Overview of OpenAI Crawlers：https://developers.openai.com/api/docs/bots
- Next.js Official Docs — `generateMetadata`：https://nextjs.org/docs/app/api-reference/functions/generate-metadata

---

作者：**野生Bryce（Bryce Yu）** · [GitHub](https://github.com/BryceYuuu) · [知乎专栏](https://www.zhihu.com/column/c_2122468056270103870) · [Dev.to](https://dev.to/humanpatch)
