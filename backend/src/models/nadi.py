"""
Nadi Astrology Request/Response Models

Dual-input models for Nadi Astrology with self-contained birth_data support.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, Dict, Literal

class BirthDataRequest(BaseModel):
    """Birth data for chart generation"""
    name: str
    birth_datetime: str = Field(description="ISO 8601 format: YYYY-MM-DDTHH:MM:SS")
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    location_name: str
    timezone: str
    ayanamsa_type: str = "LAHIRI"
    house_system: str = "W"

class NadiRequest(BaseModel):
    """
    Request for Nadi Astrology analysis.
    
    Nadi system analyzes karmic patterns through 150/249 amsha divisions.
    
    Supports two input patterns:
    - Option A: Self-contained (birth_data)
    - Option B: Pre-calculated (planetary_positions)
    """
    
    # Option A: Self-contained
    birth_data: BirthDataRequest
    
    # Option B: Pre-calculated (backward compatibility)
    
    
    # Common parameters
    division: Literal[150, 249] = Field(150, description="Amsha division (150 or 249)")
    include_dominant_themes: bool = Field(True, description="Include dominant theme analysis")
    top_themes_count: int = Field(5, ge=1, le=20, description="Number of top themes to include")
    
    
