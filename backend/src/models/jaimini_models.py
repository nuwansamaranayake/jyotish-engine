"""
Jaimini API Request/Response Models

Models for Jaimini astrology analysis including Upapada Lagna and A7 Arudha.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict
from datetime import datetime


class BirthDataRequest(BaseModel):
    """Birth data for Jaimini analysis"""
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


class JaiminiRequest(BaseModel):
    """
    Request for Jaimini analysis (Upapada Lagna & A7 Arudha).
    """
    birth_data: BirthDataRequest
    include_upapada: bool = Field(True, description="Include Upapada Lagna analysis")
    include_a7_arudha: bool = Field(True, description="Include A7 Arudha analysis")
    include_chara_karakas: bool = Field(False, description="Include Chara Karakas")


# ==============================================================================
# ARUDHA PADA MODELS (All 12 Arudhas)
# ==============================================================================

class ArudhaPada(BaseModel):
    """Single Arudha Pada with complete analysis."""
    name: str = Field(description="e.g., 'Arudha Lagna' or 'Arudha of 2nd House'")
    house_number: int = Field(ge=1, le=12, description="Original house (1-12)")
    arudha_pada_house: int = Field(ge=1, le=12, description="Where Arudha falls (1-12)")
    arudha_pada_sign: str = Field(description="Zodiac sign of Arudha pada")
    arudha_pada_lord: str = Field(description="Lord of Arudha pada sign")
    planets_in_arudha: List[str] = Field(
        default_factory=list,
        description="Planets positioned in Arudha pada"
    )
    signification: str = Field(description="What this house represents")
    interpretation: str = Field(description="Practical interpretation")


class ArudhaSystem(BaseModel):
    """Complete Arudha Pada System - all 12 Arudhas."""
    AL: ArudhaPada = Field(description="Arudha Lagna - Public image")
    A2: ArudhaPada = Field(description="2nd house Arudha - Wealth manifestation")
    A3: ArudhaPada = Field(description="3rd house Arudha - Courage perception")
    A4: ArudhaPada = Field(description="4th house Arudha - Property manifestation")
    A5: ArudhaPada = Field(description="5th house Arudha - Children success")
    A6: ArudhaPada = Field(description="6th house Arudha - Service quality")
    A7: ArudhaPada = Field(description="7th house Arudha - Partnership quality")
    A8: ArudhaPada = Field(description="8th house Arudha - Transformation results")
    A9: ArudhaPada = Field(description="9th house Arudha - Father status")
    A10: ArudhaPada = Field(description="10th house Arudha - Career reputation")
    A11: ArudhaPada = Field(description="11th house Arudha - Gains manifestation")
    A12: ArudhaPada = Field(description="12th house Arudha - Upapada/Spouse family")
    
    key_insights: List[str] = Field(
        default_factory=list,
        description="Important insights from Arudha analysis"
    )
    
    metadata: Dict = Field(
        default_factory=dict,
        description="Calculation metadata"
    )


class ArudhaRequest(BaseModel):
    """Request for complete Arudha Pada analysis."""
    birth_data: BirthDataRequest = Field(description="Birth data for chart calculation")
    chart_id: Optional[str] = Field(None, description="Optional chart ID")


class ArudhaResponse(BaseModel):
    """API Response for Arudha Pada analysis."""
    success: bool = Field(default=True)
    chart_id: Optional[str] = None
    arudha_system: ArudhaSystem
    metadata: Dict = Field(default_factory=dict)
