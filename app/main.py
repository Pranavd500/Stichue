"""FastAPI application factory and setup."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.logging import configure_logging, get_logger
from app.api import health, languages, run, problems, submissions
<<<<<<< HEAD
=======
# Import models to register them with Base
from app.models import Problem, TestCase, Submission, SubmissionResult
from app.db import Base, engine
>>>>>>> dba7a3177cd1db7a9c3996261f222030ce08c89a

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager."""
    # Startup
    logger.info("app_startup", version=settings.app_version)
    configure_logging(debug=settings.debug)
    
<<<<<<< HEAD
=======
    # Create database tables
    Base.metadata.create_all(bind=engine)
    logger.info("database_tables_created")
    
>>>>>>> dba7a3177cd1db7a9c3996261f222030ce08c89a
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

    return app


# Create app instance
app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
