"""
Ashtakavarga Models

Pydantic models for Ashtakavarga analysis with dual-input support.
"""

from pydantic import BaseModel, Field, model_validator
from typing import Dict, Optional, Any
from datetime import datetime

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

class AshtakavargaRequest(BaseModel):
    """
    Request for Ashtakavarga analysis.
    
    Supports two input patterns:
    - Option A: Self-contained (birth_data)
    - Option B: Pre-calculated (planetary_positions)
    """
    
    # Option A: Self-contained
    birth_data: BirthDataRequest
    
    # Option B: Pre-calculated (backward compatibility)
    birth_datetime: Optional[datetime] = None
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    timezone: Optional[str] = None
    ayanamsa_type: Optional[str] = "lahiri"
    
    

class BhinnaAshtakavargaRequest(BaseModel):
    """
    Request for Bhinna Ashtakavarga (single planet) analysis.
    
    Supports two input patterns:
    - Option A: Self-contained (birth_data)
    - Option B: Pre-calculated (planetary_positions)
    """
    
    # Option A: Self-contained
    birth_data: BirthDataRequest
    
    # Option B: Pre-calculated (backward compatibility)
    birth_datetime: Optional[datetime] = None
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    timezone: Optional[str] = None
    ayanamsa_type: Optional[str] = "lahiri"
    
    
