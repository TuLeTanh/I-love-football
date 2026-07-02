"""
News RSS provider - Milestone 5.

Đúng theo PRD: "Không tự viết bài. Backend sẽ lấy RSS hoặc News API. Không scrape."
Nguồn mặc định: Google News RSS search theo tên giải đấu — public endpoint, không cần
API key, trả về title/link/pubDate/source chuẩn RSS 2.0. Có thể bổ sung feed cố định
(BBC Sport, ESPN...) qua NEWS_EXTRA_FEEDS trong .env (xem app/config.py).

Mỗi feed lỗi (timeout, RSS không hợp lệ...) chỉ log warning và trả về [] — không raise,
để 1 nguồn hỏng không kéo sập cả /news/{tournament}.
"""
import logging
from urllib.parse import quote
from xml.etree import ElementTree as ET

import httpx

logger = logging.getLogger(__name__)

_TIMEOUT = 8.0
_MEDIA_NS = {"media": "http://search.yahoo.com/mrss/"}


def build_default_feed_url(tournament_name: str) -> str:
    """Google News RSS search cho 1 giải đấu cụ thể — không cần config feed thủ công."""
    query = quote(f"{tournament_name} football")
    return f"https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"


def _text(el: ET.Element, tag: str) -> str | None:
    node = el.find(tag)
    return node.text.strip() if node is not None and node.text else None


def _extract_thumbnail(item: ET.Element) -> str | None:
    media = item.find("media:content", _MEDIA_NS)
    if media is None:
        media = item.find("media:thumbnail", _MEDIA_NS)
    if media is not None and media.get("url"):
        return media.get("url")

    enclosure = item.find("enclosure")
    if enclosure is not None and (enclosure.get("type") or "").startswith("image"):
        return enclosure.get("url")
    return None


def _extract_source(item: ET.Element, feed_title: str | None) -> str:
    source_el = item.find("source")
    if source_el is not None and source_el.text:
        return source_el.text.strip()
    return feed_title or "News"


def fetch_feed(url: str, limit: int = 15) -> list[dict]:
    """Fetch + parse 1 RSS feed 2.0. Trả về list[{title, url, thumbnail, source, published}]."""
    try:
        resp = httpx.get(url, timeout=_TIMEOUT, headers={"User-Agent": "FootballHub/1.0"})
        resp.raise_for_status()
        root = ET.fromstring(resp.content)
    except Exception:  # noqa: BLE001 - 1 feed lỗi không được làm hỏng request
        logger.warning("News RSS fetch failed for %s", url, exc_info=True)
        return []

    channel = root.find("channel")
    if channel is None:
        return []
    feed_title = _text(channel, "title")

    items: list[dict] = []
    for item in channel.findall("item")[:limit]:
        title = _text(item, "title")
        link = _text(item, "link")
        if not title or not link:
            continue
        items.append({
            "title": title,
            "url": link,
            "thumbnail": _extract_thumbnail(item),
            "source": _extract_source(item, feed_title),
            "published": _text(item, "pubDate"),
        })
    return items
