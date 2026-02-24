"""FastAPI application entry point with lifespan management and router registration."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from lims.config import settings
from lims.logging_config import setup_logging, get_logger
from lims.middleware.correlation import CorrelationMiddleware
from lims.api import auth, samples, equipment, tests, reports, personnel, audit, nonconformance, proficiency_testing

logger = get_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application startup and shutdown events.

    Args:
        app: The FastAPI application instance.

    Yields:
        Control to the running application between startup and shutdown.
    """
    setup_logging()
    logger.info("lims_startup", version=settings.app_version)
    yield
    logger.info("lims_shutdown")

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Laboratory Information Management System — ISO/IEC 17025 compliant",
    lifespan=lifespan,
)

app.add_middleware(CorrelationMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:80", "http://localhost"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(samples.router, prefix="/api/v1/samples", tags=["Samples"])
app.include_router(equipment.router, prefix="/api/v1/equipment", tags=["Equipment"])
app.include_router(tests.router, prefix="/api/v1/tests", tags=["Test Execution"])
app.include_router(reports.router, prefix="/api/v1/reports", tags=["Reports"])
app.include_router(personnel.router, prefix="/api/v1/personnel", tags=["Personnel"])
app.include_router(audit.router, prefix="/api/v1/audit", tags=["Audit Trail"])
app.include_router(nonconformance.router, prefix="/api/v1/nonconformances", tags=["Nonconformance"])
app.include_router(proficiency_testing.router, prefix="/api/v1/proficiency-testing", tags=["Proficiency Testing"])

@app.get("/health", tags=["System"])
async def health_check():
    """Return a simple health-check response.

    Returns:
        A dict containing the service status and version.
    """
    return {"status": "healthy", "version": settings.app_version}
