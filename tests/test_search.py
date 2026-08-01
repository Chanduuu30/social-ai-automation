"""
Unit Test Suite for Module 8: Search Engine.

Tests DuckDuckGo search client, URL deduplication, pagination slicing,
rate limiter throttling, and SearchNode workflow integration.
"""

import asyncio
import time
import pytest

from backend.src.schemas.search import SearchRequest, SearchResultItem
from backend.src.search.duckduckgo import AsyncRateLimiter, DuckDuckGoSearchClient
from backend.src.services.search_service import SearchService
from backend.src.workflow.nodes import SearchNode


def test_search_url_deduplication() -> None:
    """Verifies duplicate search results are filtered out based on canonical URL."""
    client = DuckDuckGoSearchClient()
    items = [
        SearchResultItem(
            title="Result 1",
            url="https://news.ycombinator.com/item?id=100&utm_source=twitter",
            snippet="Snippet 1",
            source_domain="news.ycombinator.com",
        ),
        SearchResultItem(
            title="Result 1 Duplicate",
            url="https://news.ycombinator.com/item?id=100",
            snippet="Snippet 1 Dup",
            source_domain="news.ycombinator.com",
        ),
    ]

    deduped = client.deduplicate_results(items)
    assert len(deduped) == 1
    assert deduped[0].url == "https://news.ycombinator.com/item?id=100"


@pytest.mark.asyncio
async def test_rate_limiter_throttling() -> None:
    """Verifies AsyncRateLimiter enforces delay between consecutive calls."""
    limiter = AsyncRateLimiter(min_interval_seconds=0.1)

    start = time.perf_counter()
    await limiter.acquire()
    await limiter.acquire()
    elapsed = time.perf_counter() - start

    assert elapsed >= 0.10


@pytest.mark.asyncio
async def test_search_service_pagination() -> None:
    """Verifies SearchService executes search and applies pagination limits."""
    service = SearchService()
    req = SearchRequest(query="Python Programming", page=1, page_size=5)

    response = await service.execute_search(req)
    assert response.query == "Python Programming"
    assert response.page == 1
    assert response.page_size == 5
    assert len(response.results) <= 5


@pytest.mark.asyncio
async def test_search_workflow_node() -> None:
    """Verifies SearchNode process method integrates with Workflow Engine context updates."""
    node = SearchNode(
        node_id="search_node",
        name="Search Technology",
        parameters={"query": "FastAPI Web Framework", "page_size": 3},
    )

    updates = await node.process({})
    assert "search_query" in updates
    assert "search_results" in updates
    assert updates["search_query"] == "FastAPI Web Framework"
