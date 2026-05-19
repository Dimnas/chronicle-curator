#!/usr/bin/env python3
"""
Chronicle Curator — Personal weekly curation brief.

Researches events, opportunities, and experiences aligned with user interests,
then outputs a formatted HTML email. Designed to run as a cron job.

Requirements: pip install ddgs
"""

import json
import os
import re
from datetime import datetime

# ── Config ──────────────────────────────────────────────────────────────
SEARCHES = {
    "local": [
        "Klaipėda renginiai savaitgalis",
        "Klaipėda concerts live music",
        "Klaipėda art exhibitions galleries",
    ],
    "regional": [
        "Palanga Nida events weekend",
        "Vilnius Kaunas events",
    ],
    "online": [
        "free AI hackathon students online",
        "online entrepreneurship programs teens Europe",
    ],
    "growth": [
        "mentorship programs Lithuania young entrepreneurs",
        "creative workshops Klaipėda photography video summer",
    ],
}

results = []
try:
    from ddgs import DDGS
    with DDGS() as ddgs:
        for category, queries in SEARCHES.items():
            for query in queries:
                try:
                    hits = list(ddgs.text(query, max_results=3))
                    for h in hits:
                        results.append({
                            "title": h.get("title", ""),
                            "body": h.get("body", ""),
                            "href": h.get("href", ""),
                            "category": category,
                        })
                except Exception:
                    pass
except ImportError:
    import urllib.request
    import urllib.parse

    for category, queries in SEARCHES.items():
        for query in queries:
            try:
                url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(query)
                req = urllib.request.Request(url, headers={"User-Agent": "Chronicle/1.0"})
                with urllib.request.urlopen(req, timeout=10) as resp:
                    html = resp.read().decode("utf-8", errors="replace")
                    for match in re.finditer(
                        r'<a[^>]*class="result__a"[^>]*href="([^"]*)"[^>]*>(.*?)</a>.*?'
                        r'<a[^>]*class="result__snippet"[^>]*>(.*?)</a>',
                        html, re.DOTALL,
                    ):
                        results.append({
                            "title": re.sub(r"<[^>]*>", "", match.group(2)).strip(),
                            "body": re.sub(r"<[^>]*>", "", match.group(3)).strip(),
                            "href": match.group(1),
                            "category": category,
                        })
            except Exception:
                pass

if not results:
    print("[SILENT]")
    exit(0)

now = datetime.now()
date_str = now.strftime("%B %d, %Y")

items_html = ""
categories_config = {
    "local": ("🗓 LOCAL", "#e94560"),
    "regional": ("🌍 REGIONAL", "#3b82f6"),
    "online": ("💻 ONLINE", "#10b981"),
    "growth": ("🧠 GROWTH", "#f59e0b"),
}

seen_urls = set()
unique_results = []
for r in results:
    url = r["href"]
    if url not in seen_urls:
        seen_urls.add(url)
        unique_results.append(r)

for r in unique_results[:12]:
    cat_label, cat_color = categories_config.get(r["category"], ("⚡ WILDCARD", "#8b5cf6"))
    items_html += f"""
<tr><td style="padding:16px 40px 0">
<table width="100%" cellpadding="0" cellspacing="0" style="background:#1e1e32;border-radius:8px;border-left:3px solid {cat_color}">
<tr><td style="padding:20px">
<p style="color:{cat_color};font-size:11px;font-weight:bold;letter-spacing:1.5px;text-transform:uppercase;margin:0 0 8px;font-family:Helvetica,Arial,sans-serif">{cat_label}</p>
<p style="color:#f0f0f0;font-size:16px;font-weight:bold;margin:0 0 4px;font-family:Helvetica,Arial,sans-serif">{r['title'][:80]}</p>
<p style="color:#a0a0b8;font-size:14px;line-height:1.6;margin:0;font-family:Helvetica,Arial,sans-serif">{r['body'][:250]}</p>
<a href="{r['href']}" style="color:#e94560;font-size:12px;text-decoration:none">→ source</a>
</td></tr></table>
</td></tr>"""

html_email = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"></head>
<body style="margin:0;padding:0;background:#0f0f1a">
<table width="100%" cellpadding="0" cellspacing="0" style="background:#0f0f1a;padding:30px 0">
<tr><td align="center">
<table width="600" cellpadding="0" cellspacing="0" style="background:#161625;border-radius:12px;overflow:hidden">

<tr><td style="padding:40px 40px 0">
<div style="color:#e94560;font-size:13px;font-weight:bold;letter-spacing:3px;text-transform:uppercase">CHRONICLE</div>
<div style="width:40px;height:2px;background:#e94560;margin:14px 0 24px"></div>
<h1 style="color:#f0f0f0;font-family:Georgia,serif;font-size:26px;font-weight:400;line-height:1.3;margin:0">Things Worth Your Time This Week</h1>
<p style="color:#8888a0;font-size:13px;margin:10px 0 0;font-family:Helvetica,Arial,sans-serif">{date_str} — Klaipėda, Lithuania</p>
</td></tr>

<tr><td style="padding:28px 40px 0">
<p style="color:#ccc;font-size:15px;line-height:1.7;font-family:Georgia,serif;margin:0">Weekly curation of events, opportunities, and experiences — filtered through what's actually worth your limited free time.</p>
</td></tr>

{items_html}

<tr><td style="padding:32px 40px 0">
<div style="border-top:1px solid #1e1e32;padding-top:24px">
<p style="color:#ccc;font-size:15px;line-height:1.7;font-family:Georgia,serif;margin:0">You have free evenings this week. Use at least one to be somewhere that isn't your room.</p>
</div>
</td></tr>

<tr><td style="padding:40px">
<p style="color:#e94560;font-size:15px;font-family:Georgia,serif;margin:0">— Chronicle</p>
<p style="color:#444460;font-size:11px;margin:16px 0 0;font-family:Helvetica,Arial,sans-serif">Every Thursday 8 PM EEST · Klaipėda, Lithuania</p>
</td></tr>

</table></td></tr></table></body></html>"""

print(html_email)
