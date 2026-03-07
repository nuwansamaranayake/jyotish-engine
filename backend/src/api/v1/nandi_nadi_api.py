"""
Nandi Nadi API Endpoints

Provides REST API endpoints for Nandi Nadi astrology analysis including:
- Cardinal Cross: Directional planet grouping and relationships
- Planetary Progressions: Age-based timing calculations
"""

from fastapi import APIRouter, HTTPException, status, Depends
from datetime import datetime, date
from typing import Dict, Any, List
import logging

from src.models.nandi_nadi_models import NandiNadiRequest, BirthDataRequest
from src.core.chart import Chart
from src.vedic.nandi_nadi import calculate_cardinal_cross, calculate_all_progressions
from src.auth.api_keys import get_optional_api_key

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/nandi-nadi", tags=["nandi-nadi"])


def _parse_datetime(datetime_str: str) -> datetime:
    """Parse datetime string to datetime object."""
    clean_str = datetime_str.replace('Z', '').replace('+00:00', '')
    
    try:
        if 'T' in clean_str:
            dt = datetime.fromisoformat(clean_str)
        else:
            dt = datetime.strptime(clean_str, '%Y-%m-%d %H:%M:%S')
        
        if dt.tzinfo is not None:
            dt = dt.replace(tzinfo=None)
        
        return dt
    except Exception as e:
        logger.error(f"Failed to parse datetime '{datetime_str}': {e}")
        raise ValueError(f"Invalid datetime format: {datetime_str}")


def _create_nandi_nadi_data(
    birth_data: BirthDataRequest,
    include_cardinal_cross: bool = True,
    include_progressions: bool = True,
    current_age: int = None
) -> Dict[str, Any]:
    """Generate Nandi Nadi analysis from birth data."""
    try:
        birth_dt = _parse_datetime(birth_data.birth_datetime)
        
        logger.info(
            f"Calculating Nandi Nadi for {birth_data.name} at "
            f"{birth_data.location_name} on {birth_dt.strftime('%Y-%m-%d %H:%M:%S')}"
        )
        
        # Generate chart
        chart = Chart(
            birth_datetime=birth_dt,
            latitude=birth_data.latitude,
            longitude=birth_data.longitude,
            timezone=birth_data.timezone,
            location_name=birth_data.location_name,
            ayanamsa_type=birth_data.ayanamsa_type or "LAHIRI",
            house_system="W",
            name=birth_data.name
        )
        
        chart_data = chart.calculate()
        result = {"success": True}
        
        # Cardinal Cross Analysis
        if include_cardinal_cross:
            planets_list = []
            for planet_name, planet_data in chart_data["planetary_positions"].items():
                if planet_name not in ["Ascendant", "MC"]:  # Skip angles
                    planets_list.append({
                        "name": planet_name,
                        "sign": planet_data["rashi"]["rashi_name"],
                        "longitude": planet_data["longitude"]
                    })
            
            cardinal_result = calculate_cardinal_cross(planets_list)
            
            result["cardinal_cross"] = {
                "direction_groups": cardinal_result.direction_groups,
                "trinal_conjunctions": cardinal_result.trinal_conjunctions,
                "opposite_aspects": cardinal_result.opposite_aspects,
                "approaching_planets": cardinal_result.approaching_planets
            }
        
        # Progressions Analysis
        if include_progressions:
            # Calculate current age
            if current_age is None:
                birth_date = birth_dt.date()
                today = date.today()
                age = (today - birth_date).days / 365.25
                current_age = int(age)
            
            # Prepare natal planets for progression
            natal_planets = {}
            for planet in ["Jupiter", "Saturn", "Rahu", "Ketu"]:
                if planet in chart_data["planetary_positions"]:
                    natal_planets[planet] = {
                        "house": chart_data["planetary_positions"][planet]["house"],
                        "sign": chart_data["planetary_positions"][planet]["rashi"]["rashi_name"]
                    }
            
            progressions = calculate_all_progressions(
                natal_planets=natal_planets,
                birth_date=birth_dt.date(),
                current_date=date.today()
            )
            
            result["progressions"] = {
                planet: {
                    "natal_house": prog.natal_house,
                    "natal_sign": prog.natal_sign,
                    "progressed_house": prog.progressed_house,
                    "progressed_sign": prog.progressed_sign,
                    "current_cycle": prog.current_cycle,
                    "years_into_cycle": prog.years_into_cycle,
                    "direction": prog.direction,
                    "interpretation": prog.interpretation
                }
                for planet, prog in progressions.items()
            }
            
            result["current_age"] = current_age
        
        return result
        
    except Exception as e:
        logger.error(f"Error generating Nandi Nadi analysis: {e}", exc_info=True)
        raise ValueError(f"Failed to generate Nandi Nadi analysis: {str(e)}")


@router.post("/analyze", status_code=status.HTTP_200_OK)
async def analyze_nandi_nadi(
    request: NandiNadiRequest,
    key_info: dict = Depends(get_optional_api_key)
):
    """
    Analyze Nandi Nadi astrology techniques.
    
    This endpoint performs Nandi Nadi analysis including:
    - **Cardinal Cross**: Groups planets by direction (Fire/East, Earth/South, Air/West, Water/North)
      * Trinal Conjunctions: Planets in same element combine energies
      * Opposite Aspects: Planets in opposing directions create mutual influence
      * Degree Analysis: Shows which planets approach/absorb others
    
    - **Planetary Progressions**: Age-based timing system
      * Jupiter: 12-year cycles (forward motion)
      * Saturn: 30-year cycles (forward motion)
      * Rahu/Ketu: 18.5-year cycles (BACKWARD motion)
      * Shows current progressed house and cycle number
    
    **Authentication**: Optional API key (JE_CLIENT_ or JE_ADMIN_)
    
    Args:
        request: Birth data and analysis preferences
        
    Returns:
        Complete Nandi Nadi analysis with cardinal cross and progressions
        
    Raises:
        HTTPException: If calculation fails
    """
    try:
        logger.info(f"Starting Nandi Nadi analysis for {request.birth_data.name}")
        
        # Generate Nandi Nadi analysis
        result = _create_nandi_nadi_data(
            birth_data=request.birth_data,
            include_cardinal_cross=request.include_cardinal_cross,
            include_progressions=request.include_progressions,
            current_age=request.current_age
        )
        
        # Add metadata
        result["metadata"] = {
            "api_version": "1.0.0",
            "module": "nandi_nadi",
            "person": request.birth_data.name,
            "location": request.birth_data.location_name
        }
        
        logger.info(
            f"Nandi Nadi analysis completed successfully for {request.birth_data.name}"
        )
        
        return result
        
    except ValueError as e:
        logger.error(f"Validation error in Nandi Nadi analysis: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Nandi Nadi analysis error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Nandi Nadi analysis failed. Please check your input data."
        )


@router.get("/health", status_code=status.HTTP_200_OK)
async def nandi_nadi_health():
    """
    Health check endpoint for Nandi Nadi module.
    
    Returns:
        Module status and version information
    """
    return {
        "status": "healthy",
        "module": "nandi_nadi",
        "api_version": "1.0.0",
        "features": [
            "Cardinal Cross analysis",
            "Directional planet grouping",
            "Trinal conjunctions",
            "Opposite aspects",
            "Jupiter progressions",
            "Saturn progressions",
            "Rahu/Ketu progressions"
        ]
    }
