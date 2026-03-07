"""
Bhava Chart API Endpoints

REST API for Bhava (House) chart calculations.
"""

from fastapi import APIRouter, HTTPException
from typing import Optional
from datetime import datetime
import logging

from src.models.bhava_chart import (
    BhavaChartRequest, BhavaChartResponse, HouseSystem
)
from src.services.bhava_chart_service import BhavaChartService
from src.core.chart import Chart

logger = logging.getLogger(__name__)


router = APIRouter(prefix="/bhava", tags=["Bhava Charts"])


def _create_chart(birth_data) -> Chart:
    """Helper to create Chart from birth data."""
    from datetime import datetime
    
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
    
    **Input Options:**
    - **Option A (Self-Contained):** Provide `birth_data` with complete birth details
    - **Option B (Pre-Calculated):** Provide `ascendant_degree` and `planets`
    
    **House Systems Supported:**
    - `whole_sign`: Traditional Vedic
    - `equal_house`: Equal 30° houses from ascendant (default)
    - `porphyry`: Porphyry system (Western) - Coming soon
    - `placidus`: Placidus system (Western) - Coming soon
    
    **Returns:**
    - Bhava chart with house cusps and Bhava Madhyas
    - Planetary positions in houses
    - Strength analysis based on proximity to Bhava Madhya
    - Comparison with Rashi (sign) chart
    
    **Example Request (Option A):**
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
    
    **Example Request (Option B):**
    ```json
    {
        "ascendant_degree": 45.5,
        "planets": {
            "Sun": {"longitude": 60.2},
            "Moon": {"longitude": 120.5}
        },
        "house_system": "equal_house"
    }
    ```
    """
    try:
        # Get ascendant and planetary positions
        if request.birth_data:
            logger.info(f"Generating chart for Bhava: {request.birth_data.name}")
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
            
            input_type = "birth_data"
            logger.info(f"Extracted ascendant: {ascendant_degree:.2f}°, {len(planets)} planets")
        else:
            logger.info("Using pre-calculated ascendant and planets")
            ascendant_degree = request.ascendant_degree
            planets = request.planets
            input_type = "pre_calculated"
        
        service = BhavaChartService()
        
        # Calculate Bhava chart (existing logic)
        bhava_chart = service.calculate_bhava_chart(
            ascendant_degree=ascendant_degree,
            planets=planets,
            house_system=request.house_system
        )
        
        # Add metadata
        bhava_chart.metadata = {
            **bhava_chart.metadata,
            'input_type': input_type,
            'api_version': '3.0.0',
            'ascendant_used': ascendant_degree,
            'calculated_at': datetime.utcnow().isoformat() + 'Z'
        }
        
        # TODO: Compare with Rashi if chart_id provided
        comparison = {}
        
        return BhavaChartResponse(
            chart_id=request.chart_id,
            bhava_chart=bhava_chart,
            comparison_with_rashi=comparison
        )
        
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
        }
    }
