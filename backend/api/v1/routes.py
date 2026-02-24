import logging
import time
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

from backend.core.services import PipelineService
from backend.core.deps import get_pipeline_service
from backend.api.v1.schemas import (
    SearchRequest,
    SearchResponse,
    IndexRequest,
    IndexResponse,
    HealthStatus,
)


router = APIRouter(prefix="/api/v1", tags=["literature-intelligence"])

logger = logging.getLogger("backend.api")

@router.post("/predict", response_model=SearchResponse)
async def predict(
    body: SearchRequest,
    pipeline: PipelineService = Depends(get_pipeline_service),
) -> Any:
    if body.source_filter is not None:
        allowed_sources = {"pubmed", "biorxiv"}
        if body.source_filter.lower() not in allowed_sources:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid source_filter: {body.source_filter}. Allowed: {sorted(allowed_sources)}",
            )
    try:
        results = pipeline.semantic_search(
            query=body.query,
            n_results=body.n_results,
            source_filter=body.source_filter,
        )
        return SearchResponse(results=results)
    except Exception as exc:
        logger.exception("Predict request failed")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during prediction",
        ) from exc


@router.post("/index", response_model=IndexResponse)
async def index_papers(
    body: IndexRequest,
    pipeline: PipelineService = Depends(get_pipeline_service),
) -> Any:
    normalized_sources = [s.lower() for s in body.sources]
    allowed_sources = {"pubmed", "biorxiv"}
    invalid_sources = [s for s in normalized_sources if s not in allowed_sources]
    if invalid_sources:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid sources: {invalid_sources}. Allowed: {sorted(allowed_sources)}",
        )

    try:
        result = pipeline.fetch_and_index(
            query=body.query,
            sources=normalized_sources,
            max_results=body.max_results,
            days_back=body.days_back,
        )
        return IndexResponse(**result)
    except ValueError as ve:
        logger.warning("Index request validation error")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(ve),
        ) from ve
    except Exception as exc:
        logger.exception("Index request failed")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during indexing",
        ) from exc


@router.get("/health", response_model=HealthStatus)
async def health(request: Request) -> Any:
    try:
        pipeline: PipelineService = request.app.state.pipeline
        stats = pipeline.database_stats()
        model_loaded = pipeline.embedder is not None
        # lightweight check: ensure collection count works
        _ = pipeline.storage.papers_collection.count()
        db_connected = True
    except Exception:
        model_loaded = False
        db_connected = False
        stats = {"total_papers": 0, "by_source": {}}

    uptime_seconds = time.time() - getattr(request.app.state, "start_time", time.time())

    service_status = "ok" if model_loaded and db_connected else "degraded"

    payload = HealthStatus(
        service=service_status,
        model_loaded=model_loaded,
        db_connected=db_connected,
        total_papers=stats.get("total_papers", 0),
        by_source=stats.get("by_source", {}),
        uptime_seconds=uptime_seconds,
        version="v1",
        timestamp=datetime.utcnow(),
    )

    if service_status != "ok":
        # use jsonable_encoder to ensure datetimes and other non-JSON types are serialized
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=jsonable_encoder(payload),
        )

    return payload

