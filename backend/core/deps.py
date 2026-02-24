from fastapi import Request

from backend.core.services import PipelineService


def get_pipeline_service(request: Request) -> PipelineService:
    pipeline = getattr(request.app.state, "pipeline", None)
    if pipeline is None:
        # Fallback (should not happen if lifespan startup is configured)
        pipeline = PipelineService()
        request.app.state.pipeline = pipeline
    return pipeline

