"""
Bhava Chart Models

Pydantic models for Bhava (House) chart calculations.
Supports Whole Sign, Equal House, and other systems.
"""

from pydantic import model_validator

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from enum import Enum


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


class HouseSystem(str, Enum):
    """Supported house systems"""
    WHOLE_SIGN = "whole_sign"
    EQUAL_HOUSE = "equal_house"
    PORPHYRY = "porphyry"
    PLACIDUS = "placidus"


class StrengthLevel(str, Enum):
    """Planet strength levels in house"""
    VERY_STRONG = "Very Strong"
    STRONG = "Strong"
    MODERATE = "Moderate"
    WEAK = "Weak"


class BhavaMadhya(BaseModel):
    """Represents the midpoint of a house"""
    house_number: int = Field(ge=1, le=12, description="House number 1-12")
    cusp_degree: float = Field(description="House cusp position in 360° circle")
    bhava_madhya: float = Field(description="House midpoint - strongest area")
    sign: str = Field(description="Zodiac sign of this house")
    start_degree: float = Field(description="Starting degree of house")
    end_degree: float = Field(description="Ending degree of house")


class PlanetInBhava(BaseModel):
    """Planet positioned in a house"""
    planet: str
    degree: float
    distance_from_madhya: float = Field(
        description="Distance from house center in degrees"
    )
    bhava_strength: float = Field(
        ge=0, le=100, description="Strength score 0-100"
    )
    strength_level: StrengthLevel = Field(
        description="Descriptive strength level"
    )
    retrograde: bool = False


class BhavaInfo(BaseModel):
    """Complete information about one house"""
    house_number: int = Field(ge=1, le=12)
    cusp_degree: float
    bhava_madhya: float
    sign: str
    lord: str = Field(description="Planetary ruler of this house's sign")
    planets: List[PlanetInBhava] = Field(default_factory=list)
    
    # Significations
    significations: List[str] = Field(
        default_factory=list,
        description="Life areas governed by this house"
    )


class BhavaChart(BaseModel):
    """Complete Bhava (House) Chart"""
    house_system: HouseSystem = Field(
        description="House system used for calculation"
    )
    ascendant_degree: float
    houses: List[BhavaInfo]
    
    # Analysis
    strongest_houses: List[int] = Field(
        default_factory=list,
        description="Houses with planets near Bhava Madhya"
    )
    empty_houses: List[int] = Field(
        default_factory=list,
        description="Houses without any planets"
    )
    
    metadata: Dict = Field(
        default_factory=dict,
        description="Calculation method, timestamp, etc."
    )


class BhavaChartRequest(BaseModel):
    """
    Request for Bhava chart calculation.
    
    Supports two input patterns:
    - Option A: Self-contained (birth_data)
    - Option B: Pre-calculated (ascendant_degree + planets)
    """
    
    # Option A: Self-contained
    birth_data: Optional[BirthDataRequest] = None
    
    # Option B: Pre-calculated
    ascendant_degree: Optional[float] = Field(None, ge=0, lt=360)
    planets: Optional[Any] = None  # Can be Dict or List
    
    # Common options
    house_system: HouseSystem = HouseSystem.EQUAL_HOUSE
    chart_id: Optional[str] = None
    
    @model_validator(mode='after')
    def validate_input_source(self) -> 'BhavaChartRequest':
        """Ensure exactly one input method provided."""
        has_birth_data = self.birth_data is not None
        has_chart_data = self.ascendant_degree is not None
        
        if not has_birth_data and not has_chart_data:
            raise ValueError(
                "Must provide either 'birth_data' or 'ascendant_degree' with 'planets'"
            )
        
        if has_birth_data and has_chart_data:
            raise ValueError(
                "Provide only one: 'birth_data' or chart data"
            )
        
        if has_chart_data and not self.planets:
            raise ValueError(
                "When providing 'ascendant_degree', must also provide 'planets'"
            )
        
        return self


class BhavaChartResponse(BaseModel):
    """API Response for Bhava Chart"""
    chart_id: Optional[str] = None
    bhava_chart: BhavaChart
    comparison_with_rashi: Dict = Field(
        default_factory=dict,
        description="Differences between Rashi and Bhava placements"
    )
