"""Parsing of public Telegram channel previews (t.me/s/<channel>)."""
import html
import re
from datetime import datetime, timezone

DEFAULT_CHANNELS = {
    "V_Zelenskiy_official": "President of Ukraine Volodymyr Zelenskyy",
    "OP_UA": "Office of the President of Ukraine",
    "verkhovnaradaukrainy": "Verkhovna Rada (Parliament of Ukraine)",
    "andrii_sybiha": "Minister of Foreign Affairs Andrii Sybiha",
    "Denys_Smyhal": "First Deputy Prime Minister Denys Shmyhal",
    "nbu_ua": "National Bank of Ukraine",
    "GeneralStaffZSU": "General Staff of the Armed Forces of Ukraine",
}


def strip_html(s):
    s = re.sub(r"(?is)<(script|style).*?</\1>", " ", s or "")
    s = re.sub(r"(?i)<br\s*/?>|</p>|</li>", "\n", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t\r\f\v]+", " ", s)
    s = re.sub(r" *\n *", "\n", s)
    s = re.sub(r"\n{2,}", "\n", s)
    return s.strip()


def _views(raw):
    raw = (raw or "").strip().upper()
    if not raw:
        return None
    mult = 1
    if raw.endswith("K"):
        mult, raw = 1000, raw[:-1]
    elif raw.endswith("M"):
        mult, raw = 1000000, raw[:-1]
    try:
        return int(float(raw) * mult)
    except ValueError:
        return None


def parse_channel_page(page, channel):
    """Return posts (oldest first) found on one t.me/s page."""
    posts = []
    for block in page.split('class="tgme_widget_message_wrap')[1:]:
        m_post = re.search(r'data-post="([^"/]+)/(\d+)"', block)
        if not m_post:
            continue
        m_time = re.search(r'<time[^>]*datetime="([^"]+)"', block)
        m_text = re.search(r'class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', block, re.S)
        m_views = re.search(r'tgme_widget_message_views">([^<]*)<', block)
        text = strip_html(m_text.group(1)) if m_text else ""
        links = sorted(set(re.findall(r'href="(https?://(?!t\.me/' + re.escape(m_post.group(1)) + r')[^"]+)"',
                                      m_text.group(1) if m_text else "")))
        published = None
        if m_time:
            try:
                published = datetime.fromisoformat(m_time.group(1)).astimezone(timezone.utc)
            except ValueError:
                published = None
        posts.append({
            "channel": m_post.group(1),
            "channelTitle": DEFAULT_CHANNELS.get(m_post.group(1), m_post.group(1)),
            "postId": int(m_post.group(2)),
            "url": "https://t.me/%s/%s" % (m_post.group(1), m_post.group(2)),
            "publishedAt": published.isoformat().replace("+00:00", "Z") if published else None,
            "text": text,
            "views": _views(m_views.group(1)) if m_views else None,
            "hasMedia": bool(re.search(r"tgme_widget_message_(photo|video|document|roundvideo)", block)),
            "links": links,
            "language": "uk" if re.search(r"[іїєґ]", text.lower()) else ("en" if re.search(r"[a-z]", text.lower()) and not re.search(r"[а-я]", text.lower()) else "other"),
        })
    return posts


def matches(post, keywords):
    if not keywords:
        return True
    t = post["text"].lower()
    return any(k.lower() in t for k in keywords)
