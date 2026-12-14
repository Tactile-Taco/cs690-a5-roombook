"""FastAPI application factory and page routes for RoomBook."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse

from app import service
from app.models import AppError
from app.routes import router as api_router

_FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


def create_app(db_path: str = "roombook.db") -> FastAPI:
    """Create and configure the RoomBook FastAPI application (R10)."""
    service.init_db(db_path)

    app = FastAPI()
    app.state.db_path = db_path

    @app.exception_handler(AppError)
    async def handle_app_error(_request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(status_code=exc.status, content=exc.to_dict())

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        _request: Request, _exc: RequestValidationError
    ) -> JSONResponse:
        err = AppError(422, "invalid_request")
        return JSONResponse(status_code=err.status, content=err.to_dict())

    app.include_router(api_router)

    @app.get("/")
    def serve_index() -> FileResponse:
        return FileResponse(_FRONTEND_DIR / "index.html")

    @app.get("/app.js")
    def serve_app_js() -> FileResponse:
        return FileResponse(_FRONTEND_DIR / "app.js")

    @app.get("/styles.css")
    def serve_styles_css() -> FileResponse:
        return FileResponse(_FRONTEND_DIR / "styles.css")

    return app
