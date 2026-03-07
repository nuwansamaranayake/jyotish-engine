"""
Wealth API Request/Response Models

Models for wealth analysis using D3 chart indicators.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


class BirthDataRequest(BaseModel):
    """Birth data for wealth analysis"""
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


class WealthRequest(BaseModel):
    """
    Request for wealth analysis using D3 (Dreshkana) chart.
    """
    birth_data: BirthDataRequest
    include_d3_analysis: bool = Field(True, description="Include D3 wealth indicators")
    include_dhana_yogas: bool = Field(True, description="Include wealth yogas")
    include_dasha_periods: bool = Field(True, description="Include wealth-generating dasha periods")
