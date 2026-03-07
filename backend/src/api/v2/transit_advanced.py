"""
Advanced Transit API Endpoints - Phase 4

Enterprise-grade endpoints for retrograde schedules, natal comparisons,
significant dates, and event timing with comprehensive error handling.
"""

import logging
import uuid
from datetime import datetime
from typing import Optional, List
from fastapi import APIRouter, HTTPException, Body, Query, Request
from fastapi.responses import JSONResponse

from ...models.transit_extended import (
    RetrogradeScheduleRequest,
    RetrogradeScheduleResponse,
    NatalComparisonRequest,
    NatalComparisonResponse,
    SignificantDatesRequest,
    SignificantDatesResponse,
    TransitApiError,
    PlanetEnum
)
from ...services.transit_analysis_service import TransitAnalysisService


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/transits",
    tags=["Advanced Transits"],
    responses={
        500: {"model": TransitApiError, "description": "Internal Server Error"},
        400: {"model": TransitApiError, "description": "Bad Request"},
        422: {"model": TransitApiError, "description": "Validation Error"}
    }
)


def create_error_response(
    error_type: str,
    message: str,
    status_code: int,
    details: Optional[dict] = None,
    request_id: Optional[str] = None
) -> JSONResponse:
    """
    Create standardized error response.
    
    Args:
        error_type: Type of error
        message: Human-readable error message
        status_code: HTTP status code
        details: Additional error details
        request_id: Request tracking ID
    
    Returns:
        JSON error response
    """
    error = TransitApiError(
        error=error_type,
        message=message,
        details=details or {},
        timestamp=datetime.utcnow().isoformat(),
        request_id=request_id or str(uuid.uuid4())
    )
    
    return JSONResponse(
        status_code=status_code,
        content=error.model_dump()
    )


@router.get(
    "/retrograde-schedule",
    response_model=RetrogradeScheduleResponse,
    summary="Get Retrograde Schedule",
    description="Calculate all retrograde periods for specified planets within a date range",
    responses={
        200: {
            "description": "Successfully calculated retrograde schedule",
            "content": {
                "application/json": {
                    "example": {
                        "query_period": {"start": "2025-01-01", "end": "2025-12-31"},
                        "total_periods": 5,
                        "retrograde_periods": [],
                        "current_retrogrades": ["Jupiter"],
                        "next_retrograde": None
                    }
                }
            }
        }
    }
)
async def get_retrograde_schedule(
    start_date: str = Query(
        ...,
        description="Start date in YYYY-MM-DD format",
        example="2025-01-01"
    ),
    end_date: str = Query(
        ...,
        description="End date in YYYY-MM-DD format",
        example="2025-12-31"
    ),
    planets: Optional[str] = Query(
        None,
        description="Comma-separated planet names (Mercury,Venus,Mars,Jupiter,Saturn)",
        example="Mercury,Venus"
    ),
    ayanamsa: str = Query(
        "lahiri",
        description="Ayanamsa system",
        pattern="^(lahiri|kp|raman|krishnamurti)$"
    ),
    request: Request = None
):
    """
    Calculate retrograde periods for specified planets.
    
    This endpoint provides detailed information about:
    - When each planet goes retrograde
    - Duration of retrograde periods
    - Shadow periods (pre and post retrograde)
    - Zodiac signs involved
    - Interpretations and advice
    
    ## Parameters
    - **start_date**: Beginning of date range
    - **end_date**: End of date range (max 2 years from start)
    - **planets**: Optional filter for specific planets
    - **ayanamsa**: Vedic ayanamsa system
    
    ## Returns
    Complete retrograde schedule with dates, durations, and interpretations
    """
    request_id = str(uuid.uuid4())
    
    try:
        logger.info(
            f"[{request_id}] Retrograde schedule request: "
            f"{start_date} to {end_date}, planets: {planets}"
        )
        
        # Parse and validate request
        planet_list = None
        if planets:
            planet_list = [p.strip() for p in planets.split(",")]
            # Validate planet names
            valid_planets = [p.value for p in PlanetEnum]
            invalid = set(planet_list) - set(valid_planets)
            if invalid:
                return create_error_response(
                    error_type="ValidationError",
                    message=f"Invalid planet names: {invalid}",
                    status_code=400,
                    details={"valid_planets": valid_planets},
                    request_id=request_id
                )
        
        # Create validated request object
        try:
            req_model = RetrogradeScheduleRequest(
                start_date=start_date,
                end_date=end_date,
                planets=planet_list,
                ayanamsa=ayanamsa
            )
        except Exception as e:
            logger.error(f"[{request_id}] Validation error: {e}")
            return create_error_response(
                error_type="ValidationError",
                message=str(e),
                status_code=422,
                request_id=request_id
            )
        
        # Initialize service
        service = TransitAnalysisService(ayanamsa=ayanamsa)
        
        # Parse dates
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        
        # Calculate retrograde schedule
        periods = service.calculate_retrograde_schedule(
            start_date=start_dt,
            end_date=end_dt,
            planets=planet_list
        )
        
        # Get current retrogrades
        current_retrogrades = service.calculate_current_retrogrades(datetime.now())
        current_retrogrades_enum = [PlanetEnum(p) for p in current_retrogrades]
        
        # Find next upcoming retrograde
        next_retrograde = service.find_next_retrograde(
            current_date=datetime.now(),
            planets=planet_list
        )
        
        response = RetrogradeScheduleResponse(
            query_period={"start": start_date, "end": end_date},
            total_periods=len(periods),
            retrograde_periods=periods,
            current_retrogrades=current_retrogrades_enum,
            next_retrograde=next_retrograde
        )
        
        logger.info(
            f"[{request_id}] Successfully calculated {len(periods)} retrograde periods"
        )
        
        return response
    
    except ValueError as e:
        logger.error(f"[{request_id}] Value error: {e}")
        return create_error_response(
            error_type="ValueError",
            message=str(e),
            status_code=400,
            request_id=request_id
        )
    
    except Exception as e:
        logger.error(
            f"[{request_id}] Unexpected error in retrograde schedule: {e}",
            exc_info=True
        )
        return create_error_response(
            error_type="InternalServerError",
            message="An unexpected error occurred while calculating retrograde schedule",
            status_code=500,
            details={"error": str(e)},
            request_id=request_id
        )


@router.post(
    "/natal-comparison",
    response_model=NatalComparisonResponse,
    summary="Compare Transits to Natal Chart",
    description="Analyze how current transits interact with natal chart positions",
    responses={
        200: {"description": "Successfully analyzed natal transit comparison"}
    }
)
async def compare_transits_to_natal(
    request: NatalComparisonRequest = Body(
        ...,
        examples=[{
            "birth_date": "1990-05-15",
            "birth_time": "14:30",
            "birth_lat": 28.7041,
            "birth_lon": 77.1025,
            "transit_date": "2025-12-07",
            "ayanamsa": "lahiri",
            "include_house_analysis": True,
            "include_aspect_strength": True
        }]
    )
):
    """
    Compare current transits to natal chart positions.
    
    Provides comprehensive analysis including:
    - Transit-to-natal Vedic aspects with orbs and strengths
    - House-by-house transit analysis
    - Most active houses
    - Strongest current aspects
    - Overall energy assessment
    - Personalized recommendations
    
    ## Request Body
    - **birth_date**: Birth date (YYYY-MM-DD)
    - **birth_time**: Birth time (HH:MM)
    - **birth_lat**: Birth latitude
    - **birth_lon**: Birth longitude
    - **transit_date**: Date for transit analysis (optional, defaults to today)
    - **ayanamsa**: Ayanamsa system (default: lahiri)
    - **include_house_analysis**: Calculate house transits (default: true)
    - **include_aspect_strength**: Calculate aspect strength scores (default: true)
    - **orb_tolerance**: Maximum orb for aspects in degrees (default: 8.0)
    
    ## Returns
    Detailed natal comparison with aspects, house analysis, and recommendations
    """
    request_id = str(uuid.uuid4())
    
    try:
        logger.info(
            f"[{request_id}] Natal comparison request for birth: "
            f"{request.birth_date} {request.birth_time}"
        )
        
        # Import service
        from ...services.natal_comparison_service import NatalComparisonService
        
        # Initialize service
        service = NatalComparisonService()
        
        # Perform comparison
        result = service.compare_transits_to_natal(request)
        
        logger.info(f"[{request_id}] Natal comparison complete")
        return result
    
    except ValueError as e:
        logger.error(f"[{request_id}] Validation error: {e}")
        return create_error_response(
            error_type="ValueError",
            message=str(e),
            status_code=400,
            request_id=request_id
        )
    
    except Exception as e:
        logger.error(
            f"[{request_id}] Error in natal comparison: {e}",
            exc_info=True
        )
        return create_error_response(
            error_type="InternalServerError",
            message="An unexpected error occurred during natal comparison",
            status_code=500,
            details={"error": str(e)},
            request_id=request_id
        )


@router.get(
    "/sade-sati/check",
    summary="Check Sade Sati Status",
    description="Check if native is currently in Sade Sati and get phase details",
    responses={
        200: {"description": "Successfully checked Sade Sati status"}
    }
)
async def check_sade_sati(
    natal_moon_longitude: float = Query(
        ...,
        description="Natal Moon longitude in degrees (0-360)",
        ge=0,
        lt=360
    ),
    ayanamsa: str = Query("lahiri", description="Ayanamsa system")
):
    """
    Check Sade Sati status (Saturn's 7.5 year cycle).
    
    Sade Sati occurs when Saturn transits 12th, 1st, and 2nd houses from natal Moon.
    This is considered one of the most significant periods in Vedic astrology.
    
    ## Parameters
    - **natal_moon_longitude**: Natal Moon position (0-360 degrees)
    - **ayanamsa**: Ayanamsa system (default: lahiri)
    
    ## Returns
    - Current Sade Sati status (active/inactive)
    - Current phase (Rising/Peak/Setting) if active
    - Phase progress (0-1)
    - All period dates with durations
    - Phase-specific guidance and advice
    """
    request_id = str(uuid.uuid4())
    
    try:
        logger.info(f"[{request_id}] Sade Sati check for Moon at {natal_moon_longitude}°")
        
        # Import service
        from ...services.sade_sati_service import SadeSatiService
        
        # Initialize service
        service = SadeSatiService(ayanamsa=ayanamsa)
        
        # Check Sade Sati
        status = service.check_sade_sati(natal_moon_longitude)
        
        logger.info(
            f"[{request_id}] Sade Sati check complete: active={status.active}"
        )
        
        return status
    
    except ValueError as e:
        logger.error(f"[{request_id}] Validation error: {e}")
        return create_error_response(
            error_type="ValueError",
            message=str(e),
            status_code=400,
            request_id=request_id
        )
    
    except Exception as e:
        logger.error(
            f"[{request_id}] Error checking Sade Sati: {e}",
            exc_info=True
        )
        return create_error_response(
            error_type="InternalServerError",
            message="An unexpected error occurred checking Sade Sati",
            status_code=500,
            details={"error": str(e)},
            request_id=request_id
        )


@router.get(
    "/eclipses",
    summary="Detect Eclipses",
    description="Find all solar and lunar eclipses within a date range",
    responses={
        200: {"description": "Successfully detected eclipses"}
    }
)
async def detect_eclipses(
    start_date: str = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: str = Query(..., description="End date (YYYY-MM-DD)"),
    ayanamsa: str = Query("lahiri", description="Ayanamsa system")
):
    """
    Detect all eclipses (solar and lunar) within date range.
    
    Eclipses in Vedic astrology occur when Sun/Moon align with Rahu/Ketu axis.
    They are considered powerful transformative events.
    
    ## Parameters
    - **start_date**: Start of date range (YYYY-MM-DD)
    - **end_date**: End of date range (YYYY-MM-DD)
    - **ayanamsa**: Ayanamsa system (default: lahiri)
    
    ## Returns
    - List of all eclipses (solar and lunar)
    - Eclipse type, severity, and magnitude
    - Zodiac sign of eclipse
    - Distance from nodes (Rahu/Ketu)
    - Descriptions and interpretations
    """
    request_id = str(uuid.uuid4())
    
    try:
        logger.info(f"[{request_id}] Eclipse detection: {start_date} to {end_date}")
        
        # Parse dates
        from datetime import datetime
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        
        # Import service
        from ...services.eclipse_service import EclipseService
        
        # Initialize service
        service = EclipseService(ayanamsa=ayanamsa)
        
        # Detect eclipses
        eclipses = service.detect_eclipses(start_dt, end_dt)
        
        logger.info(f"[{request_id}] Found {len(eclipses)} eclipses")
        
        return {
            "query_period": {"start": start_date, "end": end_date},
            "total_eclipses": len(eclipses),
            "eclipses": eclipses
        }
    
    except ValueError as e:
        logger.error(f"[{request_id}] Validation error: {e}")
        return create_error_response(
            error_type="ValueError",
            message=str(e),
            status_code=400,
            request_id=request_id
        )
    
    except Exception as e:
        logger.error(
            f"[{request_id}] Error detecting eclipses: {e}",
            exc_info=True
        )
        return create_error_response(
            error_type="InternalServerError",
            message="An unexpected error occurred detecting eclipses",
            status_code=500,
            details={"error": str(e)},
            request_id=request_id
        )


@router.get(
    "/significant-dates",
    response_model=SignificantDatesResponse,
    summary="Get Significant Transit Dates",
    description="Find important dates with sign changes, retrogrades, stations, and conjunctions",
    responses={
        200: {"description": "Successfully found significant dates"}
    }
)
async def get_significant_dates(
    start_date: str = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: str = Query(..., description="End date (YYYY-MM-DD)"),
    planets: Optional[str] = Query(
        None,
        description="Comma-separated planet names (default: Jupiter,Saturn,Rahu,Ketu)"
    ),
    event_types: Optional[str] = Query(
        None,
        description="Comma-separated event types: sign_change,retrograde,station,eclipse,conjunction"
    ),
    ayanamsa: str = Query("lahiri", description="Ayanamsa system")
):
    """
    Find significant transit dates within a date range.
    
    Identifies and categorizes important astrological events:
    - **Sign Changes**: When planets move into new zodiac signs
    - **Retrogrades**: When planets begin or end retrograde motion
    - **Stations**: When planets appear stationary
    - **Eclipses**: Solar and lunar eclipses
    - **Conjunctions**: When planets align
    
    ## Parameters
    - **start_date**: Beginning of date range
    - **end_date**: End of date range
    - **planets**: Filter for specific planets (default: slow-moving planets)
    - **event_types**: Filter for specific event types
    - **ayanamsa**: Vedic ayanamsa system
    
    ## Returns
    - Events organized by date
    - Significance levels (high/medium/low)
    - Impact durations
    - Monthly summaries
    - Most significant dates highlighted
    """
    request_id = str(uuid.uuid4())
    
    try:
        logger.info(
            f"[{request_id}] Significant dates request: "
            f"{start_date} to {end_date}"
        )
        
        # TODO: Implement significant dates logic
        # This will be implemented with SignificantDatesService
        
        return create_error_response(
            error_type="NotImplementedYet",
            message="Significant dates endpoint is under development",
            status_code=501,
            request_id=request_id
        )
    
    except Exception as e:
        logger.error(
            f"[{request_id}] Error in significant dates: {e}",
            exc_info=True
        )
        return create_error_response(
            error_type="InternalServerError",
            message="An unexpected error occurred finding significant dates",
            status_code=500,
            details={"error": str(e)},
            request_id=request_id
        )


# Health check endpoint for monitoring
@router.get(
    "/health",
    summary="Health Check",
    description="Check if transit analysis service is operational"
)
async def health_check():
    """
    Health check endpoint for monitoring service availability.
    
    Returns service status and Swiss Ephemeris availability.
    """
    try:
        import swisseph as swe
        
        # Test ephemeris calculation
        jd = swe.julday(2025, 1, 1, 12.0)
        swe.calc_ut(jd, swe.SUN, swe.FLG_SIDEREAL)
        
        return {
            "status": "healthy",
            "service": "transit-analysis",
            "timestamp": datetime.utcnow().isoformat(),
            "ephemeris": "available"
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "service": "transit-analysis",
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(e)
            }
        )
