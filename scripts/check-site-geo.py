#!/usr/bin/env python3
"""
check-site-geo.sh / check-site-geo.py
Zero-dependency CLI audit for indie web sites covering real SEO & AI search
crawlability traps:
  1. Accidental noindex in HTTP X-Robots-Tag or HTML <meta name="robots">
  2. robots.txt retrieval bots (OAI-SearchBot, PerplexityBot, Claude-SearchBot,
     Googlebot, Bingbot), China crawlers (Baiduspider, Bytespider, YisouSpider,
     Sogou web spider, 360Spider), vs training bots (GPTBot, ClaudeBot, CCBot)
  3. sitemap.xml HTTP status & URL count
  4. Subpage <link rel="canonical"> inheritance trap (e.g. Next.js RootLayout
     setting alternates.canonical = '/')
  5. JSON-LD GeoCoordinates latitude/longitude bounds (-90..90 / -180..180)

Official references:
  - Next.js generateMetadata & alternates.canonical:
    https://nextjs.org/docs/app/api-reference/functions/generate-metadata
  - OpenAI crawlers (OAI-SearchBot vs GPTBot):
    https://developers.openai.com/api/docs/bots

Usage:
  ./scripts/check-site-geo.py https://example.com [/subpage1 /subpage2 ...]
  ./scripts/check-site-geo.py --html-file path/to/subpage.html --expected-path /city/paris
"""

import argparse
import json
import re
import sys
import urllib.parse
import urllib.request


RETRIEVAL_BOTS = ["OAI-SearchBot", "PerplexityBot", "Claude-SearchBot", "Googlebot", "Bingbot"]
CHINA_BOTS = ["Baiduspider", "Bytespider", "YisouSpider", "Sogou web spider", "360Spider"]
TRAINING_BOTS = ["GPTBot", "ClaudeBot", "CCBot"]


def fetch(url: str, timeout: int = 15):
    req = urllib.request.Request(url, headers={"User-Agent": "ai-coding-ops-geo-checker/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return resp.status, dict(resp.headers.items()), body
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace") if e.fp else ""
        return e.code, dict(e.headers.items()) if e.headers else {}, body
    except Exception as e:
        return 0, {}, str(e)


def parse_robots_rules(robots_txt: str):
    rules = {}
    current_agents = []
    for raw_line in robots_txt.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        k, v = [p.strip() for p in line.split(":", 1)]
        kl = k.lower()
        if kl == "user-agent":
            if current_agents and rules.get(current_agents[-1]):
                current_agents = [v]
            else:
                current_agents.append(v)
            rules.setdefault(v, [])
        elif kl in ("allow", "disallow") and current_agents:
            for ag in current_agents:
                rules.setdefault(ag, []).append((kl, v))
    return rules


def bot_blocked_root(rules: dict, bot_name: str) -> str:
    matched = None
    for agent, directives in rules.items():
        if agent.lower() == bot_name.lower():
            matched = directives
            break
    if matched is None:
        matched = rules.get("*", [])
    for directive, path in matched:
        if directive == "disallow" and path == "/":
            return "DISALLOWED (/)"
        if directive == "allow" and path == "/":
            return "ALLOWED"
    return "ALLOWED (default)"


def audit_html(html: str, expected_path: str = "", headers: dict | None = None):
    issues = []
    info = {}
    headers = headers or {}

    # 1. X-Robots-Tag header
    x_robots = next((v for k, v in headers.items() if k.lower() == "x-robots-tag"), "")
    info["x_robots_tag"] = x_robots or "(none)"
    if "noindex" in x_robots.lower():
        issues.append(f"HTTP X-Robots-Tag contains noindex: {x_robots}")

    # 2. Meta robots
    meta_robots = re.findall(
        r'<meta[^>]+name=["\']robots["\'][^>]+content=["\']([^"\']+)["\']', html, re.I
    )
    if not meta_robots:
        meta_robots = re.findall(
            r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']robots["\']', html, re.I
        )
    info["meta_robots"] = meta_robots or ["(none)"]
    for m in meta_robots:
        if "noindex" in m.lower():
            issues.append(f"HTML meta robots contains noindex: {m}")

    # 3. Canonical link
    canonicals = re.findall(
        r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']', html, re.I
    )
    if not canonicals:
        canonicals = re.findall(
            r'<link[^>]+href=["\']([^"\']+)["\'][^>]+rel=["\']canonical["\']', html, re.I
        )
    info["canonical"] = canonicals or ["(none)"]
    if expected_path and expected_path != "/" and canonicals:
        cpath = urllib.parse.urlparse(canonicals[0]).path.rstrip("/") or "/"
        epath = expected_path.rstrip("/") or "/"
        if cpath == "/" and epath != "/":
            issues.append(
                f"Subpage {expected_path} canonical points to root '/' ({canonicals[0]}) — possible Next.js RootLayout alternates.canonical inheritance bug!"
            )

    # 4. JSON-LD GeoCoordinates bounds check
    ld_blocks = re.findall(
        r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', html, re.I | re.S
    )
    geo_checked = 0

    def walk_jsonld(node):
        nonlocal geo_checked
        if isinstance(node, list):
            for item in node:
                walk_jsonld(item)
        elif isinstance(node, dict):
            if "latitude" in node or "longitude" in node:
                geo_checked += 1
                try:
                    lat = float(node.get("latitude"))
                    lng = float(node.get("longitude"))
                    if not (-90.0 <= lat <= 90.0):
                        issues.append(f"Invalid GeoCoordinates latitude={lat} (must be -90..90; possible lat/lng swap)")
                    if not (-180.0 <= lng <= 180.0):
                        issues.append(f"Invalid GeoCoordinates longitude={lng} (must be -180..180)")
                except (TypeError, ValueError):
                    issues.append(f"Non-numeric GeoCoordinates: lat={node.get('latitude')} lng={node.get('longitude')}")
            for v in node.values():
                walk_jsonld(v)

    for raw in ld_blocks:
        try:
            walk_jsonld(json.loads(raw.strip()))
        except json.JSONDecodeError as e:
            issues.append(f"Invalid JSON-LD block: {e}")

    info["jsonld_blocks"] = len(ld_blocks)
    info["geo_coordinates_checked"] = geo_checked
    return info, issues


def main():
    parser = argparse.ArgumentParser(description="Audit crawlability, canonicals, robots.txt, and JSON-LD coordinates.")
    parser.add_argument("target", nargs="?", help="Base URL, e.g. https://example.com")
    parser.add_argument("subpaths", nargs="*", help="Optional subpaths to check for canonical inheritance, e.g. /about /docs")
    parser.add_argument("--html-file", help="Audit a local HTML file offline instead of fetching a URL")
    parser.add_argument("--expected-path", default="", help="Expected path when using --html-file (e.g. /city/paris)")
    args = parser.parse_args()

    total_issues = []

    if args.html_file:
        html = open(args.html_file, encoding="utf-8").read()
        info, issues = audit_html(html, expected_path=args.expected_path)
        print(f"=== Offline HTML Audit: {args.html_file} ===")
        for k, v in info.items():
            print(f"  {k}: {v}")
        total_issues.extend(issues)
    elif args.target:
        base = args.target.rstrip("/")
        print(f"=== Live Site GEO Audit: {base} ===")

        # robots.txt
        r_status, _, r_body = fetch(f"{base}/robots.txt")
        print(f"\n[1] robots.txt -> HTTP {r_status}")
        if r_status == 200:
            rules = parse_robots_rules(r_body)
            print("  Retrieval bots:")
            for b in RETRIEVAL_BOTS:
                st = bot_blocked_root(rules, b)
                print(f"    - {b}: {st}")
                if "DISALLOWED" in st:
                    total_issues.append(f"Retrieval bot {b} is disallowed on /")
            print("  China search & domestic AI crawlers (informational):")
            for b in CHINA_BOTS:
                print(f"    - {b}: {bot_blocked_root(rules, b)}")
            print("  Training bots:")
            for b in TRAINING_BOTS:
                print(f"    - {b}: {bot_blocked_root(rules, b)}")
        else:
            total_issues.append(f"robots.txt returned HTTP {r_status}")

        # sitemap.xml
        s_status, _, s_body = fetch(f"{base}/sitemap.xml")
        loc_count = len(re.findall(r"<loc>", s_body, re.I)) if s_status == 200 else 0
        print(f"\n[2] sitemap.xml -> HTTP {s_status} (URLs: {loc_count})")
        if s_status != 200 or loc_count == 0:
            total_issues.append(f"sitemap.xml missing or empty (HTTP {s_status}, urls={loc_count})")

        # Pages
        paths_to_check = ["/"] + list(args.subpaths)
        print(f"\n[3] HTML Metadata & JSON-LD ({len(paths_to_check)} page(s))")
        for p in paths_to_check:
            p_norm = p if p.startswith("/") else f"/{p}"
            url = base if p_norm == "/" else f"{base}{p_norm}"
            st, hdrs, body = fetch(url)
            print(f"  Page {p_norm} -> HTTP {st}")
            if st != 200:
                total_issues.append(f"Page {url} returned HTTP {st}")
                continue
            info, issues = audit_html(body, expected_path=p_norm, headers=hdrs)
            print(f"    meta_robots={info['meta_robots']} | canonical={info['canonical']} | jsonld={info['jsonld_blocks']} | geo_coords={info['geo_coordinates_checked']}")
            total_issues.extend([f"[{p_norm}] {x}" for x in issues])
    else:
        parser.print_help()
        sys.exit(2)

    print("\n=== Summary ===")
    if total_issues:
        print(f"Found {len(total_issues)} issue(s):")
        for item in total_issues:
            print(f"  - FAIL: {item}")
        sys.exit(1)
    else:
        print("PASS: No crawlability, canonical inheritance, or GeoCoordinates issues detected.")
        sys.exit(0)


if __name__ == "__main__":
    main()
