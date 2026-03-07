"""
KP Astrology Request/Response Models

Dual-input models for KP Astrology with self-contained birth_data support.
"""

from pydantic import BaseModel, Field, model_validator
from typing import Optional, Dict, Any
from datetime import datetime

class BirthDataRequest(BaseModel):
    """Birth data for chart generation"""
    name: str
    birth_datetime: str = Field(description="ISO 8601 format: YYYY-MM-DDTHH:MM:SS")
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    location_name: str
    timezone: str
    ayanamsa_type: str = "KRISHNAMURTI"
    house_system: str = "W"

class KPRequest(BaseModel):
    """
    Request for KP Astrology analysis.
    
    Supports two input patterns:
    - Option A: Self-contained (birth_data)
    - Option B: Pre-calculated (planetary_positions + cusps)
    """
    
    # Option A: Self-contained
    birth_data: BirthDataRequest
    
    # Option B: Pre-calculated (backward compatibility)
    
    
    
    
    # Common parameters
    ayanamsa: Optional[str] = Field("KRISHNAMURTI", description="Ayanamsa system")
    include_significators: bool = Field(True, description="Include 7-rule significators")
    include_event_analysis: bool = Field(True, description="Include event promises")
    include_comparison: bool = Field(False, description="Compare with Whole Sign houses")
    current_dasha_planet: Optional[str] = None
    
    
