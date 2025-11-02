"""
Main application entry point for CommerceX.
"""
import os
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from commercex.api.v1.api import api_router
from commercex.core.config import settings
from commercex.db.base import init_db, close_db_connections
from commercex.plugins.registry import load_plugins


def create_application() -> FastAPI:
    """Create FastAPI application."""
    app = FastAPI(
        title=settings.PROJECT_NAME,
        description="A developer-first e-commerce framework",
        version="0.1.0",
        docs_url=None,
        redoc_url=None,
    )
    
    # Set up CORS
    if settings.BACKEND_CORS_ORIGINS:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
    
    # Custom documentation endpoints
    @app.get("/docs", include_in_schema=False)
    async def custom_swagger_ui_html() -> Any:
        return get_swagger_ui_html(
            openapi_url=app.openapi_url,
            title=f"{settings.PROJECT_NAME} - Swagger UI",
            oauth2_redirect_url=app.swagger_ui_oauth2_redirect_url,
            swagger_js_url="/static/swagger-ui-bundle.js",
            swagger_css_url="/static/swagger-ui.css",
        )
    
    # Include API router
    app.include_router(api_router, prefix=settings.API_V1_STR)
    
    # Load plugins
    if settings.PLUGINS_ENABLED:
        load_plugins(app)
    
    # Add startup and shutdown events
    @app.on_event("startup")
    async def startup_event():
        await init_db(app, generate_schemas=True)
    
    @app.on_event("shutdown")
    async def shutdown_event():
        await close_db_connections()
    
    # Add exception handlers
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )
    
    return app


app = create_application()


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "commercex.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )