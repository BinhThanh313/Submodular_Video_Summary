"""Chuẩn hóa định dạng lỗi HTTP của API thành `{"error": {"code", "message"}}` (tiếng Việt)."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger(__name__)

_STATUS_CODES: dict[int, str] = {
    400: "bad_request",
    401: "unauthorized",
    404: "not_found",
    405: "method_not_allowed",
    409: "conflict",
    413: "video_too_large",
    415: "unsupported_media_type",
    422: "validation_error",
}


class ApiError(Exception):
    """Lỗi nghiệp vụ trả về đúng định dạng JSON chuẩn của API."""

    def __init__(self, status_code: int, code: str, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message


def _error_response(status_code: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": code, "message": message}},
    )


def _format_validation_error(errors: list[dict[str, Any]]) -> str:
    if not errors:
        return "Tham số yêu cầu không hợp lệ; hãy kiểm tra lại dữ liệu gửi lên"
    first = errors[0]
    loc = ".".join(str(part) for part in first.get("loc", ()))
    detail = str(first.get("msg", "giá trị không hợp lệ"))
    if loc:
        return f"Tham số {loc} không hợp lệ: {detail}"
    return f"Tham số không hợp lệ: {detail}"


def register_error_handlers(app: FastAPI) -> None:
    """Gắn các handler để mọi lỗi API đều trả `{"error": {"code", "message"}}`."""

    @app.exception_handler(ApiError)
    async def handle_api_error(_request: Request, exc: ApiError) -> JSONResponse:
        return _error_response(exc.status_code, exc.code, exc.message)

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        message = _format_validation_error(list(exc.errors()))
        return _error_response(422, "validation_error", message)

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_exception(_request: Request, exc: StarletteHTTPException) -> JSONResponse:
        code = _STATUS_CODES.get(exc.status_code, f"http_{exc.status_code}")
        message = str(exc.detail) if exc.detail else "Yêu cầu không hợp lệ"
        return _error_response(exc.status_code, code, message)

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Lỗi không mong đợi khi xử lý request API: %s", exc)
        return _error_response(500, "internal_error", "Lỗi máy chủ nội bộ; vui lòng thử lại sau")
