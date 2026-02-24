import logging
import time
from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.requests import Request

from backend.api.v1.routes import router as api_router
from backend.core.config import get_settings
from backend.core.logging_config import setup_logging
from backend.core.middleware import RequestLoggingMiddleware
from backend.core.services import PipelineService


def create_app() -> FastAPI:
    settings = get_settings()

    setup_logging(logging.DEBUG if settings.debug else logging.INFO)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.start_time = time.time()
        try:
            app.state.pipeline = PipelineService()
        except Exception as exc:
            # Log the exception and keep the app running so health checks can report degraded status
            logging.getLogger("backend.main").exception("Failed to initialize PipelineService during startup")
            app.state.pipeline = None
            app.state.pipeline_error = str(exc)
        yield

    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        debug=settings.debug,
        lifespan=lifespan,
    )

    # CORS
    origins: List[str] = [
        origin.strip()
        for origin in settings.allowed_origins.split(",")
        if origin.strip()
    ]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins or ["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Logging middleware
    app.add_middleware(RequestLoggingMiddleware)

    # Routers
    app.include_router(api_router)

    # Exception handlers
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ):
        return JSONResponse(
            status_code=422,
            content={
                "detail": "Request validation error",
                "errors": exc.errors(),
            },
        )

    return app


app = create_app()

