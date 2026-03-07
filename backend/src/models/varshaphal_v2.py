"""
Varshaphal Request/Response Models with Dual-Input

Dual-input models for Varshaphal (Solar Return) with self-contained birth_data support.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, Literal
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

class VarshaphalRequest(BaseModel):
    """
    Request for Varshaphal (Solar Return) analysis.
    
    Varshaphal calculates annual charts from the moment Sun returns to natal position.
    
    Supports two input patterns:
    - Option A: Self-contained (birth_data + year)
    - Option B: Pre-calculated (natal_chart_id + year) - for stored charts
    """
    
    # Option A: Self-contained
    birth_data: BirthDataRequest
    
    # Option B: Pre-calculated (backward compatibility - if charts are stored)
    natal_chart_id: Optional[str] = None
    
    # Required for both
    return_year: int = Field(..., description="Year for solar return calculation")
    
    # Optional: Location override
    location_type: Literal["natal", "current"] = Field("natal", description="'natal' or 'current'")
    current_latitude: Optional[float] = Field(None, ge=-90, le=90)
    current_longitude: Optional[float] = Field(None, ge=-180, le=180)
    current_location_name: Optional[str] = None
    
    @field_validator('return_year')
    @classmethod
    def validate_return_year(cls, v):
        """Validate that return_year is within reasonable bounds (1900 to current_year + 100)"""
        current_year = datetime.now().year
        if v < 1900:
            raise ValueError(f"return_year must be >= 1900, got {v}")
        if v > current_year + 100:
            raise ValueError(f"return_year must be between 1900 and {current_year + 100}, got {v}")
        return v
    
    @field_validator('current_latitude', 'current_longitude')
    @classmethod
    def validate_current_location(cls, v, info):
        """Validate that current location coords are provided if location_type is 'current'"""
        # This validator will be called after all fields are set
        return v
    
    def model_post_init(self, __context):
        """Validate location requirements after model initialization"""
        if self.location_type == "current":
            if self.current_latitude is None or self.current_longitude is None:
                raise ValueError(
                    "location_type='current' requires current_latitude and current_longitude"
                )
    
    
