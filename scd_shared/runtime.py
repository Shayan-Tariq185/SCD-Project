from __future__ import annotations

import asyncio
import json
import logging
import re
import time
from collections.abc import Awaitable, Callable
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from contracts.models import Error, ErrorCode

LOG = logging.getLogger("scd.request")
logging.basicConfig(level=logging.INFO, format="%(message)s")
ReadyProbe = Callable[[], Awaitable[dict[str, bool]]]
REQUEST_ID = re.compile(r"^[A-Za-z0-9._-]{1,80}$")


def error_response(request: Request, code: ErrorCode, message: str, status: int):
    body = Error(request_id=getattr(request.state, "request_id", uuid4().hex),
                 run_id=None, code=code, message=message, retryable=status in (503, 504),
                 details=[])
    return JSONResponse(body.model_dump(mode="json"), status_code=status)


def make_app(name: str, ready: ReadyProbe) -> FastAPI:
    app = FastAPI(title=f"SCD {name}", version="0.1.0")

    @app.middleware("http")
    async def request_context(request: Request, call_next):
        candidate = request.headers.get("x-request-id", "")
        request.state.request_id = candidate if REQUEST_ID.fullmatch(candidate) else uuid4().hex
        started = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            # Never log body/headers/exception text: dependency errors can contain credentials.
            response = error_response(request, "INTERNAL_ERROR", "Unexpected service error", 500)
        response.headers["x-request-id"] = request.state.request_id
        LOG.info(json.dumps({"service": name, "request_id": request.state.request_id,
                             "method": request.method, "path": request.url.path,
                             "status": response.status_code,
                             "latency_ms": round((time.perf_counter()-started)*1000, 2)}))
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid(request: Request, _error: RequestValidationError):
        return error_response(request, "INVALID_INPUT", "Request does not match shared schema", 422)

    @app.exception_handler(StarletteHTTPException)
    async def http_error(request: Request, error: StarletteHTTPException):
        codes: dict[int, ErrorCode] = {401: "UNAUTHENTICATED", 403: "FORBIDDEN", 404: "NOT_FOUND",
                 409: "CONFLICT", 422: "INVALID_INPUT", 429: "RATE_LIMITED", 501: "NOT_IMPLEMENTED",
                 503: "DEPENDENCY_UNAVAILABLE", 504: "TIMEOUT"}
        return error_response(request, codes.get(error.status_code, "INTERNAL_ERROR"),
                              str(error.detail), error.status_code)

    @app.get("/health")
    async def health():
        return {"service": name, "alive": True}

    @app.get("/ready")
    async def readiness():
        try:
            checks = await asyncio.wait_for(ready(), timeout=5)
        except Exception:
            checks = {"dependency_probe": False}
        ok = bool(checks) and all(checks.values())
        return JSONResponse({"service": name, "ready": ok, "checks": checks},
                            status_code=200 if ok else 503)

    return app
