"""
Multi-Source Research Collector & Trust Scoring Engine.

Aggregates content from Government portals, Official Organizations, Wikipedia,
RSS feeds, News, Blogs, and Web Search; normalizes canonical URLs; deduplicates sources;
and assigns calculated Trust Scores.
"""

import asyncio
from dataclasses import dataclass, field
import re
from typing import Any
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

import feedparser
import httpx
from bs4 import BeautifulSoup

from backend.src.core.logging import logger
from backend.src.models.research import SourceType


@dataclass
class RawSourceItem:
    """Intermediate data container for fetched raw sources."""

    url: str
    title: str
    summary: str
    source_type: SourceType
    trust_score: float = 0.5
    raw_content: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


class ResearchCollector:
    """Async Research Collector Engine."""

    def __init__(self, timeout_seconds: float = 10.0) -> None:
        self.timeout = timeout_seconds

    def normalize_url(self, raw_url: str) -> str:
        """Normalizes URL by stripping UTM query params, trailing slashes, and lowercasing scheme/host."""
        try:
            parsed = urlparse(raw_url.strip())
            scheme = parsed.scheme.lower()
            netloc = parsed.netloc.lower()
            path = parsed.path.rstrip("/")

            # Filter out tracking query parameters
            query_params = parse_qs(parsed.query)
            filtered_params = {
                k: v for k, v in query_params.items()
                if not k.startswith("utm_") and k not in {"fbclid", "gclid", "ref"}
            }
            clean_query = urlencode(filtered_params, doseq=True)

            return urlunparse((scheme, netloc, path, parsed.params, clean_query, ""))
        except Exception:
            return raw_url.strip()

    def calculate_trust_score(self, url: str, source_type: SourceType) -> float:
        """Calculates trust score (0.00 to 1.00) based on domain authority, TLD, HTTPS, and source category.

        Args:
            url: Source canonical URL.
            source_type: Source category.

        Returns:
            float: Score between 0.00 and 1.00.
        """
        score = 0.50
        parsed = urlparse(url.lower())
        domain = parsed.netloc

        # 1. Base Score by Source Category
        if source_type == SourceType.GOVERNMENT:
            score = 0.95
        elif source_type == SourceType.OFFICIAL_ORG:
            score = 0.88
        elif source_type == SourceType.WIKIPEDIA:
            score = 0.82
        elif source_type == SourceType.NEWS:
            score = 0.75
        elif source_type == SourceType.RSS_FEED:
            score = 0.72
        elif source_type == SourceType.DUCKDUCKGO:
            score = 0.65
        elif source_type == SourceType.BLOG:
            score = 0.55

        # 2. TLD Domain Authority Boosting
        if domain.endswith((".gov", ".gov.in", ".nic.in", ".gov.uk", ".gov.au")):
            score = max(score, 0.98)
        elif domain.endswith((".edu", ".ac.in", ".edu.au")):
            score = max(score, 0.92)
        elif domain.endswith(".org") or any(org in domain for org in ["who.int", "un.org", "ieee.org", "isro.gov.in", "pib.gov.in"]):
            score = max(score, 0.88)

        # 3. Security (HTTPS) Bonus
        if parsed.scheme == "https":
            score = min(1.0, score + 0.02)

        return round(score, 2)

    def deduplicate_sources(self, sources: list[RawSourceItem]) -> list[RawSourceItem]:
        """Removes duplicate sources based on normalized canonical URLs."""
        seen_urls: set[str] = set()
        deduped: list[RawSourceItem] = []

        for item in sources:
            normalized = self.normalize_url(item.url)
            if normalized not in seen_urls:
                seen_urls.add(normalized)
                item.url = normalized
                deduped.append(item)

        logger.info(f"Deduplicated sources: {len(sources)} -> {len(deduped)} unique URLs.")
        return deduped

    async def fetch_wikipedia(self, query: str) -> list[RawSourceItem]:
        """Fetches research information from Wikipedia API."""
        items: list[RawSourceItem] = []
        api_url = "https://en.wikipedia.org/w/api.php"
        params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "format": "json",
            "utf8": 1,
            "srlimit": 3,
        }
        headers = {"User-Agent": "SocialAIBot/1.0 (Research Engine)"}

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                resp = await client.get(api_url, params=params, headers=headers)
                if resp.status_code == 200:
                    data = resp.json()
                    search_results = data.get("query", {}).get("search", [])
                    for result in search_results:
                        page_id = result.get("pageid")
                        title = result.get("title", "")
                        snippet_raw = result.get("snippet", "")
                        # Strip HTML tags from snippet
                        summary = BeautifulSoup(snippet_raw, "html.parser").get_text()
                        page_url = f"https://en.wikipedia.org/wiki?curid={page_id}"

                        items.append(
                            RawSourceItem(
                                url=page_url,
                                title=f"Wikipedia: {title}",
                                summary=summary,
                                source_type=SourceType.WIKIPEDIA,
                                metadata={"pageid": page_id, "wordcount": result.get("wordcount")},
                            )
                        )
        except Exception as exc:
            logger.warning(f"Wikipedia research fetch failed: {exc}")

        return items

    async def fetch_rss(self, rss_urls: list[str]) -> list[RawSourceItem]:
        """Fetches research information from RSS feeds."""
        items: list[RawSourceItem] = []
        if not rss_urls:
            return items

        def parse_feed(feed_url: str) -> list[RawSourceItem]:
            parsed_items = []
            feed = feedparser.parse(feed_url)
            feed_title = feed.feed.get("title", "RSS Feed")
            for entry in feed.entries[:5]:
                link = entry.get("link", "")
                title = entry.get("title", "Untitled Feed Item")
                summary = entry.get("summary", entry.get("description", ""))
                clean_summary = BeautifulSoup(summary, "html.parser").get_text()[:300]
                if link:
                    parsed_items.append(
                        RawSourceItem(
                            url=link,
                            title=f"{feed_title}: {title}",
                            summary=clean_summary,
                            source_type=SourceType.RSS_FEED,
                            metadata={"published": entry.get("published")},
                        )
                    )
            return parsed_items

        loop = asyncio.get_running_loop()
        for url in rss_urls:
            try:
                feed_items = await loop.run_in_executor(None, parse_feed, url)
                items.extend(feed_items)
            except Exception as exc:
                logger.warning(f"RSS feed fetch failed for {url}: {exc}")

        return items

    async def fetch_duckduckgo_search(self, query: str) -> list[RawSourceItem]:
        """Fetches web research results via DuckDuckGo HTML search."""
        items: list[RawSourceItem] = []
        search_url = "https://html.duckduckgo.com/html/"
        data = {"q": query}
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

        try:
            async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
                resp = await client.post(search_url, data=data, headers=headers)
                if resp.status_code == 200:
                    soup = BeautifulSoup(resp.text, "html.parser")
                    results = soup.find_all("div", class_="result__body")[:5]
                    for res in results:
                        title_tag = res.find("a", class_="result__url") or res.find("a", class_="result__a")
                        snippet_tag = res.find("a", class_="result__snippet")
                        if title_tag and title_tag.get("href"):
                            raw_href = title_tag["href"]
                            title_text = title_tag.get_text().strip()
                            snippet_text = snippet_tag.get_text().strip() if snippet_tag else ""
                            
                            # Clean DuckDuckGo redirect URLs
                            clean_href = raw_href
                            if "uddg=" in raw_href:
                                match = re.search(r"uddg=([^&]+)", raw_href)
                                if match:
                                    from urllib.parse import unquote
                                    clean_href = unquote(match.group(1))

                            source_type = SourceType.DUCKDUCKGO
                            if ".gov" in clean_href:
                                source_type = SourceType.GOVERNMENT
                            elif ".org" in clean_href or ".edu" in clean_href:
                                source_type = SourceType.OFFICIAL_ORG

                            items.append(
                                RawSourceItem(
                                    url=clean_href,
                                    title=title_text,
                                    summary=snippet_text,
                                    source_type=source_type,
                                )
                            )
        except Exception as exc:
            logger.warning(f"DuckDuckGo search fetch failed: {exc}")

        return items

    async def collect_all(self, query: str, rss_urls: list[str] | None = None) -> list[RawSourceItem]:
        """Orchestrates multi-source collection, deduplication, and trust scoring.

        Args:
            query: Topic search query string.
            rss_urls: Optional RSS feed URLs.

        Returns:
            list[RawSourceItem]: Deduplicated and trust-scored research items.
        """
        logger.info(f"Starting multi-source research for query: '{query}'")
        rss_list = rss_urls or []

        # Execute fetchers concurrently
        results = await asyncio.gather(
            self.fetch_wikipedia(query),
            self.fetch_rss(rss_list),
            self.fetch_duckduckgo_search(query),
            return_exceptions=True,
        )

        all_items: list[RawSourceItem] = []
        for res in results:
            if isinstance(res, list):
                all_items.extend(res)

        # Deduplicate
        unique_items = self.deduplicate_sources(all_items)

        # Calculate Trust Scores
        for item in unique_items:
            item.trust_score = self.calculate_trust_score(item.url, item.source_type)

        # Sort by trust score descending
        unique_items.sort(key=lambda x: x.trust_score, reverse=True)
        return unique_items
