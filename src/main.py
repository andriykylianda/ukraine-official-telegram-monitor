"""Apify Actor: Ukraine Official Telegram Monitor."""
import asyncio
from datetime import datetime, timedelta, timezone

import httpx
from apify import Actor

from .parser import DEFAULT_CHANNELS, matches, parse_channel_page

UA = "Mozilla/5.0 (compatible; UkraineOfficialMonitor/1.0)"


async def fetch_channel(client, channel, since, max_items):
    out, before = [], None
    for _ in range(10):  # at most 10 pages (~200 posts) per channel
        url = "https://t.me/s/%s" % channel + ("?before=%d" % before if before else "")
        r = await client.get(url)
        if r.status_code != 200:
            Actor.log.warning("%s: HTTP %s", channel, r.status_code)
            break
        posts = parse_channel_page(r.text, channel)
        if not posts:
            break
        fresh = [p for p in posts if p["publishedAt"] and datetime.fromisoformat(p["publishedAt"].replace("Z", "+00:00")) >= since]
        out.extend(fresh)
        oldest = min(p["postId"] for p in posts)
        oldest_time = min((p["publishedAt"] for p in posts if p["publishedAt"]), default=None)
        if len(out) >= max_items or not oldest_time or datetime.fromisoformat(oldest_time.replace("Z", "+00:00")) < since:
            break
        before = oldest
        await asyncio.sleep(1)
    out.sort(key=lambda p: p["postId"], reverse=True)
    return out[:max_items]


async def main():
    async with Actor:
        inp = await Actor.get_input() or {}
        channels = list(inp.get("channels") or [])
        if inp.get("includeDefaultChannels", True):
            channels = list(DEFAULT_CHANNELS) + [c for c in channels if c not in DEFAULT_CHANNELS]
        channels = [c.strip().lstrip("@").replace("https://t.me/", "").replace("s/", "") for c in channels if c.strip()]
        since = datetime.now(timezone.utc) - timedelta(minutes=int(inp.get("sinceMinutes", 1440)))
        max_items = int(inp.get("maxItemsPerChannel", 50))
        keywords = [k for k in (inp.get("keywords") or []) if k.strip()]

        total = 0
        async with httpx.AsyncClient(headers={"User-Agent": UA}, timeout=30, follow_redirects=True) as client:
            for ch in channels:
                try:
                    posts = await fetch_channel(client, ch, since, max_items)
                except Exception as e:  # noqa: BLE001
                    Actor.log.warning("%s failed: %s", ch, e)
                    continue
                posts = [p for p in posts if matches(p, keywords)]
                for p in posts:
                    p["scrapedAt"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
                if posts:
                    await Actor.push_data(posts)
                total += len(posts)
                Actor.log.info("%s: %d posts", ch, len(posts))
        Actor.log.info("Done: %d posts from %d channels", total, len(channels))
