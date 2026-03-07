"""
Panchang API Endpoints

Provides REST API endpoints for Panchang (Daily Hindu Almanac) calculations including:
- Tithi (Lunar day)
- Nakshatra (Constellation)
- Yoga (Combination)
- Karana (Half-tithi)
- Vara (Weekday)
- Sunrise/Sunset and Moonrise/Moonset
- Inauspicious periods (Rahukala, Gulikakala, Yamaghanta)
- Auspiciousness analysis
"""

from fastapi import APIRouter, HTTPException, status, Depends
from datetime import datetime
from typing import Dict, Any
import logging

from src.models.panchang import PanchangRequest, BirthDataRequest
from src.vedic.panchanga_enhanced import EnhancedPanchanga
from src.auth.api_keys import get_optional_api_key

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/panchang", tags=["panchang"])


def _parse_datetime(datetime_str: str) -> datetime:
    """
    Parse datetime string to datetime object.
    
    Args:
        datetime_str: ISO 8601 format or standard datetime string
        
    Returns:
        Naive datetime object
    """
    # Remove timezone info to create naive datetime
    clean_str = datetime_str.replace('Z', '').replace('+00:00', '')
    
    try:
        if 'T' in clean_str:
            dt = datetime.fromisoformat(clean_str)
        else:
            dt = datetime.strptime(clean_str, '%Y-%m-%d %H:%M:%S')
        
        # Ensure naive datetime
        if dt.tzinfo is not None:
            dt = dt.replace(tzinfo=None)
        
        return dt
    except Exception as e:
        logger.error(f"Failed to parse datetime '{datetime_str}': {e}")
        raise ValueError(f"Invalid datetime format: {datetime_str}")


def _create_panchang_data(
    birth_data: BirthDataRequest,
    calculation_date: str = None
) -> Dict[str, Any]:
    """
    Generate panchang from birth data.
    
    Args:
        birth_data: Birth data request
        calculation_date: Optional specific date for calculation
        
    Returns:
        Complete panchang data dictionary
    """
    try:
        # Parse birth datetime
        birth_dt = _parse_datetime(birth_data.birth_datetime)
        
        # Use calculation_date if provided, else birth_date
        if calculation_date:
            calc_dt = _parse_datetime(calculation_date)
        else:
            calc_dt = birth_dt
        
        logger.info(
            f"Calculating panchang for {birth_data.name} at "
            f"{birth_data.location_name} on {calc_dt.strftime('%Y-%m-%d %H:%M:%S')}"
        )
        
        # Initialize Enhanced Panchanga calculator
        panchanga = EnhancedPanchanga()
        
        # Calculate complete panchanga with timezone
        result = panchanga.calculate_complete_panchanga(
            date=calc_dt,
            latitude=birth_data.latitude,
            longitude=birth_data.longitude,
            timezone_str=birth_data.timezone,
            ayanamsa_type=birth_data.ayanamsa_type
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Error generating panchang: {e}", exc_info=True)
        raise ValueError(f"Failed to generate panchang: {str(e)}")


@router.post("/calculate", status_code=status.HTTP_200_OK)
async def calculate_panchang(
    request: PanchangRequest,
    key_info: dict = Depends(get_optional_api_key)
):
    """
    Calculate Panchang (Daily Hindu Almanac).
    
    This endpoint performs a complete panchang calculation including:
    - **Tithi**: Lunar day (1-30) with paksha (Shukla/Krishna), balance, and ruling deity
    - **Nakshatra**: Constellation (1-27) with pada, lord, deity, gana classification
    - **Yoga**: Combination of Sun and Moon (1-27 yogas)
    - **Karana**: Half-tithi period (11 karanas)
    - **Vara**: Weekday with ruling planet
    - **Sun Timings**: Sunrise, sunset, day duration
    - **Moon Timings**: Moonrise, moonset (if enabled)
    - **Inauspicious Periods**: Rahukala, Gulikakala, Yamaghanta
    - **Auspiciousness Analysis**: Overall day quality with recommendations
    
    **Authentication**: Optional API key (JE_CLIENT_ or JE_ADMIN_)
    
    Args:
        request: Birth data and panchang calculation preferences
        
    Returns:
        Complete panchang data with all elements and optional features
        
    Raises:
        HTTPException: If calculation fails
        
    Example Request:
        ```json
        {
          "birth_data": {
            "name": "John Doe",
            "birth_datetime": "1990-06-15T14:30:00",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "location_name": "New Delhi, India",
            "timezone": "Asia/Kolkata",
            "ayanamsa_type": "LAHIRI"
          },
          "calculation_date": "2026-01-29T12:00:00",
          "include_muhurta": true,
          "include_rahukala": true,
          "include_yamaghanta": true,
          "include_moon_timings": true
        }
        ```
    
    Example Response:
        ```json
        {
          "success": true,
          "tithi": {
            "number": 5,
            "name": "Panchami",
            "paksha": "Shukla",
            "lord": "Moon",
            "deity": "Naga",
            "balance_percentage": 45.2
          },
          "nakshatra": {
            "number": 4,
            "name": "Rohini",
            "pada": 2,
            "lord": "Moon",
            "deity": "Brahma",
            "gana": "Manushya"
          },
          "vara": {
            "sanskrit": "Budha",
            "english": "Wednesday",
            "lord": "Mercury"
          },
          "sunrise": "06:45",
          "sunset": "18:12",
          "metadata": {
            "api_version": "1.0.0",
            "module": "panchang",
            "calculation_date": "2026-01-29T12:00:00",
            "location": "New Delhi, India"
          }
        }
        ```
    """
    try:
        logger.info(f"Starting dual panchang calculation for {request.birth_data.name}")
        
        # Calculate BIRTH panchang (at birth time, minimal fields)
        birth_panchang_data = _create_panchang_data(
            birth_data=request.birth_data,
            calculation_date=None  # Use birth datetime
        )
        
        # Calculate TODAY's panchang (current date, full fields)
        # Use calculation_date if provided, otherwise use current datetime
        today_panchang_data = _create_panchang_data(
            birth_data=request.birth_data,
            calculation_date=request.calculation_date
        )
        
        # Build BIRTH PANCHANG response (minimal - only essential elements)
        birth_panchang = {
            "tithi": birth_panchang_data["tithi"],
            "nakshatra": birth_panchang_data["nakshatra"],
            "yoga": birth_panchang_data["yoga"],
            "karana": birth_panchang_data["karana"],
            "vara": birth_panchang_data["vara"],
            "ritu": birth_panchang_data.get("ritu", {"name": "N/A"}),
            "masa": birth_panchang_data.get("masa", {"name": "N/A"}),
            "date": birth_panchang_data["date"]
        }
        
        # Build TODAY'S PANCHANG response (full - all fields)
        todays_panchang = {
            "tithi": today_panchang_data["tithi"],
            "nakshatra": today_panchang_data["nakshatra"],
            "yoga": today_panchang_data["yoga"],
            "karana": today_panchang_data["karana"],
            "vara": today_panchang_data["vara"],
            "paksha": today_panchang_data["tithi"]["paksha"],
            "gana": today_panchang_data["nakshatra"]["gana"],
            "sunrise": today_panchang_data["sun_timings"]["sunrise"],
            "sunset": today_panchang_data["sun_timings"]["sunset"],
            "sun_timings": today_panchang_data["sun_timings"],
            "auspicious_info": today_panchang_data["auspicious_info"],
            "date": today_panchang_data["date"]
        }
        
        # Optional: Moon timings (only for today's panchang)
        if request.include_moon_timings:
            todays_panchang["moon_timings"] = today_panchang_data["moon_timings"]
        
        # Optional: Inauspicious periods (only for today's panchang)
        if request.include_rahukala or request.include_yamaghanta:
            inauspicious = today_panchang_data["inauspicious_periods"]
            
            if request.include_rahukala:
                todays_panchang["rahukala"] = inauspicious["rahukala"]
                todays_panchang["gulikakala"] = inauspicious["gulikakala"]
            
            if request.include_yamaghanta:
                todays_panchang["yamaghanta"] = inauspicious["yamaghanta"]
        
        # Optional: Abhijit Muhurta (only for today's panchang)
        if request.include_muhurta:
            abhijit = today_panchang_data.get("abhijit_muhurta", {})
            todays_panchang["abhijit_muhurta"] = abhijit
        
        # Build final response with both panchangs
        result = {
            "success": True,
            "birth_panchang": birth_panchang,
            "todays_panchang": todays_panchang,
            "metadata": {
                "api_version": "1.0.0",
                "module": "panchang",
                "birth_date": request.birth_data.birth_datetime,
                "calculation_date": request.calculation_date,
                "location": request.birth_data.location_name,
                "timezone": request.birth_data.timezone,
                "ayanamsa": today_panchang_data["ayanamsa"]
            }
        }
        
        logger.info(
            f"Dual panchang calculation completed successfully for {request.birth_data.name}"
        )
        
        return result
        
    except ValueError as e:
        logger.error(f"Validation error in panchang calculation: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Panchang calculation error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Panchang calculation failed. Please check your input data."
        )


@router.get("/health", status_code=status.HTTP_200_OK)
async def panchang_health():
    """
    Health check endpoint for Panchang module.
    
    Returns:
        Module status and version information
    """
    return {
        "status": "healthy",
        "module": "panchang",
        "api_version": "1.0.0",
        "features": [
            "Tithi calculation",
            "Nakshatra calculation",
            "Yoga calculation",
            "Karana calculation",
            "Vara (weekday)",
            "Sunrise/Sunset",
            "Moonrise/Moonset",
            "Rahukala/Gulikakala",
            "Yamaghanta",
            "Auspiciousness analysis"
        ]
    }
