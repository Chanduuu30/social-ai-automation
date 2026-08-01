"""
Search Engine Pydantic Validation Schemas.
"""

from pydantic import BaseModel, ConfigDict, Field


class SearchRequest(BaseModel):
    """Schema for DuckDuckGo search requests."""

    query: str = Field(min_length=1, max_length=500, description="Search query keywords")
    page: int = Field(default=1, ge=1, description="Page number (1-indexed)")
    page_size: int = Field(default=10, ge=1, le=50, description="Results per page")
    region: str = Field(default="wt-wt", description="Region code (e.g. 'wt-wt', 'in-en', 'us-en')")
    safesearch: str = Field(default="moderate", description="SafeSearch level ('off', 'moderate', 'strict')")


class SearchResultItem(BaseModel):
    """Individual search result item DTO."""

    title: str
    url: str
    snippet: str
    source_domain: str


class SearchResponse(BaseModel):
    """Paginated search results container response."""

    query: str
    page: int
    page_size: int
    total_results: int
    has_next_page: bool
    results: list[SearchResultItem] = []
