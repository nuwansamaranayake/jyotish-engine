"""
Chart Generation API Endpoints

Provides REST API endpoints for generating Vedic astrology birth charts.
"""

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional
import logging

from src.core.chart import Chart
from src.auth.api_keys import get_optional_api_key

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/charts", tags=["charts"])


# Request/Response Models
class BirthDataRequest(BaseModel):
    """Birth data input model for chart generation."""
    
    name: str = Field(..., min_length=1, max_length=100, description="Person's name")
    birth_datetime: str = Field(..., description="Birth datetime in ISO 8601 format")
    latitude: float = Field(..., ge=-90, le=90, description="Birth location latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Birth location longitude")
    location_name: str = Field(..., min_length=1, description="Name of birth location")
    timezone: str = Field(..., description="IANA timezone identifier (e.g., 'Asia/Kolkata')")
    ayanamsa_type: Optional[str] = Field('LAHIRI', description="Ayanamsa system")
    house_system: Optional[str] = Field('W', description="House system (W=Whole Sign, E=Equal, P=Placidus)")
    
    @validator('birth_datetime')
    def validate_datetime(cls, v):
        """Validate datetime format."""
        try:
            datetime.fromisoformat(v.replace('Z', '+00:00'))
            return v
        except ValueError:
            raise ValueError('Invalid datetime format. Use ISO 8601 format.')
    
    @validator('ayanamsa_type')
    def validate_ayanamsa(cls, v):
        """Validate ayanamsa type."""
        valid_ayanamsas = ['LAHIRI', 'RAMAN', 'KRISHNAMURTI', 'YUKTESHWAR']
        v_upper = v.upper()
        if v_upper not in valid_ayanamsas:
            raise ValueError(f'Ayanamsa must be one of: {", ".join(valid_ayanamsas)}')
        return v_upper
    
    @validator('house_system')
    def validate_house_system(cls, v):
        """Validate house system."""
        valid_systems = ['W', 'E', 'P', 'K', 'C']
        v_upper = v.upper()
        if v_upper not in valid_systems:
            raise ValueError(f'House system must be one of: {", ".join(valid_systems)}')
        return v_upper


class ChartResponse(BaseModel):
    """Chart data response model."""
    
    chart_id: str
    birth_data: dict
    planetary_positions: dict
    houses: dict
    ascendant: float
    mc: float
    calculated_at: str
    
    class Config:
        schema_extra = {
            "example": {
                "chart_id": "550e8400-e29b-41d4-a716-446655440000",
                "birth_data": {
                    "name": "John Doe",
                    "birth_datetime": "1990-01-01T12:00:00",
                    "latitude": 28.6139,
                    "longitude": 77.2090,
                    "timezone": "Asia/Kolkata",
                    "location_name": "Delhi, India",
                    "ayanamsa_type": "LAHIRI",
                    "house_system": "W"
                },
                "planetary_positions": {
                    "Sun": {
                        "longitude": 285.5,
                        "latitude": 0.0,
                        "speed": 1.01,
                        "is_retrograde": False,
                        "rashi": {
                            "rashi_number": 10,
                            "rashi_name": "Capricorn",
                            "rashi_lord": "Saturn",
                            "degrees_in_rashi": 15.5
                        },
                        "nakshatra": {
                            "number": 22,
                            "name": "Shravana",
                            "lord": "Moon",
                            "pada": 2
                        }
                    }
                },
                "houses": {
                    "cusps": [0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330],
                    "system": "W",
                    "ascendant": 5.23,
                    "mc": 275.45,
                    "house_lords": {
                        "1": "Mars",
                        "2": "Venus"
                    },
                    "planets_in_houses": {
                        "1": ["Sun", "Mercury"],
                        "7": ["Moon"]
                    }
                },
                "ascendant": 5.23,
                "mc": 275.45,
                "calculated_at": "2024-01-15T10:30:00"
            }
        }


@router.post("/generate", response_model=ChartResponse, status_code=status.HTTP_201_CREATED)
async def generate_chart(
    birth_data: BirthDataRequest,
    key_info: dict = Depends(get_optional_api_key)
):
    """
    Generate a complete Vedic astrology birth chart.
    
    **Authentication**: Optional API key (JE_CLIENT_ or JE_ADMIN_)
    
    Args:
        birth_data: Birth data including datetime, location, and calculation preferences
        
    Returns:
        Complete chart data including planetary positions, houses, and ascendant
        
    Raises:
        HTTPException: If chart calculation fails
    """
    try:
        logger.info(f"Generating chart for {birth_data.name} at {birth_data.location_name}")
        
        # Parse birth datetime - create naive datetime (no timezone)
        # The ephemeris module will apply the timezone using pytz
        birth_dt_str = birth_data.birth_datetime.replace('Z', '').replace('+00:00', '')
        if 'T' in birth_dt_str:
            birth_dt = datetime.fromisoformat(birth_dt_str)
        else:
            birth_dt = datetime.strptime(birth_dt_str, '%Y-%m-%d %H:%M:%S')
        
        # Make sure datetime is naive (remove timezone info if present)
        if birth_dt.tzinfo is not None:
            birth_dt = birth_dt.replace(tzinfo=None)
        
        # Create and calculate chart
        chart = Chart(
            birth_datetime=birth_dt,
            latitude=birth_data.latitude,
            longitude=birth_data.longitude,
            timezone=birth_data.timezone,
            location_name=birth_data.location_name,
            ayanamsa_type=birth_data.ayanamsa_type,
            house_system=birth_data.house_system,
            name=birth_data.name
        )
        
        chart_data = chart.calculate()
        
        logger.info(f"Chart {chart.chart_id} generated successfully")
        
        return ChartResponse(**chart_data)
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Chart generation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate chart: {str(e)}"
        )


# Health check removed - use /health endpoint in main.py instead
