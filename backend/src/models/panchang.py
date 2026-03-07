"""
Panchang API Request/Response Models

Dual-input models for Panchang (Daily Hindu Almanac) calculations with self-contained birth_data support.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


class BirthDataRequest(BaseModel):
    """Birth data for panchang generation"""
    name: str = Field(..., min_length=1, max_length=100, description="Person's name")
    birth_datetime: str = Field(..., description="ISO 8601 format: YYYY-MM-DDTHH:MM:SS")
    latitude: float = Field(..., ge=-90, le=90, description="Birth location latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Birth location longitude")
    location_name: str = Field(..., min_length=1, description="Name of birth location")
    timezone: str = Field(..., description="IANA timezone (e.g., 'Asia/Kolkata')")
    ayanamsa_type: str = Field("LAHIRI", description="Ayanamsa system (LAHIRI, RAMAN, etc.)")
    
    @field_validator('birth_datetime')
    @classmethod
    def validate_datetime(cls, v):
        """Validate datetime format."""
        try:
            # Support both ISO format and standard format
            if 'T' in v:
                datetime.fromisoformat(v.replace('Z', '+00:00').replace('+00:00', ''))
            else:
                datetime.strptime(v, '%Y-%m-%d %H:%M:%S')
            return v
        except ValueError:
            raise ValueError('Invalid datetime format. Use ISO 8601 format (YYYY-MM-DDTHH:MM:SS) or YYYY-MM-DD HH:MM:SS')


class PanchangRequest(BaseModel):
    """
    Request for Panchang (Daily Hindu Almanac) calculation.
    
    Calculates:
    - Tithi (Lunar day, 30 tithis)
    - Nakshatra (27/28 constellations)
    - Yoga (27 yogas from Sun+Moon sum)
    - Karana (Half-tithi, 11 karanas)
    - Vara (Weekday)
    - Paksha (Shukla/Krishna - bright/dark fortnight)
    - Sunrise/Sunset times
    - Moonrise/Moonset
    - Rahukala (Rahu period - inauspicious)
    - Gulikakala (Gulika period - inauspicious)
    - Yamaghanta (Death period - inauspicious)
    - Gana classification (Deva/Manushya/Rakshasa)
    - Auspiciousness scoring
    
    Self-contained input pattern using birth_data.
    """
    
    # REQUIRED: Birth data
    birth_data: BirthDataRequest = Field(..., description="Birth data for panchang calculation")
    
    # Optional: Calculate for specific date (default: birth date)
    calculation_date: Optional[str] = Field(
        None, 
        description="Optional date to calculate panchang for (ISO format). If not provided, uses birth_datetime"
    )
    
    # Optional features
    include_muhurta: bool = Field(
        True, 
        description="Include muhurta (auspicious timing) information"
    )
    include_rahukala: bool = Field(
        True, 
        description="Include Rahukala and Gulikakala periods"
    )
    include_yamaghanta: bool = Field(
        True, 
        description="Include Yamaghanta (inauspicious death period)"
    )
    include_moon_timings: bool = Field(
        True,
        description="Include moonrise/moonset timings"
    )
    
    @field_validator('calculation_date')
    @classmethod
    def validate_calculation_date(cls, v):
        """Validate calculation_date format if provided."""
        if v is not None:
            try:
                if 'T' in v:
                    datetime.fromisoformat(v.replace('Z', '+00:00').replace('+00:00', ''))
                else:
                    datetime.strptime(v, '%Y-%m-%d %H:%M:%S')
            except ValueError:
                raise ValueError('Invalid calculation_date format. Use ISO 8601 format')
        return v
