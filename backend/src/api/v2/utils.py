"""
Utility Endpoints

General utility endpoints for the API.
"""

from fastapi import APIRouter, HTTPException, Query
from timezonefinder import TimezoneFinder
from typing import Optional

router = APIRouter(prefix="/utils", tags=["Utils"])

# Initialize timezone finder (singleton pattern)
tf = TimezoneFinder()


@router.get("/timezone")
async def get_timezone(
    latitude: float = Query(..., description="Latitude coordinate", ge=-90, le=90),
    longitude: float = Query(..., description="Longitude coordinate", ge=-180, le=180),
) -> dict:
    """
    Get timezone for given coordinates.
    
    This endpoint uses the timezonefinder library to determine the timezone
    at a specific geographic location. Useful for React frontend location
    autocomplete features.
    
    Args:
        latitude: Latitude coordinate (-90 to 90)
        longitude: Longitude coordinate (-180 to 180)
    
    Returns:
        dict: Timezone information
        
    Example:
        GET /api/v1/utils/timezone?latitude=28.6139&longitude=77.2090
        Response: {"timezone": "Asia/Kolkata", "latitude": 28.6139, "longitude": 77.2090}
    """
    try:
        timezone = tf.timezone_at(lat=latitude, lng=longitude)
        
        if not timezone:
            # Return UTC as fallback for coordinates in ocean or undefined areas
            timezone = "UTC"
            
        return {
            "timezone": timezone,
            "latitude": latitude,
            "longitude": longitude,
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error determining timezone: {str(e)}"
        )


@router.get("/health")
async def utils_health() -> dict:
    """Health check for utility endpoints."""
    return {
        "status": "healthy",
        "service": "utils",
        "timezone_finder": "operational"
    }
