import logging
import time
import uuid

import redis.asyncio as redis
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from pyinstrument import Profiler
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response, HTMLResponse
from fastapi.responses import JSONResponse


from src.config import Settings

config = Settings
log = logging.getLogger("app.request")
WRITE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}

def register_middlewares(
    app: FastAPI,
    allowed_origins: list[str],
    allowed_hosts: list[str],
) -> None:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_methods=["*"],
        allow_headers=["*"],
        allow_credentials=True,
    )

    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=allowed_hosts,
    )

    class RateLimiterMiddleware(BaseHTTPMiddleware):
        def __init__(
                self,
                app,
                redis_url: str,
                per_minute_limit: int = 60,
                per_hour_limit: int = 1000,
                write_per_hour_limit: int = 200,
        ):
            super().__init__(app)
            self.redis = redis.from_url(redis_url, decode_responses=True)
            self.per_minute_limit = per_minute_limit
            self.per_hour_limit = per_hour_limit
            self.write_per_hour_limit = write_per_hour_limit
            self.excluded_paths = {"/docs", "/redoc", "/openapi.json", "/health"}

        async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
            client_ip = request.client.host if request.client else "unknown"
            method = request.method.upper()
            path = request.url.path

            if path in self.excluded_paths:
                return await call_next(request)

            minute_key = f"rate_limit:{client_ip}:1m"
            hour_key = f"rate_limit:{client_ip}:1h"
            write_hour_key = f"rate_limit:{client_ip}:write:1h"

            try:
                minute_count = await self.redis.incr(minute_key)
                if minute_count == 1:
                    await self.redis.expire(minute_key, 60)

                if minute_count > self.per_minute_limit:
                    ttl = await self.redis.ttl(minute_key)
                    response = JSONResponse(
                        status_code=429,
                        content={
                            "detail": "Too Many Requests",
                            "limit_type": "per_minute",
                            "retry_after_seconds": max(ttl, 0),
                        },
                    )
                    response.headers["Retry-After"] = str(max(ttl, 0))
                    return response
                hour_count = await self.redis.incr(hour_key)
                if hour_count == 1:
                    await self.redis.expire(hour_key, 3600)

                if hour_count > self.per_hour_limit:
                    ttl = await self.redis.ttl(hour_key)
                    response = JSONResponse(
                        status_code=429,
                        content={
                            "detail": "Too Many Requests",
                            "limit_type": "per_hour",
                            "retry_after_seconds": max(ttl, 0),
                        },
                    )
                    response.headers["Retry-After"] = str(max(ttl, 0))
                    return response

                if method in WRITE_METHODS:
                    write_count = await self.redis.incr(write_hour_key)
                    if write_count == 1:
                        await self.redis.expire(write_hour_key, 3600)

                    if write_count > self.write_per_hour_limit:
                        ttl = await self.redis.ttl(write_hour_key)
                        response = JSONResponse(
                            status_code=429,
                            content={
                                "detail": "Too Many Write Requests",
                                "limit_type": "write_per_hour",
                                "retry_after_seconds": max(ttl, 0),
                            },
                        )
                        response.headers["Retry-After"] = str(max(ttl, 0))
                        return response

            except Exception as e:
                log.warning(f"Rate limiter failed for {client_ip}: {e}")

            return await call_next(request)

    app.add_middleware(
        RateLimiterMiddleware,
        redis_url=f"redis://{Settings.REDIS_HOST}:{Settings.REDIS_PORT}/0",
        per_minute_limit=5,
        per_hour_limit=100,
        write_per_hour_limit=3
    )

    @app.middleware("http")
    async def profiling(request: Request, call_next):
        if not Settings.ENABLE_PROFILING:
            return await call_next(request)

        should_profile = request.query_params.get("profile") == "1"
        if not should_profile:
            return await call_next(request)

        profiler = Profiler(async_mode="enabled")
        profiler.start()
        try:
            await call_next(request)
        finally:
            profiler.stop()

        return HTMLResponse(profiler.output_html())

    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        start = time.perf_counter()

        client_ip = request.client.host if request.client else "unknown"
        client_port = request.client.port if request.client else "unknown"
        request_id = str(uuid.uuid4())
        endpoint_name = request.url.path

        request.state.request_id = request_id

        try:
            response = await call_next(request)
            duration = time.perf_counter() - start

            log_message = (
                f"{client_ip}:{client_port} - "
                f"{request.method} - "
                f"{request.url.path} - "
                f"{response.status_code} - "
                f"{duration:.4f}s"
            )

            extra = {
                "request_id": request_id,
                "client_ip": client_ip,
                "client_port": client_port,
                "method": request.method,
                "url": request.url.path,
                "status_code": response.status_code,
                "processing_time": round(duration, 4),
                "endpoint_name": endpoint_name,
                "service_name": "news-service",
            }

            if response.status_code >= 500:
                log.error(log_message, extra=extra)
            elif response.status_code >= 400:
                log.warning(log_message, extra=extra)
            else:
                log.info(log_message, extra=extra)

            response.headers["X-Request-ID"] = request_id
            return response

        except Exception:
            duration = time.perf_counter() - start

            log_message = (
                f"{client_ip}:{client_port} - "
                f"{request.method} - "
                f"{request.url.path} - "
                f"500 - "
                f"{duration:.4f}s"
            )

            log.exception(
                log_message,
                extra={
                    "request_id": request_id,
                    "client_ip": client_ip,
                    "client_port": client_port,
                    "method": request.method,
                    "url": request.url.path,
                    "status_code": 500,
                    "processing_time": round(duration, 4),
                    "endpoint_name": endpoint_name,
                    "service_name": "news-service",
                },
            )
            raise