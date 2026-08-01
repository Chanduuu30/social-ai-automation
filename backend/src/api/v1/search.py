"""
Search Engine REST API Controllers.
"""

from fastapi import APIRouter, Depends, Query, status

from backend.src.dependencies.auth import get_current_active_user
from backend.src.models.user import User
from backend.src.schemas.search import SearchRequest, SearchResponse
from backend.src.services.search_service import SearchService

router = APIRouter(prefix="/search", tags=["Search Engine"])


@router.post(
    "/duckduckgo",
    response_model=SearchResponse,
    status_code=status.HTTP_200_OK,
    summary="Execute paginated DuckDuckGo web search",
)
async def search_duckduckgo(
    req: SearchRequest,
    current_user: User = Depends(get_current_active_user),
) -> SearchResponse:
    """Executes a DuckDuckGo search query with rate limiting, pagination, and canonical URL deduplication."""
    service = SearchService()
    return await service.execute_search(req)


@router.get(
    "/duckduckgo",
    response_model=SearchResponse,
    summary="Execute paginated DuckDuckGo web search via GET parameters",
)
async def search_duckduckgo_get(
    query: str = Query(..., min_length=1, max_length=500),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
    region: str = Query(default="wt-wt"),
    safesearch: str = Query(default="moderate"),
    current_user: User = Depends(get_current_active_user),
) -> SearchResponse:
    """GET query helper for DuckDuckGo web search."""
    req = SearchRequest(
        query=query,
        page=page,
        page_size=page_size,
        region=region,
        safesearch=safesearch,
    )
    service = SearchService()
    return await service.execute_search(req)
