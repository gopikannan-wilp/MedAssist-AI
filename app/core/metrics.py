from __future__ import annotations

from collections import defaultdict
from threading import Lock


class MetricsRegistry:
    def __init__(self) -> None:
        self._request_count: dict[str, int] = defaultdict(int)
        self._error_count: dict[str, int] = defaultdict(int)
        self._total_latency_ms: dict[str, float] = defaultdict(float)
        self._lock = Lock()

    def record_request(
        self,
        path: str,
        latency_ms: float,
        is_error: bool = False,
    ) -> None:
        with self._lock:
            self._request_count[path] += 1
            self._total_latency_ms[path] += latency_ms

            if is_error:
                self._error_count[path] += 1

    def snapshot(self) -> dict:
        with self._lock:
            endpoints: dict[str, dict] = {}

            for path, request_count in self._request_count.items():
                error_count = self._error_count[path]
                success_count = request_count - error_count

                average_latency = (
                    self._total_latency_ms[path] / request_count
                    if request_count
                    else 0.0
                )

                success_rate = (
                    success_count / request_count
                    if request_count
                    else 0.0
                )

                endpoints[path] = {
                    "request_count": request_count,
                    "success_count": success_count,
                    "error_count": error_count,
                    "success_rate": round(success_rate, 4),
                    "average_latency_ms": round(average_latency, 3),
                }

            return {
                "total_endpoints_tracked": len(endpoints),
                "endpoints": endpoints,
            }


metrics_registry = MetricsRegistry()

