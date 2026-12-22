"""Request parsing shared by the API routes."""

from typing import Annotated, Any

from fastapi import Depends, Request
from pydantic import BeforeValidator
from starlette.datastructures import Headers
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send


# The JSON dependency reads the raw request so invalid input can use route-specific errors.
JSON_BODY = {"requestBody": {"content": {"application/json": {"schema": {"type": "object"}}}}}


class BodySizeLimit:
    """Bound the whole request, including multipart overhead and chunked uploads."""

    def __init__(self, app: ASGIApp, limit: int):
        self.app = app
        self.limit = limit

    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        detail = "The data value transmitted exceeds the capacity limit."
        if int(Headers(scope=scope).get("content-length", "0")) > self.limit:
            return await JSONResponse({"error": detail}, status_code=413)(scope, receive, send)

        remaining = self.limit

        async def bounded_receive() -> Message:
            nonlocal remaining
            message = await receive()
            remaining -= len(message.get("body", b""))
            if remaining < 0:
                raise HTTPException(413, detail)
            return message

        await self.app(scope, bounded_receive, send)


async def optional_json_object(request: Request) -> dict[str, Any] | None:
    """Let each route report its own missing-field errors, including for malformed JSON."""
    media_type = request.headers.get("content-type", "").partition(";")[0].strip().lower()
    if media_type != "application/json" and not media_type.endswith("+json"):
        return None
    try:
        data = await request.json()
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


OptionalJsonObject = Annotated[dict[str, Any] | None, Depends(optional_json_object)]


async def json_object_body(data: OptionalJsonObject) -> dict[str, Any]:
    return data or {}


JsonObject = Annotated[dict[str, Any], Depends(json_object_body)]


def _parse_int(value: str | int | None) -> int | None:
    """Malformed numeric filters select the endpoint default instead of returning 422."""
    try:
        return int(value) if value is not None else None
    except ValueError:
        return None


QueryInt = Annotated[int | None, BeforeValidator(_parse_int)]
