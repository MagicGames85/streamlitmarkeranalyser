# news_rss.py
from __future__ import annotations

from typing import List, Dict
import feedparser

KEYWORDS = [
    "fed", "powell", "fomc", "cpi", "ppi", "nfp", "jobs", "inflation", "rate", "yields",
    "tariff", "sanction", "china", "ukraine", "war", "missile", "escalation", "shutdown",
    "trump", "election",
    "downgrade", "default", "bank", "liquidity",
]

RSS_QUERIES = [
    "stock market fed",
    "powell fomc",
    "cpi inflation surprise",
    "trump tariff market",
    "china sanctions market",
    "ukraine escalation market",
]

def _rss_url(q: str) -> str:
    q = q.replace(" ", "%20")
    return f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"

def get_risk_headlines(limit_total: int = 50):
    hits: List[Dict[str, str]] = []
    seen = set()

    for q in RSS_QUERIES:
        feed = feedparser.parse(_rss_url(q))
        for entry in feed.entries[:25]:
            title = getattr(entry, "title", "")
            link = getattr(entry, "link", "")
            if not title or not link:
                continue

            low = title.lower()
            if not any(k in low for k in KEYWORDS):
                continue

            key = (title, link)
            if key in seen:
                continue
            seen.add(key)

            source = ""
            if " - " in title:
                source = title.split(" - ", 1)[-1].strip()

            hits.append({"title": title, "link": link, "source": source})
            if len(hits) >= limit_total:
                break
        if len(hits) >= limit_total:
            break

    top = hits[:10]
    rest = hits[10:]
    return top, rest