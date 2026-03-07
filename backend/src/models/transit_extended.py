"""
Extended Transit Models for New API Endpoints

Production-grade Pydantic models with comprehensive validation,
type safety, and error handling for transit analysis features.
"""

from pydantic import BaseModel, Field, validator, field_validator
from typing import List, Dict, Optional, Literal
from datetime import datetime, date
from enum import Enum

from .transit import TransitPlanetPosition


class PlanetEnum(str, Enum):
    """Enumeration of supported planets for type safety."""
    SUN = "Sun"
    MOON = "Moon"
    MARS = "Mars"
    MERCURY = "Mercury"
    JUPITER = "Jupiter"
    VENUS = "Venus"
    SATURN = "Saturn"
    RAHU = "Rahu"
    KETU = "Ketu"


class RetrogradeStatus(str, Enum):
    """Retrograde status enumeration."""
    DIRECT = "direct"
    RETROGRADE = "retrograde"
    STATIONARY_DIRECT = "stationary_direct"
    STATIONARY_RETROGRADE = "stationary_retrograde"


class RetrogradeScheduleRequest(BaseModel):
    """
    Request model for retrograde schedule endpoint.
    
    Validates input parameters for getting retrograde periods
    for all planets over a specified time period.
    """
    start_date: str = Field(
        ...,
        description="Start date in YYYY-MM-DD format",
        example="2025-01-01"
    )
    end_date: str = Field(
        ...,
        description="End date in YYYY-MM-DD format",
        example="2025-12-31"
    )
    planets: Optional[List[PlanetEnum]] = Field(
        None,
        description="Specific planets to check (default: Mercury, Venus, Mars, Jupiter, Saturn)",
        example=["Mercury", "Venus", "Mars"]
    )
    ayanamsa: Optional[str] = Field(
        "lahiri",
        description="Ayanamsa system to use",
        pattern="^(lahiri|kp|raman|krishnamurti)$"
    )
    
    @field_validator('start_date', 'end_date')
    @classmethod
    def validate_date_format(cls, v: str) -> str:
        """Validate and parse date format."""
        try:
            datetime.strptime(v, "%Y-%m-%d")
            return v
        except ValueError as e:
            raise ValueError(f"Invalid date format '{v}': {str(e)}. Expected YYYY-MM-DD")
    
    @field_validator('end_date')
    @classmethod
    def validate_date_range(cls, v: str, info) -> str:
        """Ensure end_date is after start_date."""
        if 'start_date' in info.data:
            start = datetime.strptime(info.data['start_date'], "%Y-%m-%d")
            end = datetime.strptime(v, "%Y-%m-%d")
            
            if end <= start:
                raise ValueError("end_date must be after start_date")
            
            # Enforce reasonable limits (max 2 years)
            if (end - start).days > 730:
                raise ValueError("Date range cannot exceed 2 years (730 days)")
        
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "start_date": "2025-01-01",
                "end_date": "2025-12-31",
                "planets": ["Mercury", "Venus", "Mars"],
                "ayanamsa": "lahiri"
            }
        }


class RetrogradePeriodDetail(BaseModel):
    """Detailed information about a retrograde period."""
    planet: PlanetEnum = Field(description="Planet name")
    status: RetrogradeStatus = Field(description="Current status")
    retrograde_start_date: str = Field(description="Date retrograde begins (YYYY-MM-DD)")
    retrograde_end_date: str = Field(description="Date retrograde ends (YYYY-MM-DD)")
    duration_days: int = Field(description="Duration in days", ge=1)
    start_longitude: float = Field(description="Longitude when retrograde starts", ge=0, lt=360)
    end_longitude: float = Field(description="Longitude when retrograde ends", ge=0, lt=360)
    start_sign: str = Field(description="Sign when retrograde starts")
    end_sign: str = Field(description="Sign when retrograde ends")
    shadow_period_start: Optional[str] = Field(None, description="Pre-shadow period start")
    shadow_period_end: Optional[str] = Field(None, description="Post-shadow period end")
    areas_affected: List[str] = Field(
        default_factory=list,
        description="Life areas affected by this retrograde"
    )
    advice: str = Field(description="Guidance for navigating this retrograde")


class RetrogradeScheduleResponse(BaseModel):
    """Response model for retrograde schedule."""
    query_period: Dict[str, str] = Field(description="Queried date range")
    total_periods: int = Field(description="Total retrograde periods found", ge=0)
    retrograde_periods: List[RetrogradePeriodDetail] = Field(
        description="List of retrograde periods"
    )
    current_retrogrades: List[PlanetEnum] = Field(
        default_factory=list,
        description="Planets currently retrograde"
    )
    next_retrograde: Optional[RetrogradePeriodDetail] = Field(
        None,
        description="Next upcoming retrograde"
    )


class NatalComparisonRequest(BaseModel):
    """Request for comparing current transits to natal chart."""
    birth_date: str = Field(..., description="Birth date (YYYY-MM-DD)")
    birth_time: str = Field(..., description="Birth time (HH:MM)")
    birth_lat: float = Field(..., description="Birth latitude", ge=-90, le=90)
    birth_lon: float = Field(..., description="Birth longitude", ge=-180, le=180)
    transit_date: Optional[str] = Field(
        None,
        description="Transit date (YYYY-MM-DD), defaults to today"
    )
    ayanamsa: Optional[str] = Field("lahiri", description="Ayanamsa system")
    include_house_analysis: bool = Field(
        True,
        description="Include house-by-house transit analysis"
    )
    include_aspect_strength: bool = Field(
        True,
        description="Calculate and include aspect strength scores"
    )
    orb_tolerance: Optional[float] = Field(
        8.0,
        description="Maximum orb for aspects in degrees",
        ge=1.0,
        le=15.0
    )
    
    @field_validator('birth_date', 'transit_date')
    @classmethod
    def validate_date(cls, v: Optional[str]) -> Optional[str]:
        """Validate date format."""
        if v is None:
            return v
        try:
            datetime.strptime(v, "%Y-%m-%d")
            return v
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format")
    
    @field_validator('birth_time')
    @classmethod
    def validate_time(cls, v: str) -> str:
        """Validate time format."""
        try:
            datetime.strptime(v, "%H:%M")
            return v
        except ValueError:
            raise ValueError("Time must be in HH:MM format")


class TransitToNatalAspect(BaseModel):
    """Detailed aspect from transiting planet to natal planet."""
    transiting_planet: PlanetEnum
    transiting_position: float = Field(ge=0, lt=360)
    natal_planet: PlanetEnum
    natal_position: float = Field(ge=0, lt=360)
    aspect_type: Literal["conjunction", "sextile", "square", "trine", "opposition"]
    orb: float = Field(ge=0, description="Orb in degrees")
    is_applying: bool = Field(description="Whether aspect is applying")
    is_exact: bool = Field(description="Whether aspect is exact (orb < 1°)")
    strength_score: float = Field(ge=0, le=100, description="Aspect strength 0-100")
    nature: Literal["harmonious", "dynamic", "transformative"]
    interpretation: str = Field(min_length=10)


class TransitPositionInHouse(BaseModel):
    """A transiting planet's position in a natal house."""
    planet: PlanetEnum
    longitude: float = Field(ge=0, lt=360)
    house_number: int = Field(ge=1, le=12)
    house_sign: str = Field(description="Sign of the house cusp")
    degrees_from_cusp: float = Field(description="Degrees from house cusp")
    is_near_cusp: bool = Field(description="Within 3° of house cusp")
    house_lord: str = Field(description="Lord of the house") 
    

class HouseTransitDetail(BaseModel):
    """Detailed transit through natal house."""
    house_number: int = Field(ge=1, le=12)
    house_sign: str = Field(description="Sign on the house cusp")
    house_lord: str = Field(description="Ruling planet of the house")
    cusp_longitude: float = Field(ge=0, lt=360)
    
    transiting_planets: List[TransitPositionInHouse] = Field(
        default_factory=list,
        description="Planets currently transiting this house"
    )
    
    house_themes: List[str] = Field(
        default_factory=list,
        description="Life areas governed by this house"
    )
    
    current_focus: str = Field(min_length=10, description="Primary focus during this transit")
    
    opportunities: List[str] = Field(
        default_factory=list,
        description="Potential opportunities"
    )
    
    challenges: List[str] = Field(
        default_factory=list,
        description="Potential challenges"
    )
    
    recommendations: List[str] = Field(
        default_factory=list,
        description="Practical recommendations"
    )
    
    planet_count: int = Field(ge=0, description="Number of transiting planets")
    activity_level: str = Field(description="High/Medium/Low activity in this house")


class NatalComparisonResponse(BaseModel):
    """Response for natal comparison analysis."""
    analysis_date: str
    birth_info: Dict[str, str]
    
    transit_positions: List[TransitPlanetPosition]
    aspects_to_natal: List[TransitToNatalAspect]
    house_transits: List[HouseTransitDetail]
    
    # Raw VedicAspect objects for internal use (comprehensive chart service)
    vedic_aspects: List['VedicAspect'] = Field(default_factory=list, description="Raw Vedic aspects")
    
    most_active_houses: List[int] = Field(description="Houses with most transit activity")
    strongest_aspects: List[TransitToNatalAspect] = Field(description="Top 5 strongest aspects")
    
    overall_assessment: Dict[str, str] = Field(
        description="Overall energy and recommendations"
    )


class SignificantDatesRequest(BaseModel):
    """Request for significant transit dates."""
    start_date: str = Field(..., description="Start date (YYYY-MM-DD)")
    end_date: str = Field(..., description="End date (YYYY-MM-DD)")
    planets: Optional[List[PlanetEnum]] = Field(
        None,
        description="Planets to track (default: Jupiter, Saturn, Rahu, Ketu)"
    )
    event_types: Optional[List[Literal["sign_change", "retrograde", "station", "eclipse", "conjunction"]]] = Field(
        None,
        description="Types of events to include"
    )
    ayanamsa: Optional[str] = Field("lahiri", description="Ayanamsa system")
    
    @field_validator('start_date', 'end_date')
    @classmethod
    def validate_dates(cls, v: str) -> str:
        """Validate date format."""
        try:
            datetime.strptime(v, "%Y-%m-%d")
            return v
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format")


class SignificantDateEvent(BaseModel):
    """A significant transit event on a specific date."""
    event_date: str = Field(description="Date of event (YYYY-MM-DD)")
    event_type: Literal["sign_change", "retrograde_start", "retrograde_end", "station", "eclipse", "conjunction"]
    planet: PlanetEnum
    secondary_planet: Optional[PlanetEnum] = Field(None, description="For conjunctions")
    description: str = Field(min_length=10)
    significance_level: Literal["high", "medium", "low"]
    impact_duration: str = Field(description="How long the impact lasts")
    advice: str = Field(min_length=10)


class SignificantDatesResponse(BaseModel):
    """Response with significant transit dates."""
    query_period: Dict[str, str]
    total_events: int = Field(ge=0)
    events_by_date: Dict[str, List[SignificantDateEvent]]
    most_significant_dates: List[str] = Field(description="Dates with highest significance")
    monthly_summary: Dict[str, str] = Field(description="Summary for each month")


class AspectType(str, Enum):
    """Vedic aspect types."""
    OPPOSITION = "opposition"  # 7th aspect (all planets)
    TRINE = "trine"  # 5th/9th aspects
    SPECIAL = "special"  # Mars 4th/8th, Saturn 3rd/10th


class AspectNature(str, Enum):
    """Nature of Vedic aspect."""
    BENEFIC = "benefic"  # Harmonious, supportive
    MALEFIC = "malefic"  # Challenging, transformative
    NEUTRAL = "neutral"  # Mixed or neutral influence


class VedicAspect(BaseModel):
    """A Vedic aspect between two planets or points."""
    aspecting_planet: PlanetEnum = Field(description="Planet casting the aspect")
    aspecting_longitude: float = Field(ge=0, lt=360, description="Longitude of aspecting planet")
    aspected_planet: PlanetEnum = Field(description="Planet being aspected")
    aspected_longitude: float = Field(ge=0, lt=360, description="Longitude of aspected planet")
    
    aspect_type: AspectType = Field(description="Type of Vedic aspect")
    house_difference: int = Field(ge=1, le=12, description="House separation (1-12)")
    orb: float = Field(ge=0, description="Orb in degrees")
    
    is_exact: bool = Field(description="Whether aspect is exact (orb < 1°)")
    is_applying: bool = Field(description="Whether aspect is forming (applying) or separating")
    
    strength: float = Field(ge=0, le=100, description="Aspect strength score (0-100)")
    nature: AspectNature = Field(description="Nature of the aspect influence")
    
    interpretation: str = Field(min_length=10, description="Interpretation of the aspect")
    
    @field_validator('orb')
    @classmethod
    def validate_orb(cls, v: float) -> float:
        """Ensure orb is reasonable."""
        if v > 15.0:
            raise ValueError("Orb cannot exceed 15 degrees")
        return v


class AspectStrength(BaseModel):
    """Detailed breakdown of aspect strength calculation."""
    base_strength: float = Field(ge=0, le=100, description="Base strength from orb")
    planet_strength_modifier: float = Field(ge=0, le=100, description="Modifier based on planet's own strength")
    aspect_type_weight: float = Field(ge=0, le=1.0, description="Weight based on aspect type importance")
    final_strength: float = Field(ge=0, le=100, description="Final calculated strength")
    
    factors: Dict[str, float] = Field(
        default_factory=dict,
        description="Individual factors contributing to strength"
    )


class AspectPattern(BaseModel):
    """Pattern of aspects for a specific planet."""
    planet: PlanetEnum
    aspects_cast: List[VedicAspect] = Field(
        default_factory=list,
        description="Aspects this planet casts to others"
    )
    aspects_received: List[VedicAspect] = Field(
        default_factory=list,
        description="Aspects this planet receives from others"
    )
    
    total_aspects_cast: int = Field(ge=0)
    total_aspects_received: int = Field(ge=0)
    
    strongest_aspect_cast: Optional[VedicAspect] = None
    strongest_aspect_received: Optional[VedicAspect] = None
    
    overall_aspect_balance: str = Field(
        description="Overall balance: predominantly benefic/malefic/balanced"
    )


# ===================== Sade Sati Models =====================
class SadeSatiPhase(str, Enum):
    """Sade Sati phase enumeration."""
    RISING = "rising"      # Saturn in 12th from Moon
    PEAK = "peak"          # Saturn in 1st from Moon (most intense)
    SETTING = "setting"    # Saturn in 2nd from Moon


class SadeSatiPeriod(BaseModel):
    """A single Sade Sati phase period."""
    phase: SadeSatiPhase
    start_date: str = Field(description="Start date (YYYY-MM-DD)")
    end_date: str = Field(description="End date (YYYY-MM-DD)")
    duration_days: int = Field(ge=1)
    saturn_start_sign: str
    saturn_end_sign: str
    notes: Optional[str] = None


class SadeSatiStatus(BaseModel):
    """Complete Sade Sati status and analysis."""
    active: bool
    current_phase: Optional[SadeSatiPhase] = None
    current_phase_progress: Optional[float] = Field(
        default=None, ge=0, le=1.0, description="0..1 progress within current phase"
    )
    natal_moon_sign: str
    current_saturn_sign: str
    periods: List[SadeSatiPeriod] = Field(default_factory=list)
    total_duration_days: int = Field(ge=0)
    summary: str
    phase_advice: List[str] = Field(default_factory=list)


# ===================== Eclipse Models =====================
class EclipseType(str, Enum):
    """Eclipse type enumeration."""
    SOLAR = "solar"
    LUNAR = "lunar"


class EclipseSeverity(str, Enum):
    """Eclipse severity based on proximity to nodes."""
    TOTAL = "total"        # Very close to nodes (< 5°)
    PARTIAL = "partial"    # Moderate distance (5-12°)
    PENUMBRAL = "penumbral"  # Far from nodes (12-18°)


class EclipseEvent(BaseModel):
    """An eclipse event."""
    event_date: str = Field(description="Eclipse date (YYYY-MM-DD)")
    eclipse_type: EclipseType
    severity: EclipseSeverity
    magnitude: float = Field(ge=0, le=1.0, description="Proximity-based magnitude 0..1")
    sun_longitude: float = Field(ge=0, lt=360)
    moon_longitude: float = Field(ge=0, lt=360)
    node_longitude: float = Field(ge=0, lt=360, description="Rahu longitude")
    node_distance: float = Field(ge=0, description="Distance from node in degrees")
    eclipse_sign: str
    description: str


class EclipseImpact(BaseModel):
    """Eclipse impact on natal chart."""
    event: EclipseEvent
    natal_house_number: int = Field(ge=1, le=12)
    natal_house_sign: str
    house_themes_affected: List[str]
    impact_duration: str = Field(description="How long effects last")
    recommendations: List[str]
    vedic_remedies: List[str] = Field(default_factory=list)


# Error response model for consistent error handling
class TransitApiError(BaseModel):
    """Standardized error response."""
    error: str = Field(description="Error type")
    message: str = Field(description="Human-readable error message")
    details: Optional[Dict] = Field(None, description="Additional error details")
    timestamp: str = Field(description="ISO timestamp of error")
    request_id: Optional[str] = Field(None, description="Request ID for tracking")
