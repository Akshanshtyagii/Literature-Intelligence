import time
import uuid
import logging

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from .logging_config import now_ms


logger = logging.getLogger("backend.http")


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        request.state.request_id = request_id

        start_ms = now_ms()

        logger.info(
            "request.start",
            extra={
                "request_id": request_id,
                "path": request.url.path,
                "method": request.method,
                "status_code": "",
                "latency_ms": "",
            },
        )

        try:
            response: Response = await call_next(request)
        except Exception:
            latency_ms = now_ms() - start_ms
            logger.exception(
                "request.error",
                extra={
                    "request_id": request_id,
                    "path": request.url.path,
                    "method": request.method,
                    "status_code": 500,
                    "latency_ms": f"{latency_ms:.2f}",
                },
            )
            raise

        latency_ms = now_ms() - start_ms
        logger.info(
            "request.end",
            extra={
                "request_id": request_id,
                "path": request.url.path,
                "method": request.method,
                "status_code": response.status_code,
                "latency_ms": f"{latency_ms:.2f}",
            },
        )

        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time-ms"] = f"{latency_ms:.2f}"
        return response

