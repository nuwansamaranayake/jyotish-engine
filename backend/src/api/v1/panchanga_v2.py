"""
Panchanga V2 API Endpoints — Muhurtha Support

Three endpoints for daily almanac and auspicious timing:
  GET  /api/v1/panchanga/today    — Daily panchanga for a location
  POST /api/v1/panchanga/compute  — Date range with grid + transitions
  POST /api/v1/panchanga/moment   — Panchanga at a specific datetime
"""

import logging
from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.auth.api_keys import get_optional_api_key
from src.core.panchanga import PanchangaCalculator
from src.core.panchanga.models import PanchangaMomentRequest, PanchangaRangeRequest
from src.core.time_transformer import time_transformer

logger = logging.getLogger(__name__)


def _validate_tz(tz: str) -> str:
    """Validate timezone is a proper IANA name. Raises HTTPException on invalid."""
    try:
        return time_transformer._validate_timezone(tz)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

router = APIRouter(prefix="/panchanga", tags=["panchanga-v2"])


def _get_calculator(ayanamsa: str = "lahiri") -> PanchangaCalculator:
    return PanchangaCalculator(ayanamsa=ayanamsa)


@router.get("/today", status_code=status.HTTP_200_OK)
async def get_today_panchanga(
    lat: float = Query(..., ge=-90, le=90, description="Latitude"),
    lon: float = Query(..., ge=-180, le=180, description="Longitude"),
    tz: str = Query(..., description="IANA timezone, e.g. Asia/Colombo"),
    ayanamsa: str = Query(default="lahiri", description="Ayanamsa system"),
    key_info: dict = Depends(get_optional_api_key),
):
    """
    Daily panchanga for today at the given location.

    Returns full panchanga snapshot: tithi, nakshatra, yoga, karana, vara,
    sunrise/sunset, time segments (rahu kaal, choghadiya, hora, abhijit).

    Cache-friendly: same result for same (date, lat, lon, tz) until next sunrise.
    """
    tz = _validate_tz(tz)
    try:
        calc = _get_calculator(ayanamsa)
        now = datetime.now()
        result = calc.compute_panchanga(now, lat, lon, tz)
        return {"success": True, **result}
    except Exception as e:
        logger.error(f"Panchanga today failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Panchanga computation failed: {str(e)}",
        )


@router.post("/moment", status_code=status.HTTP_200_OK)
async def compute_panchanga_moment(
    request: PanchangaMomentRequest,
    key_info: dict = Depends(get_optional_api_key),
):
    """
    Panchanga snapshot at a specific moment.

    Used for reverse muhurtha (analyzing a past/future time) and
    "is now good?" checks.
    """
    _validate_tz(request.timezone)
    try:
        dt = datetime.fromisoformat(request.datetime)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid datetime format: {request.datetime}",
        )

    try:
        calc = _get_calculator(request.ayanamsa)
        result = calc.compute_panchanga(dt, request.latitude, request.longitude, request.timezone)
        return {"success": True, **result}
    except Exception as e:
        logger.error(f"Panchanga moment failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Panchanga computation failed: {str(e)}",
        )


@router.post("/compute", status_code=status.HTTP_200_OK)
async def compute_panchanga_range(
    request: PanchangaRangeRequest,
    key_info: dict = Depends(get_optional_api_key),
):
    """
    Panchanga timeline for a date range — primary muhurtha data source.

    Returns per-day data (sunrise, sunset, segments, transitions) and
    optionally a time grid with panchanga state at each interval.

    Max range: 30 days.
    """
    _validate_tz(request.timezone)
    try:
        start = date.fromisoformat(request.start_date)
        end = date.fromisoformat(request.end_date)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid date format: {e}",
        )

    if (end - start).days > 30:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum date range is 30 days.",
        )

    if end < start:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="end_date must be >= start_date.",
        )

    try:
        calc = _get_calculator(request.ayanamsa)
        result = calc.compute_panchanga_range(
            start_date=start,
            end_date=end,
            lat=request.latitude,
            lon=request.longitude,
            tz_str=request.timezone,
            resolution_minutes=request.resolution_minutes,
            include_grid=request.include_grid,
            include_planetary_positions=request.include_planetary_positions,
        )
        return {"success": True, **result}
    except Exception as e:
        logger.error(f"Panchanga range failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Panchanga computation failed: {str(e)}",
        )
