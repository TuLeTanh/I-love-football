"""
NewsService - Milestone 5.

Gộp nhiều RSS feed thành 1 list tin tức chuẩn hoá cho 1 tournament, cache trong process
theo NEWS_CACHE_TTL_MINUTES để tránh gọi RSS lại mỗi request.

TODO tech-debt (Milestone 6): thay cache in-process bằng Redis khi deploy nhiều instance
(đúng kiến trúc Redis cache đã định trong Backend PRD) — interface get_news() giữ nguyên.
"""
import time

from app.config import settings
from app.models import Tournament
from app.providers import news_rss

_cache: dict[int, tuple[float, list[dict]]] = {}


class NewsService:
    def get_news(self, tournament: Tournament, limit: int = 24) -> list[dict]:
        cached = _cache.get(tournament.id)
        ttl_seconds = settings.NEWS_CACHE_TTL_MINUTES * 60
        if cached and (time.time() - cached[0]) < ttl_seconds:
            return cached[1][:limit]

        feed_urls = [news_rss.build_default_feed_url(tournament.name)]
        feed_urls += [u.strip() for u in settings.NEWS_EXTRA_FEEDS.split(",") if u.strip()]

        items: list[dict] = []
        seen_urls: set[str] = set()
        for url in feed_urls:
            for item in news_rss.fetch_feed(url):
                if item["url"] in seen_urls:
                    continue
                seen_urls.add(item["url"])
                items.append(item)

        _cache[tournament.id] = (time.time(), items)
        return items[:limit]
