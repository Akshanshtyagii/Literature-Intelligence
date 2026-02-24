from datetime import datetime
from typing import List, Optional, Dict, Any

from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(..., description="Natural language search query")
    n_results: int = Field(
        default=10, ge=1, le=50, description="Number of results to return"
    )
    source_filter: Optional[str] = Field(
        default=None, description="Optional source filter: pubmed, biorxiv"
    )


class SearchResult(BaseModel):
    paper_id: str
    title: str
    abstract: str
    publication_date: str
    source: str
    query_tag: str
    authors: List[str]
    keywords: List[str]
    similarity_score: float


class SearchResponse(BaseModel):
    results: List[SearchResult]


class IndexRequest(BaseModel):
    query: str
    sources: List[str] = Field(
        default_factory=lambda: ["pubmed"],
        description="List of sources: pubmed, biorxiv",
    )
    max_results: int = Field(
        default=100, ge=10, le=500, description="Max results per source"
    )
    days_back: int = Field(
        default=90, ge=7, le=365, description="Days back to search"
    )


class IndexResponse(BaseModel):
    total_fetched: int
    newly_added: int
    already_existed: int


class HealthStatus(BaseModel):
    service: str
    model_loaded: bool
    db_connected: bool
    total_papers: int
    by_source: Dict[str, Any]
    uptime_seconds: float
    version: Optional[str] = "v1"
    timestamp: datetime

