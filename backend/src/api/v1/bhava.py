"""
Bhava Chart API Endpoints (V1 Self-Contained)

REST API for Bhava (House) chart calculations.
V1: Self-contained, accepts birth_data only.
"""

from fastapi import APIRouter, HTTPException
from datetime import datetime
import logging

from src.models.bhava_chart import (
    BhavaChartRequest, BhavaChartResponse
)
from src.services.bhava_chart_service import BhavaChartService
from src.core.chart import Chart

logger = logging.getLogger(__name__)


router = APIRouter(prefix="/bhava", tags=["Bhava Charts"])


def _create_chart(birth_data) -> Chart:
    """Helper to create Chart from birth data."""
    # Normalize ISO strings with 'Z' or +00:00
    birth_dt_str = birth_data.birth_datetime.replace('Z', '').replace('+00:00', '')
    birth_dt = datetime.fromisoformat(birth_dt_str)
    if birth_dt.tzinfo is not None:
        birth_dt = birth_dt.replace(tzinfo=None)
    
    return Chart(
        birth_datetime=birth_dt,
        latitude=birth_data.latitude,
        longitude=birth_data.longitude,
        timezone=birth_data.timezone,
        location_name=birth_data.location_name,
        ayanamsa_type=birth_data.ayanamsa_type,
        house_system=birth_data.house_system,
        name=birth_data.name
    )


@router.post("/calculate", response_model=BhavaChartResponse)
async def calculate_bhava_chart(request: BhavaChartRequest):
    """
    Calculate Bhava (House) Chart with strength analysis.
    
    **V1 Self-Contained API**
    - Accepts ONLY `birth_data` (complete birth details)
    - No pre-calculated inputs accepted
    - All calculations performed internally
    
    **House Systems Supported:**
    - `whole_sign`: Traditional Vedic
    - `equal_house`: Equal 30° houses from ascendant (default)
    
    **Returns:**
    - Bhava chart with house cusps and Bhava Madhyas
    - Planetary positions in houses
    - Strength analysis based on proximity to Bhava Madhya
    - Comparison with Rashi (sign) chart
    
    **Example Request:**
    ```json
    {
        "birth_data": {
            "name": "Test Person",
            "birth_datetime": "1990-06-15T14:30:00",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "location_name": "New Delhi",
            "timezone": "Asia/Kolkata"
        },
        "house_system": "equal_house"
    }
    ```
    
    **What is Bhava Chart?**
    Unlike Rashi chart (sign-based), Bhava chart divides the sky into houses
    based on actual ascendant degree. Planets closer to Bhava Madhya (house center)
    have stronger influence on that house's significations.
    
    **Differences from Rashi Chart:**
    - Bhava: Based on ascendant degree (actual cusps)
    - Rashi: Based on sign boundaries (30° fixed)
    - Both are valid and used for different purposes
    """
    try:
        # V1: birth_data is REQUIRED
        if not request.birth_data:
            raise HTTPException(
                status_code=400,
                detail="V1 API requires birth_data. Pre-calculated inputs not accepted."
            )
        
        logger.info(f"Generating Bhava chart for: {request.birth_data.name}")
        
        # Calculate chart
        chart = _create_chart(request.birth_data)
        chart_data = chart.calculate()
        
        ascendant_degree = chart_data['ascendant']
        
        # Convert planetary_positions dict to list format expected by service
        planets = []
        for planet_name, planet_data in chart_data['planetary_positions'].items():
            if planet_name != 'Ascendant':  # Skip Ascendant
                planets.append({
                    'name': planet_name,
                    'longitude': planet_data['longitude'],
                    'retrograde': planet_data.get('is_retrograde', False)
                })
        
        logger.info(f"Calculated ascendant: {ascendant_degree:.2f}°, {len(planets)} planets")
        
        # Calculate Bhava chart
        service = BhavaChartService()
        bhava_chart = service.calculate_bhava_chart(
            ascendant_degree=ascendant_degree,
            planets=planets,
            house_system=request.house_system
        )
        
        # Add v1 metadata
        bhava_chart.metadata = {
            **bhava_chart.metadata,
            'input_type': 'birth_data',
            'api_version': '1.0.0',
            'ascendant_used': ascendant_degree,
            'calculated_at': datetime.utcnow().isoformat() + 'Z'
        }
        
        # Return response
        return BhavaChartResponse(
            chart_id=request.chart_id,
            bhava_chart=bhava_chart,
            comparison_with_rashi={}
        )
        
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Bhava chart calculation error: {e}")
        raise HTTPException(
            status_code=500, 
            detail=f"Bhava chart calculation error: {str(e)}"
        )


@router.get("/reference")
async def get_bhava_reference():
    """
    Get reference information about Bhava charts.
    
    Returns house significations, strength calculation methods,
    and house system descriptions.
    """
    service = BhavaChartService()
    
    return {
        "house_significations": service.HOUSE_SIGNIFICATIONS,
        "sign_lords": service.SIGN_LORDS,
        "house_systems": {
            "whole_sign": {
                "description": "Each house = one complete sign (30°). "
                              "House 1 starts at 0° of ascendant's sign.",
                "tradition": "Traditional Vedic",
                "characteristics": "Simple, dignified, used in classical texts"
            },
            "equal_house": {
                "description": "Each house = 30° starting from exact ascendant degree.",
                "tradition": "Modern Vedic",
                "characteristics": "Precise ascendant placement"
            }
        },
        "strength_calculation": {
            "description": "Planets closer to Bhava Madhya (house midpoint) are stronger",
            "maximum_strength": "At exact Bhava Madhya (15° from cusp)",
            "minimum_strength": "At house cusp boundaries",
            "formula": "strength = 100 - (distance_from_madhya / 15 * 100)"
        },
        "usage": {
            "bhava_chart": "Use for timing of events and house-based dasha predictions",
            "rashi_chart": "Use for inherent nature and character analysis",
            "comparison": "When different, both views are valid for different purposes"
        },
        "api_info": {
            "version": "1.0.0",
            "input": "birth_data only (self-contained)",
            "note": "V1 API does not accept pre-calculated inputs"
        }
    }
