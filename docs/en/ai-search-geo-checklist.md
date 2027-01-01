# 2026–2027 Engineering GEO Checklist: Crawlability, Next.js Canonicals, Bot Splitting, and JSON-LD Verification

This reference guide distills reproducible engineering failure modes observed across live audits of indie web apps and open-source developer profiles tested on ChatGPT Search, Google Search / Gemini, Perplexity, DeepSeek, Kimi, and MiniMax.

## 1. Four High-Impact Technical Failure Modes to Audit Before Publishing

1. **Residual `noindex` headers or meta tags**: Check both the HTTP `X-Robots-Tag` response header and HTML `<meta name="robots">` on root and dynamic routes. Submitting a sitemap does not override `noindex`.
2. **Next.js App Router root `canonical` inheritance**: Setting `alternates: { canonical: '/' }` inside root `app/layout.tsx` causes child routes without an explicit override to inherit `/` as their canonical URL — signaling that every subpage is a duplicate of the homepage. Declare per-route canonicals inside page-level [`generateMetadata`](https://nextjs.org/docs/app/api-reference/functions/generate-metadata).
3. **Splitting AI search retrieval bots from model-training bots**: According to [OpenAI's official crawler documentation](https://developers.openai.com/api/docs/bots), `OAI-SearchBot` (search indexing and citations) and `GPTBot` (model training) are controlled independently in `robots.txt`. Blanket-blocking all AI user agents removes a site from search citations even when you only intended to opt out of training.
4. **Swapped `GeoCoordinates` latitude/longitude in JSON-LD**: Mixing `[lng, lat]` GeoJSON order with `[lat, lng]` storage produces out-of-range `latitude` values outside `[-90, 90]` and invalidates structured data silently.

Run the zero-dependency audit script included in this repository:

```bash
python3 scripts/check-site-geo.py https://example.com /about /docs
```

Offline HTML build-output check:

```bash
python3 scripts/check-site-geo.py --html-file ./out/city/paris.html --expected-path /city/paris
```

## 2. Measurement Discipline (Avoiding False Positives)

- **Separate Brand Queries from Non-Brand Demand Queries**: Brand queries (containing your product or personal name) often flip within 3–5 days after crawlability fixes and high-authority directory inclusion. Non-brand recommendation queries (e.g., category/task prompts without brand names) move much slower and are the only reliable growth KPI.
- **Strip Private Account Memory**: Logged-in AI sessions (such as Gemini memory summaries or personalized chat history) frequently cite your own projects back to you even when public search returns nothing. Always verify in logged-out guest sessions or explicitly exclude memory-tagged outputs.
- **Do Not Rely on `llms.txt` Alone**: Treat `llms.txt` as optional documentation hygiene, never as a substitute for clean crawlability, accurate structured data, and independent third-party citations.

## Official References

- OpenAI Platform Docs — Overview of OpenAI Crawlers (`OAI-SearchBot` vs. `GPTBot`): https://developers.openai.com/api/docs/bots
- Next.js Official Docs — `generateMetadata` & `alternates.canonical`: https://nextjs.org/docs/app/api-reference/functions/generate-metadata

---

Written by **Bryce Yu (野生Bryce)** · [GitHub](https://github.com/BryceYuuu) · [Dev.to](https://dev.to/humanpatch) · [Hashnode](https://bryceyu.hashnode.dev/) · [X](https://x.com/humanpatch_)
