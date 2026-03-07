"""
Jyotish Engine - Main Application

FastAPI application entry point with API routes, middleware, and startup/shutdown handlers.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.config.settings import settings

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.

    Handles:
    - Configuration validation
    - Swiss Ephemeris initialization
    - Cleanup on shutdown
    """
    logger.info("Starting Jyotish Engine...")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Debug Mode: {settings.debug}")
    logger.info(f"Ephemeris Path: {settings.ephemeris_path}")

    # Validate production configuration
    try:
        settings.validate_production_config()
        logger.info("Production configuration validated")
    except ValueError as e:
        logger.error(f"Production configuration validation failed: {e}")
        raise

    logger.info("Jyotish Engine started successfully (stateless mode)")

    yield

    # Shutdown
    logger.info("Shutting down Jyotish Engine...")
    logger.info("Shutdown complete")


# Create FastAPI application
app = FastAPI(
    title="Jyotish Engine — Vedic Astrology Calculation API",
    description=(
        "Open-source Vedic astrology calculation engine. "
        "Computes natal charts, divisional charts (D1-D60), dashas, transits, panchanga, "
        "Jaimini astrology, KP astrology, Nadi astrology, Ashtakavarga, Varshaphal, and more."
    ),
    version="1.0.0",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    openapi_url=f"{settings.api_v2_prefix}/openapi.json" if settings.debug else None,
    lifespan=lifespan,
)

# Add CORS middleware with enhanced settings for file downloads
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
    expose_headers=["Content-Disposition", "Content-Length"]  # For file downloads
)


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint for monitoring and container orchestration.
    
    Returns:
        dict: Service health status
    """
    return {
        "status": "healthy",
        "service": "jyotish-engine",
        "version": "1.0.0",
        "environment": settings.environment,
    }


# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint with API information.
    
    Returns:
        dict: API welcome message and details
    """
    return {
        "message": "Welcome to Jyotish Engine API",
        "version": "1.0.0",
        "docs": "/docs" if settings.debug else "Documentation disabled in production",
        "health": "/health",
    }


# Handle OPTIONS preflight requests explicitly
from fastapi import Request
from fastapi.responses import Response

@app.options("/{path:path}")
async def options_handler(request: Request, path: str):
    """Handle CORS preflight OPTIONS requests."""
    return Response(
        status_code=200,
        headers={
            "Access-Control-Allow-Origin": request.headers.get("origin", "*"),
            "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type, X-API-Key, Authorization",
            "Access-Control-Max-Age": "3600",
        }
    )


# Include V1 API routers (Production - birth_data only, self-contained)
from src.api.v1 import (
    charts, dashas, divisional, comprehensive,
    ashtakavarga, transits, yogas, matching, varshaphal, kp, nadi,
    mrityu_bhaga, aragala, marriage_analysis, panchang, karakamsha,
    bhava, dagdha_lagna, shadbala
)
from src.api.v1 import nandi_nadi_api as nandi_nadi
from src.api.v1 import jaimini_api, wealth_api, career_api
from src.api.v1 import showcase
from src.api.v1 import panchanga_v2

# V2 routers (utilities only - no production features)
from src.api.v2 import (
    utils, transit_advanced,
)

# V1 Production endpoints (birth_data only, api_version 1.0.0)
app.include_router(charts.router, prefix="/api/v1")
app.include_router(dashas.router, prefix="/api/v1")
app.include_router(divisional.router, prefix="/api/v1")
app.include_router(comprehensive.router, prefix="/api/v1")
app.include_router(ashtakavarga.router, prefix="/api/v1")
app.include_router(transits.router, prefix="/api/v1")
app.include_router(yogas.router, prefix="/api/v1")
# DEPRECATED: Higher-level analysis endpoints (keep for backward compatibility)
app.include_router(matching.router, prefix="/api/v1", deprecated=True)
app.include_router(marriage_analysis.router, prefix="/api/v1", deprecated=True)
app.include_router(wealth_api.router, prefix="/api/v1", deprecated=True)
app.include_router(career_api.router, prefix="/api/v1", deprecated=True)

# Active v1 endpoints (all self-contained production APIs)
app.include_router(varshaphal.router, prefix="/api/v1")
app.include_router(kp.router, prefix="/api/v1")
app.include_router(nadi.router, prefix="/api/v1")
app.include_router(mrityu_bhaga.router, prefix="/api/v1")
app.include_router(aragala.router, prefix="/api/v1")
app.include_router(panchang.router, prefix="/api/v1")
app.include_router(nandi_nadi.router, prefix="/api/v1")
app.include_router(jaimini_api.router, prefix="/api/v1")
app.include_router(showcase.router, prefix="/api/v1")
app.include_router(bhava.router, prefix="/api/v1")  # Self-contained v1 API
app.include_router(dagdha_lagna.router, prefix="/api/v1")  # Self-contained v1 API
app.include_router(karakamsha.router, prefix="/api/v1")
app.include_router(shadbala.router, prefix="/api/v1")  # Self-contained v1 API
app.include_router(panchanga_v2.router, prefix="/api/v1")  # Panchanga V2 + Muhurtha support

# V2 endpoints (utilities ONLY - NO production features)
app.include_router(utils.router, prefix=settings.api_v2_prefix)
app.include_router(transit_advanced.router, prefix=settings.api_v2_prefix)

# TODO: Include remaining API routers
# from src.api.v1 import predictions, prime_path_hr, admin
# app.include_router(predictions.router, prefix=settings.api_v1_prefix, tags=["Predictions"])
# if settings.enable_hr_module:
#     app.include_router(prime_path_hr.router, prefix=settings.api_v1_prefix, tags=["Prime Path HR"])
# if settings.enable_admin_endpoints:
#     app.include_router(admin.router, prefix=settings.api_v1_prefix, tags=["Admin"])


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """
    Global exception handler for unhandled errors.
    
    Args:
        request: The request that caused the exception
        exc: The exception that was raised
        
    Returns:
        JSONResponse: Error response
    """
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    if settings.debug:
        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal Server Error",
                "detail": str(exc),
                "type": type(exc).__name__,
            },
        )
    
    return JSONResponse(
        status_code=500,
        content={"error": "Internal Server Error", "detail": "An unexpected error occurred"},
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "src.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload and settings.is_development,
        workers=1 if settings.reload else settings.workers,
        log_level=settings.log_level.lower(),
    )
