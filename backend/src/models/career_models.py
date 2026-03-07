"""
Career API Request/Response Models

Models for career analysis using D10 Devata system.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


class BirthDataRequest(BaseModel):
    """Birth data for career analysis"""
    name: str = Field(..., min_length=1, max_length=100)
    birth_datetime: str = Field(..., description="ISO 8601 format")
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    location_name: str
    timezone: str
    ayanamsa_type: str = "LAHIRI"
    
    @field_validator('birth_datetime')
    @classmethod
    def validate_datetime(cls, v):
        try:
            if 'T' in v:
                datetime.fromisoformat(v.replace('Z', '').replace('+00:00', ''))
            else:
                datetime.strptime(v, '%Y-%m-%d %H:%M:%S')
            return v
        except ValueError:
            raise ValueError('Invalid datetime format')


class CareerRequest(BaseModel):
    """
    Request for career analysis using D10 Devata system.
    """
    birth_data: BirthDataRequest
    include_devata_analysis: bool = Field(True, description="Include D10 Devata analysis")
    include_d10_analysis: bool = Field(True, description="Include D10 chart analysis")
    include_suitable_fields: bool = Field(True, description="Include suitable career fields")
