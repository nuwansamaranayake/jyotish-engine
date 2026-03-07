"""
Aragala (Intervention/Obstruction) Models

Pydantic models for Jaimini system Aragala calculations.
"""

from pydantic import BaseModel, Field, model_validator
from typing import List, Dict, Optional
from enum import Enum

class AragalaType(str, Enum):
    """Types of Aragala"""
    SUBHA = "subha"  # Benefic intervention
    PAPA = "papa"    # Malefic intervention
    MIXED = "mixed"  # Mixed planets
    NONE = "none"    # No Aragala

class AragalaPosition(str, Enum):
    """Aragala positions from reference"""
    PRIMARY = "primary"      # 2nd house (strongest)
    SECONDARY = "secondary"  # 4th house (moderate)
    TERTIARY = "tertiary"    # 11th house (weak)

class AragalaDetail(BaseModel):
    """Detailed Aragala for one position"""
    position: AragalaPosition
    house_number: int = Field(ge=1, le=12, description="House where Aragala planets are")
    present: bool = Field(description="Whether Aragala is present")
    strength: float = Field(ge=0, description="Strength score (0-100+)")
    type: AragalaType
    planets: List[str] = Field(default_factory=list, description="Planets creating Aragala")
    
    # Virodha (cancellation)
    virodha_planets: List[str] = Field(default_factory=list, description="Planets causing Virodha")
    virodha_active: bool = Field(description="Whether Virodha cancels this Aragala")
    virodha_house: Optional[int] = Field(None, ge=1, le=12, description="House with Virodha planets")
    
    effect: str = Field(description="Interpretation of this Aragala")

class HouseAragala(BaseModel):
    """Complete Aragala analysis for one house"""
    reference_house: int = Field(ge=1, le=12)
    
    # Three types of Aragala
    primary: AragalaDetail
    secondary: AragalaDetail
    tertiary: AragalaDetail
    
    # Summary
    total_subha_strength: float = Field(description="Total benefic Aragala strength")
    total_papa_strength: float = Field(description="Total malefic Aragala strength")
    net_strength: float = Field(
        description="Positive=support, Negative=obstruction"
    )
    overall_assessment: str
    
    # House significations
    house_significations: List[str] = Field(
        description="Life areas governed by this house"
    )

class ChartAragala(BaseModel):
    """Complete Aragala analysis for entire chart"""
    chart_id: Optional[str] = None
    house_wise_aragala: Dict[str, HouseAragala] = Field(
        description="Aragala for all 12 houses (house_1 to house_12)"
    )
    
    # Key findings
    strongest_support: Dict = Field(
        description="House with maximum benefic Aragala"
    )
    strongest_obstruction: Dict = Field(
        description="House with maximum malefic Aragala"
    )
    
    # Insights
    key_insights: List[str] = Field(
        description="Major Aragala insights for this chart"
    )
    
    recommendations: List[str] = Field(
        description="How to leverage support and overcome obstacles"
    )
    
    metadata: Dict = Field(default_factory=dict)

class PlanetAragala(BaseModel):
    """Aragala on a specific planet"""
    planet: str
    planet_house: int = Field(ge=1, le=12)
    
    aragala_to_planet: HouseAragala = Field(
        description="Aragala affecting this planet's house"
    )
    
    interpretation: str = Field(
        description="How Aragala affects this planet's significations"
    )

class BirthDataRequest(BaseModel):
    """Birth data input model."""
    name: str = Field(..., min_length=1, max_length=100)
    birth_datetime: str
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    location_name: str
    timezone: str
    ayanamsa_type: Optional[str] = 'LAHIRI'
    house_system: Optional[str] = 'W'

class AragalaRequest(BaseModel):
    """Request for Aragala analysis with dual-input support."""
    chart_id: Optional[str] = None
    birth_data: Optional[BirthDataRequest] = Field(None, description="Birth data for self-contained calculation")
    planets: Optional[Dict[str, int]] = Field(None, description="Planet name -> house number mapping")
    house_focus: Optional[List[int]] = Field(None, description="Specific houses to analyze")
    include_virodharagala: bool = Field(True, description="Include Virodha analysis")
    
    
    
    
class HouseAragalaRequest(BaseModel):
    """Request for specific house Aragala"""
    chart_id: Optional[str] = None
    house_number: int = Field(ge=1, le=12)
    planets: Dict[str, int] = Field(
        description="Planet name -> house number mapping"
    )

class PlanetAragalaRequest(BaseModel):
    """Request for planet-specific Aragala"""
    chart_id: Optional[str] = None
    planet_name: str
    planets: Dict[str, int] = Field(
        description="Planet name -> house number mapping"
    )
