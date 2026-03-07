"""
Mrityu Bhaga Models

Pydantic models for Mrityu Bhaga (classically sensitive degree) analysis.

NOTE: Mrityu Bhaga is a LOW-WEIGHT supplementary health indicator.
Multiple classical degree tables disagree. See research note in
mrityu_bhaga_service.py for details.
"""

from pydantic import BaseModel, Field, model_validator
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

class MrityuBhagaProximity(str, Enum):
    """Proximity levels to Mrityu Bhaga"""
    EXACT = "exact"  # Within 0.5°
    CLOSE = "close"  # Within 1°
    MODERATE = "moderate"  # Within 2°
    NOT_APPLICABLE = "not_applicable"  # Beyond 2°

class MrityuBhagaSeverity(str, Enum):
    """Severity levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NONE = "none"

class MrityuBhagaAnalysis(BaseModel):
    """Analysis for one planet"""
    planet: str
    sign: str
    planet_degree_in_sign: float
    mrityu_bhaga_degree: float
    distance: float = Field(description="Distance from Mrityu Bhaga in degrees")
    proximity: MrityuBhagaProximity
    severity: MrityuBhagaSeverity
    orb: Optional[float] = Field(None, description="Orb of influence")
    is_on_mrityu_bhaga: bool
    absolute_longitude: float
    interpretation: Optional[str] = None

class AffectedPlanet(BaseModel):
    """Planet affected by Mrityu Bhaga"""
    planet: str
    sign: str
    proximity: MrityuBhagaProximity
    severity: MrityuBhagaSeverity
    interpretation: str
    remedies: List[str] = Field(default_factory=list)

class MrityuBhagaChartAnalysis(BaseModel):
    """Complete Mrityu Bhaga analysis for chart"""
    chart_id: Optional[str] = None
    all_planets: Dict[str, MrityuBhagaAnalysis]
    affected_planets: List[AffectedPlanet]
    count: int = Field(description="Number of planets on Mrityu Bhaga")
    overall_severity: MrityuBhagaSeverity
    
    # Recommendations
    caution_areas: List[str] = Field(
        default_factory=list,
        description="Life areas requiring caution"
    )
    timing_guidance: str = Field(
        default="No significant restrictions",
        description="Best/worst periods for activities"
    )
    remedial_measures: List[str] = Field(
        default_factory=list,
        description="Traditional Vedic remedies"
    )
    
    metadata: Dict = Field(default_factory=dict)

class MrityuBhagaRequest(BaseModel):
    """
    Request for Mrityu Bhaga analysis.
    
    Supports two input patterns:
    - Option A: Self-contained (birth_data)
    - Option B: Pre-calculated (planetary_positions)
    """
    
    # Option A: Self-contained
    birth_data: Optional[BirthDataRequest] = None
    
    # Option B: Pre-calculated
      # Can be Dict or List
    
    # Common options
    orb: float = Field(1.0, ge=0.5, le=3.0, description="Orb in degrees")
    chart_id: Optional[str] = None
    
    

class MrityuBhagaTransitAlert(BaseModel):
    """Alert for planet transiting Mrityu Bhaga"""
    planet: str
    sign: str
    entry_date: str
    exit_date: str
    duration_days: int
    severity: MrityuBhagaSeverity
    affected_natal_houses: List[int] = Field(default_factory=list)
    precautions: List[str] = Field(default_factory=list)
