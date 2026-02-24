import logging
import sys
import time
from typing import Any, Dict


class RequestLoggerAdapter(logging.LoggerAdapter):
    """Attach request-specific contextual data (like request_id) to logs."""

    def process(self, msg: str, kwargs: Dict[str, Any]):
        extra = kwargs.setdefault("extra", {})
        extra.update(self.extra)
        return msg, kwargs


class _ContextDefaultsFilter(logging.Filter):
    """Ensure structured log fields always exist to prevent formatting errors."""

    def filter(self, record: logging.LogRecord) -> bool:
        for key in ("request_id", "path", "method", "status_code", "latency_ms"):
            if not hasattr(record, key):
                setattr(record, key, "")
        return True


def setup_logging(level: int = logging.INFO) -> None:
    """Configure root logger with a simple, structured console formatter."""
    root = logging.getLogger()

    if root.handlers:
        # Avoid duplicate handlers if setup_logging is called multiple times
        return

    root.setLevel(level)

    handler = logging.StreamHandler(sys.stdout)
    handler.addFilter(_ContextDefaultsFilter())

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s | request_id=%(request_id)s | "
        "path=%(path)s | method=%(method)s | status_code=%(status_code)s | latency_ms=%(latency_ms)s",
        datefmt="%Y-%m-%dT%H:%M:%S%z",
    )

    handler.setFormatter(formatter)
    root.addHandler(handler)

    # Keep uvicorn loggers consistent with our root handler
    for uv_logger_name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        uv_logger = logging.getLogger(uv_logger_name)
        uv_logger.handlers = []
        uv_logger.propagate = True


def get_request_logger(name: str, request_id: str) -> RequestLoggerAdapter:
    """Return a logger adapter bound to a specific request_id."""
    base_logger = logging.getLogger(name)
    return RequestLoggerAdapter(
        base_logger,
        {
            "request_id": request_id,
            "path": "",
            "method": "",
            "status_code": "",
            "latency_ms": "",
        },
    )


def now_ms() -> float:
    return time.time() * 1000.0

