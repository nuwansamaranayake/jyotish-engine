"""
Mrityu Bhaga API Endpoints

REST API for Mrityu Bhaga (Degree of Death) analysis.
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from datetime import datetime
import logging

from src.models.mrityu_bhaga import MrityuBhagaChartAnalysis, MrityuBhagaRequest
from src.services.mrityu_bhaga_service import MrityuBhagaService
from src.core.chart import Chart

logger = logging.getLogger(__name__)


router = APIRouter(prefix="/mrityu-bhaga", tags=["Mrityu Bhaga"])


def _parse_datetime(datetime_str: str):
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

def _create_chart(birth_data) -> Chart:
    """Helper to create Chart from birth data."""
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


@router.post("/analyze", response_model=MrityuBhagaChartAnalysis)
async def analyze_mrityu_bhaga(request: MrityuBhagaRequest):
    """
    Analyze chart for Mrityu Bhaga (Degree of Death).
    
    **Input Options:**
    - **Option A (Self-Contained):** Provide `birth_data` with complete birth details
    - **Option B (Pre-Calculated):** Provide `planetary_positions`
    
    **What is Mrityu Bhaga?**
    Specific degrees in each sign considered inauspicious or dangerous
    in Vedic astrology. Not literal death - represents challenge/danger zones.
    
    **Traditional Degrees:**
    - Aries: 26°, Taurus: 12°, Gemini: 13°
    - Cancer: 25°, Leo: 24°, Virgo: 11°
    - Libra: 26°, Scorpio: 14°, Sagittarius: 13°
    - Capricorn: 25°, Aquarius: 4°, Pisces: 12°
    
    **Usage:**
    - Natal analysis: Identify vulnerable areas
    - Muhurta: Avoid starting activities when planets on Mrityu Bhaga
    - Transit predictions: Difficult periods
    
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
        "orb": 1.0
    }
    ```
    
    **Example Request (Option B):**
    ```json
    {
        "planetary_positions": {
            "Sun": {"longitude": 56.0},
            "Moon": {"longitude": 120.5}
        },
        "orb": 1.0
    }
    ```
    """
    try:
        # V1: birth_data is REQUIRED
        if not request.birth_data:
            raise HTTPException(
                status_code=400,
                detail="V1 API requires birth_data. Pre-calculated inputs not accepted."
            )
        
        # Get planetary positions from birth data
        chart = _create_chart(request.birth_data)
        chart_data = chart.calculate()
        
        # Extract planetary longitudes as list of dicts with 'name' and 'longitude'
        planets = []
        for planet_name, planet_data in chart_data['planetary_positions'].items():
            if planet_name != 'Ascendant':
                planets.append({
                    'name': planet_name,
                    'longitude': planet_data['longitude']
                })
        
        service = MrityuBhagaService()
        
        result = service.analyze_chart(
            planets=planets,
            orb=request.orb,
            chart_id=request.chart_id
        )
        
        # Add metadata (defensive)
        _count = len(planets) if 'planets' in locals() and isinstance(planets, list) else 0
        result.metadata = {
            **result.metadata,
            "api_version": "1.0.0",
            'planets_checked': _count,
            'calculated_at': datetime.utcnow().isoformat() + 'Z'
        }
        
        return result
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Mrityu Bhaga analysis error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Mrityu Bhaga analysis error: {str(e)}"
        )


@router.get("/reference")
async def get_mrityu_bhaga_reference():
    """
    Get complete Mrityu Bhaga reference table.
    
    Returns the traditional degrees for all 12 signs, sources,
    and usage guidelines. Useful for education and manual calculations.
    """
    service = MrityuBhagaService()
    return service.get_reference_table()


@router.get("/check-degree")
async def check_specific_degree(
    longitude: float = Query(..., ge=0, lt=360, description="Planet longitude 0-360"),
    planet_name: str = Query(..., description="Planet name"),
    orb: float = Query(1.0, ge=0.5, le=3.0, description="Orb in degrees")
):
    """
    Check if a specific degree is on Mrityu Bhaga.
    
    Quick check for a single planet position without full chart analysis.
    
    **Example:**
    `/mrityu-bhaga/check-degree?longitude=56.0&planet_name=Sun&orb=1.0`
    """
    try:
        service = MrityuBhagaService()
        
        analysis = service._analyze_planet(
            planet_name=planet_name,
            longitude=longitude,
            orb=orb
        )
        
        return {
            "planet": planet_name,
            "longitude": longitude,
            "is_on_mrityu_bhaga": analysis.is_on_mrityu_bhaga,
            "sign": analysis.sign,
            "mrityu_bhaga_degree": analysis.mrityu_bhaga_degree,
            "distance": analysis.distance,
            "proximity": analysis.proximity.value,
            "severity": analysis.severity.value
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
