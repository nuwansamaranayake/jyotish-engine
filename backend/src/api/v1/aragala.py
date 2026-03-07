"""
Aragala API Endpoints

REST API for Jaimini system Aragala (Intervention/Obstruction) analysis.
"""

from fastapi import APIRouter, HTTPException, Path
from typing import Dict
from datetime import datetime
import logging

from src.models.aragala import (
    ChartAragala, HouseAragala, PlanetAragala,
    AragalaRequest, HouseAragalaRequest, PlanetAragalaRequest
)
from src.services.aragala_service import AragalaService
from src.core.chart import Chart

logger = logging.getLogger(__name__)


router = APIRouter(prefix="/aragala", tags=["Aragala (Jaimini)"])


@router.post("/analyze", response_model=ChartAragala)
async def analyze_aragala(request: AragalaRequest):
    """
    Analyze Aragala (interventions/obstructions) for entire chart.
    
    **What is Aragala?**
    From Jaimini system - planets in specific houses create interventions:
    - **Subha Aragala**: Benefic support and assistance
    - **Papa Aragala**: Malefic obstruction and hindrance
    - **Virodha**: Opposite positions that cancel Aragala
    
    **Aragala Positions (from reference house):**
    - **2nd house** (Primary): Strongest intervention (3x multiplier)
    - **4th house** (Secondary): Moderate intervention (2x multiplier)
    - **11th house** (Tertiary): Weak intervention (1x multiplier)
    
    **Virodha (Cancellation) from:**
    - **12th house**: Cancels 2nd house Aragala
    - **10th house**: Cancels 4th house Aragala
    - **3rd house**: Cancels 11th house Aragala
    
    **Planet Classification:**
    - **Benefics** (Subha): Jupiter, Venus, Mercury (with benefics)
    - **Malefics** (Papa): Sun, Mars, Saturn, Rahu, Ketu
    - **Neutral**: Moon (depends on paksha)
    
    **Usage:**
    - Understand hidden supports and obstacles
    - Identify helpers and blockers in life areas
    - Timing analysis with Char Dasha
    - Event manifestation prediction
    
    **Request Format:**
    ```json
    {
      "chart_id": "optional_chart_id",
      "planets": {
        "Sun": 5,
        "Moon": 11,
        "Mars": 3,
        "Mercury": 5,
        "Jupiter": 9,
        "Venus": 4,
        "Saturn": 8,
        "Rahu": 2,
        "Ketu": 8
      }
    }
    ```
    
    **Returns:**
    - House-wise Aragala analysis for all 12 houses
    - Net support vs obstruction scores
    - Strongest areas of help and hindrance
    - Actionable insights and recommendations
    """
    try:
        # V1: birth_data is REQUIRED
        if not request.birth_data:
            raise HTTPException(
                status_code=400,
                detail="V1 API requires birth_data. Pre-calculated inputs not accepted."
            )
        
        # Get planet house positions from birth data
        chart = _create_chart(request.birth_data)
        chart_data = chart.calculate()
        
        # Extract planet houses from chart (planets_in_houses is dict[house_num -> list[planet_names]])
        planets = {}
        planets_in_houses = chart_data['houses'].get('planets_in_houses', {})
        for house_number, planet_list in planets_in_houses.items():
            for planet_name in planet_list:
                if planet_name != 'Ascendant':
                    # Ensure house_number is int (it should be from Chart)
                    planets[planet_name] = int(house_number)
        
        service = AragalaService()
        result = service.analyze_chart_aragala(
            planet_houses=planets,
            chart_id=request.chart_id
        )
        
        # Add metadata (defensive: handle unexpected earlier failures)
        _count = len(planets) if 'planets' in locals() and isinstance(planets, dict) else 0
        result.metadata = {
            **result.metadata,
            "api_version": "1.0.0",
            'planets_analyzed': _count,
            'calculated_at': datetime.utcnow().isoformat() + 'Z'
        }
        
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Aragala analysis error: {str(e)}")


@router.post("/house", response_model=HouseAragala)
async def get_house_aragala(request: HouseAragalaRequest):
    """
    Get detailed Aragala analysis for specific house.
    
    Shows which planets are creating interventions on this house
    and whether they're supportive (Subha) or obstructive (Papa).
    
    **Example:**
    Check Aragala on 7th house (marriage/partnerships):
    ```json
    {
      "house_number": 7,
      "planets": {"Sun": 5, "Moon": 11, ...}
    }
    ```
    
    Returns detailed breakdown of:
    - Primary, Secondary, Tertiary Aragala
    - Virodha (cancellation) effects
    - Net strength and overall assessment
    """
    try:
        if request.house_number < 1 or request.house_number > 12:
            raise ValueError("House number must be between 1 and 12")
        
        service = AragalaService()
        result = service._analyze_house_aragala(
            reference_house=request.house_number,
            planet_houses=request.planets
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/planet", response_model=PlanetAragala)
async def get_planet_aragala(request: PlanetAragalaRequest):
    """
    Get Aragala analysis for specific planet.
    
    Shows interventions affecting the house where this planet is placed.
    Useful for understanding support/obstacles for planet's significations.
    
    **Valid Planet Names:**
    - Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu, Ketu
    
    **Example:**
    Check Aragala affecting Venus (relationships):
    ```json
    {
      "planet_name": "Venus",
      "planets": {"Sun": 5, "Moon": 11, ...}
    }
    ```
    
    Returns interpretation of how Aragala affects Venus matters
    (relationships, art, luxury, marriage, etc.)
    """
    valid_planets = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 
                     'Venus', 'Saturn', 'Rahu', 'Ketu']
    
    if request.planet_name not in valid_planets:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid planet name. Must be one of: {', '.join(valid_planets)}"
        )
    
    try:
        service = AragalaService()
        result = service.analyze_planet_aragala(
            planet_name=request.planet_name,
            planet_houses=request.planets,
            chart_id=request.chart_id
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/reference")
async def get_aragala_reference():
    """
    Get complete Aragala reference information.
    
    Returns:
    - Aragala position rules
    - Virodha (cancellation) rules
    - Planet classifications (Benefic/Malefic)
    - Strength calculation methodology
    - Classical text references
    """
    return {
        "aragala_positions": {
            "primary": {
                "house": "2nd from reference",
                "strength_multiplier": 3.0,
                "description": "Strongest intervention",
                "virodha_house": "12th from reference"
            },
            "secondary": {
                "house": "4th from reference",
                "strength_multiplier": 2.0,
                "description": "Moderate intervention",
                "virodha_house": "10th from reference"
            },
            "tertiary": {
                "house": "11th from reference",
                "strength_multiplier": 1.0,
                "description": "Weak intervention",
                "virodha_house": "3rd from reference"
            }
        },
        "planet_classification": {
            "benefics": ["Jupiter", "Venus", "Mercury"],
            "malefics": ["Sun", "Mars", "Saturn", "Rahu", "Ketu"],
            "neutral": ["Moon"],
            "note": "Mercury is benefic when with benefics, Moon depends on paksha (waxing/waning)"
        },
        "strength_calculation": {
            "base": "10 points per planet",
            "multiplier": "3x (primary), 2x (secondary), 1x (tertiary)",
            "virodha_reduction": "Same formula applied to counter-planets",
            "final_strength": "Base × Multiplier - Virodha reduction"
        },
        "interpretation": {
            "subha_aragala": "Benefics create support and assistance",
            "papa_aragala": "Malefics create obstruction and hindrance",
            "virodha": "Planets in opposite position cancel the Aragala",
            "net_strength": "Positive = support, Negative = obstruction"
        },
        "source": "Jaimini Sutras (Classical Vedic Text)",
        "usage": [
            "Understand hidden helpers and blockers",
            "Event manifestation timing",
            "Char Dasha interpretation",
            "Life area vulnerability/strength analysis"
        ]
    }


# Helper functions

def _parse_datetime(datetime_str: str) -> datetime:
    """Parse datetime string with timezone cleanup."""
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
        raise ValueError(f"Invalid datetime format: {datetime_str}")

def _create_chart(birth_data):
    """Create Chart object from birth data request."""
    birth_dt = _parse_datetime(birth_data.birth_datetime)
    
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
