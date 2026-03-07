"""
Nandi Nadi API Request/Response Models

Models for Nandi Nadi astrology analysis including Cardinal Cross and Planetary Progressions.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


class BirthDataRequest(BaseModel):
    """Birth data for Nandi Nadi analysis"""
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
            if 'T' in v:
                datetime.fromisoformat(v.replace('Z', '+00:00').replace('+00:00', ''))
            else:
                datetime.strptime(v, '%Y-%m-%d %H:%M:%S')
            return v
        except ValueError:
            raise ValueError('Invalid datetime format. Use ISO 8601 format')


class NandiNadiRequest(BaseModel):
    """
    Request for Nandi Nadi analysis.
    
    Analyzes:
    - Cardinal Cross: Directional planet grouping (Fire/East, Earth/South, Air/West, Water/North)
    - Trinal Conjunctions: Planets in same element
    - Opposite Aspects: Planets in opposing directions
    - Planetary Progressions: Age-based timing for Jupiter, Saturn, Rahu, Ketu
    
    Self-contained input pattern using birth_data.
    """
    
    # REQUIRED: Birth data
    birth_data: BirthDataRequest = Field(..., description="Birth data for Nandi Nadi analysis")
    
    # Optional features
    include_cardinal_cross: bool = Field(
        True, 
        description="Include Cardinal Cross directional analysis"
    )
    include_progressions: bool = Field(
        True, 
        description="Include planetary progressions based on current age"
    )
    current_age: Optional[int] = Field(
        None,
        ge=0,
        le=120,
        description="Current age for progression calculations (if not provided, calculated from birth_datetime)"
    )
    
    @field_validator('current_age')
    @classmethod
    def validate_age(cls, v):
        """Validate age is reasonable."""
        if v is not None and (v < 0 or v > 120):
            raise ValueError('Age must be between 0 and 120')
        return v
