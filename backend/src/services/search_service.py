"""
Search Engine Service Layer.
"""

from backend.src.search.duckduckgo import DuckDuckGoSearchClient
from backend.src.schemas.search import SearchRequest, SearchResponse


class SearchService:
    """Service orchestrating DuckDuckGo search requests."""

    def __init__(self) -> None:
        self.client = DuckDuckGoSearchClient()

    async def execute_search(self, request: SearchRequest) -> SearchResponse:
        """Executes paginated search and returns structured search results."""
        return await self.client.search(request)
