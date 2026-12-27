"""FastAPI application factory and setup."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os

from app.core.config import settings
from app.core.logging import configure_logging, get_logger
from app.api import health, languages, run, problems, submissions
# Import models to register them with Base
from app.models import Problem, TestCase, Submission, SubmissionResult
from app.db import Base, engine

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager."""
    # Startup
    logger.info("app_startup", version=settings.app_version)
    configure_logging(debug=settings.debug)
    
    # Create database tables
    Base.metadata.create_all(bind=engine)
    logger.info("database_tables_created")
    
    yield
    
    # Shutdown
    logger.info("app_shutdown")


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=lifespan,
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # TODO: Configure in production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(health.router, prefix="", tags=["health"])
    app.include_router(languages.router, prefix="", tags=["languages"])
    app.include_router(run.router, prefix="", tags=["execution"])
    app.include_router(problems.router, prefix="", tags=["problems"])
    app.include_router(submissions.router, prefix="", tags=["submissions"])

    @app.get("/")
    def root():
        """Root endpoint."""
        return {"message": f"Welcome to {settings.app_name}"}

    # Serve static files (UI)
    root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    index_html = os.path.join(root_dir, "index.html")
    
    if os.path.exists(index_html):
        # Serve index.html for all non-API routes
        @app.get("/{path:path}")
        async def serve_ui(path: str):
            """Serve UI for all routes."""
            if path.startswith("api/") or path in ["health", "languages", "run", "problems", "submissions"]:
                return {"error": "Not found"}
            # Return index.html for UI routes
            with open(index_html) as f:
                from fastapi.responses import HTMLResponse
                return HTMLResponse(content=f.read())
        
        # Mount static files
        app.mount("/static", StaticFiles(directory=root_dir), name="static")

    return app


# Create app instance
app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
