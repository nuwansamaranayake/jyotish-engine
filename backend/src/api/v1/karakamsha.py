"""
Karakamsha Chart API Endpoints

REST API for Karakamsha (Soul's Purpose) chart calculations.
Karakamsha is the Navamsha position of the Atmakaraka planet.
"""

from fastapi import APIRouter, HTTPException
from typing import Optional
from datetime import datetime
import logging

from src.models.bhava_chart import BirthDataRequest
from src.models.comprehensive_chart import KarakamshaChart
from src.services.karakamsha_service import KarakamshaService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/karakamsha", tags=["Karakamsha"])


def _create_chart_from_birth_data(birth_data: BirthDataRequest):
    """Helper to parse birth data and create chart."""
    # Normalize ISO strings with 'Z' or timezone info
    birth_dt_str = birth_data.birth_datetime.replace('Z', '').replace('+00:00', '')
    if 'T' in birth_dt_str:
        birth_dt = datetime.fromisoformat(birth_dt_str)
    else:
        birth_dt = datetime.strptime(birth_dt_str, '%Y-%m-%d %H:%M:%S')
    
    if birth_dt.tzinfo is not None:
        birth_dt = birth_dt.replace(tzinfo=None)
    
    return birth_dt


@router.post("/calculate", response_model=KarakamshaChart)
async def calculate_karakamsha(birth_data: BirthDataRequest):
    """
    Calculate Karakamsha (Soul's Purpose) Chart.
    
    Karakamsha is the Navamsha (D9) position of the Atmakaraka planet.
    It shows the soul's desires, spiritual path, and life purpose.
    
    **What is Karakamsha?**
    - The sign where Atmakaraka (highest degree planet) falls in Navamsha
    - Used as an alternate ascendant to analyze soul's journey
    - Key technique in Jaimini astrology
    
    **What is Atmakaraka?**
    - Planet with highest longitude (degree) in the birth chart
    - Represents soul's deepest desires and karmic purpose
    - Among: Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn
    
    **Input:** Birth data (name, datetime, location, timezone)
    
    **Returns:**
    - Karakamsha Lagna (sign)
    - Atmakaraka information (planet, positions in D1 and D9)
    - All 7 Charakarakas (Jaimini significators)
    - Planetary positions relative to Karakamsha Lagna
    
    **Example Request:**
    ```json
    {
      "name": "John Doe",
      "birth_datetime": "1990-06-15T14:30:00",
      "latitude": 28.6139,
      "longitude": 77.2090,
      "location_name": "New Delhi",
      "timezone": "Asia/Kolkata",
      "ayanamsa_type": "LAHIRI",
      "house_system": "W"
    }
    ```
    """
    try:
        logger.info(f"Calculating Karakamsha for: {birth_data.name}")
        
        # Parse birth datetime
        birth_dt = _create_chart_from_birth_data(birth_data)
        
        # Calculate Karakamsha using shared service
        service = KarakamshaService()
        karakamsha_data = service.calculate_from_birth_data(
            birth_datetime=birth_dt,
            latitude=birth_data.latitude,
            longitude=birth_data.longitude,
            timezone=birth_data.timezone,
            location_name=birth_data.location_name,
            ayanamsa_type=birth_data.ayanamsa_type,
            name=birth_data.name
        )
        
        # Convert to Pydantic model for response validation
        from src.models.comprehensive_chart import (
            KarakamshaLagna, AtmakarakaInfo,
            CharakarakaInfo, KarakamshaPlanetPosition
        )
        
        karakamsha_lagna = KarakamshaLagna(
            sign_number=karakamsha_data['karakamsha_lagna']['sign_number'],
            sign_name=karakamsha_data['karakamsha_lagna']['sign_name'],
            longitude=karakamsha_data['karakamsha_lagna']['longitude']
        )
        
        atmakaraka = AtmakarakaInfo(
            planet=karakamsha_data['atmakaraka']['planet'],
            longitude=karakamsha_data['atmakaraka']['longitude'],
            degree_in_sign=karakamsha_data['atmakaraka']['degree_in_sign'],
            rashi=karakamsha_data['atmakaraka']['rashi'],
            nakshatra=karakamsha_data['atmakaraka']['nakshatra']
        )
        
        charakarakas = {}
        for karaka_name, karaka_data in karakamsha_data['charakarakas'].items():
            charakarakas[karaka_name] = CharakarakaInfo(
                planet=karaka_data['planet'],
                degree_in_sign=karaka_data['degree_in_sign'],
                longitude=karaka_data['longitude']
            )
        
        planetary_positions = {}
        for planet_name, pos_data in karakamsha_data['planetary_positions'].items():
            planetary_positions[planet_name] = KarakamshaPlanetPosition(
                planet=pos_data['planet'],
                original_d1_longitude=pos_data['original_d1_longitude'],
                original_d1_rashi=pos_data['original_d1_rashi'],
                d9_longitude=pos_data['d9_longitude'],
                d9_rashi_number=pos_data['d9_rashi_number'],
                d9_rashi_name=pos_data['d9_rashi_name'],
                d9_degrees_in_rashi=pos_data['d9_degrees_in_rashi'],
                house_from_karakamsha=pos_data['house_from_karakamsha'],
                is_retrograde=pos_data['is_retrograde']
            )
        
        karakamsha_chart = KarakamshaChart(
            chart_name=karakamsha_data['chart_name'],
            full_name=karakamsha_data['full_name'],
            description=karakamsha_data['description'],
            division=karakamsha_data['division'],
            karakamsha_lagna=karakamsha_lagna,
            atmakaraka=atmakaraka,
            charakarakas=charakarakas,
            planetary_positions=planetary_positions
        )
        
        logger.info(
            f"Karakamsha calculation complete: "
            f"Atmakaraka={atmakaraka.planet} in {karakamsha_lagna.sign_name}"
        )
        
        return karakamsha_chart
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Karakamsha calculation error: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Karakamsha calculation error: {str(e)}"
        )


@router.get("/reference")
async def get_karakamsha_reference():
    """
    Get reference information about Karakamsha and Charakarakas.
    
    Returns educational information about:
    - Karakamsha concept and usage
    - Atmakaraka significance
    - Seven Charakarakas (Jaimini significators)
    - House meanings from Karakamsha Lagna
    - Interpretation guidelines
    """
    service = KarakamshaService()
    return service.get_reference_info()
