"""
Shadbala API Endpoints (V1 Self-Contained)

REST API for Shadbala (Six-fold Planetary Strength) analysis.
V1: Self-contained, calculates chart internally.
"""

from fastapi import APIRouter, HTTPException, Query
from datetime import datetime
from typing import Optional
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/shadbala", tags=["Shadbala"])


@router.post("/calculate")
async def calculate_shadbala(
    name: str = Query("User", description="Person's name"),
    birth_datetime: str = Query(..., description="ISO format datetime (e.g., 1990-01-15T08:30:00)"),
    latitude: float = Query(..., ge=-90, le=90, description="Birth latitude"),
    longitude: float = Query(..., ge=-180, le=180, description="Birth longitude"),
    timezone: str = Query(..., description="IANA timezone (e.g., Asia/Colombo)"),
):
    """
    Calculate Shadbala (six-fold planetary strength) for a birth chart.

    **V1 Self-Contained API**
    - Calculates chart and Shadbala internally
    - No pre-calculated inputs needed
    - Requires only birth data

    Returns strength analysis for all 7 classical planets (Sun through Saturn).
    """
    try:
        from src.services.comprehensive_chart_service import ShadbalaCalculator, ComprehensiveChartService
        from src.core.planets import PlanetCalculator
        from src.core.houses import HouseCalculator

        # Parse datetime
        try:
            dt = datetime.fromisoformat(birth_datetime)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid datetime format: {birth_datetime}")

        # Use the comprehensive chart service to generate chart + shadbala
        service = ComprehensiveChartService()
        chart_data = await service.generate_comprehensive_chart(
            name=name,
            birth_datetime=dt,
            latitude=latitude,
            longitude=longitude,
            timezone=timezone,
        )

        # Extract shadbala from comprehensive chart
        if hasattr(chart_data, 'shadbala') and chart_data.shadbala:
            return {
                "success": True,
                "name": name,
                "shadbala": chart_data.shadbala.dict() if hasattr(chart_data.shadbala, 'dict') else chart_data.shadbala,
            }
        else:
            return {
                "success": True,
                "name": name,
                "shadbala": None,
                "message": "Shadbala calculation not yet fully implemented in standalone mode. Use /api/v1/comprehensive/chart for full chart data including Shadbala.",
            }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Shadbala calculation error: {e}")
        raise HTTPException(status_code=500, detail=f"Shadbala calculation failed: {str(e)}")
