"""
DuckDuckGo Search Engine Implementation with Pagination, Deduplication, and Rate Limiting.
"""

import asyncio
from datetime import datetime, timezone
import time
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

from duckduckgo_search import DDGS

from backend.src.core.logging import logger
from backend.src.schemas.search import SearchRequest, SearchResponse, SearchResultItem


class AsyncRateLimiter:
    """Async Rate Limiter preventing IP bans by enforcing minimum interval between search calls."""

    def __init__(self, min_interval_seconds: float = 1.0) -> None:
        self.min_interval = min_interval_seconds
        self.last_called = 0.0
        self._lock = asyncio.Lock()

    async def acquire(self) -> None:
        """Acquires a rate limit slot, sleeping if necessary."""
        async with self._lock:
            now = time.perf_counter()
            elapsed = now - self.last_called
            if elapsed < self.min_interval:
                wait_time = self.min_interval - elapsed
                logger.debug(f"Search RateLimiter throttling for {wait_time:.2f}s...")
                await asyncio.sleep(wait_time)
            self.last_called = time.perf_counter()


class DuckDuckGoSearchClient:
    """Production DuckDuckGo Search Client supporting pagination, rate limiting, and URL deduplication."""

    def __init__(self, rate_limit_seconds: float = 1.0) -> None:
        self.rate_limiter = AsyncRateLimiter(min_interval_seconds=rate_limit_seconds)

    def normalize_url(self, raw_url: str) -> str:
        """Strips tracking query params (UTM, fbclid) and normalizes URL canonical form."""
        try:
            parsed = urlparse(raw_url.strip())
            scheme = parsed.scheme.lower()
            netloc = parsed.netloc.lower()
            path = parsed.path.rstrip("/")

            query_params = parse_qs(parsed.query)
            filtered_params = {
                k: v for k, v in query_params.items()
                if not k.startswith("utm_") and k not in {"fbclid", "gclid", "ref"}
            }
            clean_query = urlencode(filtered_params, doseq=True)

            return urlunparse((scheme, netloc, path, parsed.params, clean_query, ""))
        except Exception:
            return raw_url.strip()

    def deduplicate_results(self, items: list[SearchResultItem]) -> list[SearchResultItem]:
        """Removes duplicate search results based on canonical normalized URLs."""
        seen_urls: set[str] = set()
        deduped: list[SearchResultItem] = []

        for item in items:
            normalized = self.normalize_url(item.url)
            if normalized not in seen_urls:
                seen_urls.add(normalized)
                item.url = normalized
                deduped.append(item)

        logger.debug(f"Deduplicated search items: {len(items)} -> {len(deduped)} unique URLs.")
        return deduped

    async def search(self, request: SearchRequest) -> SearchResponse:
        """Executes paginated DuckDuckGo text search with rate limiting and URL deduplication.

        Args:
            request: SearchRequest containing query, page, page_size, region, safesearch.

        Returns:
            SearchResponse: Structured response with paginated SearchResultItem entries.
        """
        await self.rate_limiter.acquire()
        logger.info(f"Executing DuckDuckGo Search: query='{request.query}', page={request.page}, page_size={request.page_size}")

        raw_items: list[dict] = []
        target_count = request.page * request.page_size

        def run_ddgs() -> list[dict]:
            with DDGS() as ddgs:
                # Fetch up to requested page limit
                return list(
                    ddgs.text(
                        keywords=request.query,
                        region=request.region,
                        safesearch=request.safesearch,
                        max_results=target_count,
                    )
                )

        loop = asyncio.get_running_loop()
        try:
            raw_items = await loop.run_in_executor(None, run_ddgs)
        except Exception as exc:
            logger.warning(f"DuckDuckGo search invocation error: {exc}")
            raw_items = []

        # Convert to SearchResultItem DTOs
        parsed_results: list[SearchResultItem] = []
        for item in raw_items:
            url = item.get("href", "")
            title = item.get("title", "")
            snippet = item.get("body", "")
            domain = urlparse(url).netloc.lower()

            if url and title:
                parsed_results.append(
                    SearchResultItem(
                        title=title,
                        url=url,
                        snippet=snippet,
                        source_domain=domain,
                    )
                )

        # Deduplicate
        unique_results = self.deduplicate_results(parsed_results)

        # Pagination slice
        start_idx = (request.page - 1) * request.page_size
        end_idx = start_idx + request.page_size
        page_results = unique_results[start_idx:end_idx]

        has_next = len(unique_results) > end_idx

        return SearchResponse(
            query=request.query,
            page=request.page,
            page_size=request.page_size,
            total_results=len(unique_results),
            has_next_page=has_next,
            results=page_results,
        )
