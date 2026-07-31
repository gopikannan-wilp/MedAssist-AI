import time
import uuid

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.logger import logger
from app.core.metrics import metrics_registry


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get(
            "X-Request-ID",
            str(uuid.uuid4()),
        )

        start_time = time.perf_counter()

        try:
            response = await call_next(request)
            is_error = response.status_code >= 400
        except Exception:
            latency_ms = (time.perf_counter() - start_time) * 1000

            metrics_registry.record_request(
                path=request.url.path,
                latency_ms=latency_ms,
                is_error=True,
            )

            logger.exception(
                "request_id=%s method=%s path=%s status=500 latency_ms=%.3f",
                request_id,
                request.method,
                request.url.path,
                latency_ms,
            )

            raise

        latency_ms = (time.perf_counter() - start_time) * 1000

        metrics_registry.record_request(
            path=request.url.path,
            latency_ms=latency_ms,
            is_error=is_error,
        )

        response.headers["X-Request-ID"] = request_id
        response.headers["X-Response-Time-MS"] = f"{latency_ms:.3f}"

        logger.info(
            "request_id=%s method=%s path=%s status=%s latency_ms=%.3f",
            request_id,
            request.method,
            request.url.path,
            response.status_code,
            latency_ms,
        )

        return response

