"""FastAPI application factory."""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.config import Config
from app.utils.logger import get_logger
from app.utils.request_body import BodySizeLimit

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    from app.services.simulation_runner import SimulationRunner

    try:
        yield
    finally:
        SimulationRunner.cleanup_all()


def create_app(config_object: type[Config] = Config) -> FastAPI:
    from app.api import agent_routes, graph_routes, project_routes, report_routes, simulation_routes

    os.makedirs(config_object.UPLOAD_FOLDER, exist_ok=True)
    app = FastAPI(
        title="Agora SDLC Simulation Platform API",
        version="1.0.0",
        docs_url="/apidocs/",
        openapi_url="/apispec_1.json",
        redoc_url=None,
        redirect_slashes=False,
        lifespan=lifespan,
    )
    app.add_middleware(BodySizeLimit, limit=config_object.MAX_CONTENT_LENGTH)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config_object.FRONTEND_ORIGINS,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    for module in (agent_routes, graph_routes, project_routes, report_routes, simulation_routes):
        app.include_router(module.router)

    @app.exception_handler(HTTPException)
    async def handle_http_exception(request: Request, exc: HTTPException):
        messages = {
            404: "The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again.",
            405: "The method is not allowed for the requested URL.",
        }
        return JSONResponse({"error": messages.get(exc.status_code, exc.detail)}, status_code=exc.status_code)

    @app.exception_handler(Exception)
    async def handle_unexpected(request: Request, exc: Exception):
        logger.exception("Unhandled error: %s", exc)
        return JSONResponse({"error": "Internal server error"}, status_code=500)

    @app.get("/api/health")
    def health():
        return {"status": "ok"}

    return app
