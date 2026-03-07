"""
Transit Models

Pydantic models for transit calculations, aspect analysis, and timing predictions.
"""

from pydantic import BaseModel, Field, validator, model_validator
from typing import List, Dict, Optional, Any
from datetime import datetime, date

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

class TransitRequest(BaseModel):
    """
    Request for transit analysis.
    
    Supports two input patterns:
    - Pattern A: Self-contained (birth_data + optional transit_date)
    - Pattern B: Legacy fields (birth_date, birth_time, coordinates)
    """
    
    # Pattern A: Self-contained
    birth_data: BirthDataRequest
    
    # Pattern B: Legacy fields (backward compatible)
    
    
    
    
    
    # Common fields
    transit_date: Optional[str] = Field(None, description="Transit date for analysis (defaults to current date)")
    transit_time: Optional[str] = Field(None, description="Transit time in HH:MM format (optional, defaults to noon)")
    transit_latitude: Optional[float] = Field(None, ge=-90, le=90, description="Latitude for transit location (defaults to birth location)")
    transit_longitude: Optional[float] = Field(None, ge=-180, le=180, description="Longitude for transit location (defaults to birth location)")
    transit_timezone: Optional[str] = Field(None, description="Timezone for transit location (defaults to birth timezone)")
    ayanamsha: Optional[str] = Field("lahiri", description="Ayanamsha system to use")
    
    # Common options
    include_aspects: Optional[bool] = True
    include_house_transits: Optional[bool] = True
    orb_degrees: Optional[float] = Field(1.0, ge=0.5, le=5.0)

    @validator('transit_date')
    def validate_date_format(cls, v):
        """Validate date format."""
        if v is None:
            return v
        try:
            datetime.strptime(v, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format")
        return v

    @validator('transit_time')
    def validate_time_format(cls, v):
        """Validate time format."""
        if v is None:
            return v
        try:
            datetime.strptime(v, "%H:%M")
        except ValueError:
            raise ValueError("Time must be in HH:MM format")
        return v

class FutureTransitRequest(BaseModel):
    """Request for future transit forecasting."""
    birth_date: str = Field(description="Birth date in YYYY-MM-DD format")
    birth_time: str = Field(description="Birth time in HH:MM format")
    birth_lat: float = Field(description="Birth latitude in decimal degrees")
    birth_lon: float = Field(description="Birth longitude in decimal degrees")
    start_date: str = Field(description="Start date for forecast in YYYY-MM-DD format")
    end_date: str = Field(description="End date for forecast in YYYY-MM-DD format")
    planets: Optional[List[str]] = Field(
        None,
        description="Specific planets to track (if None, track all)"
    )
    ayanamsha: Optional[str] = Field("lahiri", description="Ayanamsha system to use")

    @validator('birth_date', 'start_date', 'end_date')
    def validate_date_format(cls, v):
        """Validate date format."""
        try:
            datetime.strptime(v, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format")
        return v

    @validator('birth_time')
    def validate_time_format(cls, v):
        """Validate time format."""
        try:
            datetime.strptime(v, "%H:%M")
        except ValueError:
            raise ValueError("Time must be in HH:MM format")
        return v

class TransitPlanetPosition(BaseModel):
    """Current position of a transiting planet."""
    planet: str
    longitude: float = Field(description="Absolute longitude 0-360 degrees")
    sign: str = Field(description="Current zodiac sign")
    degrees_in_sign: float = Field(description="Degrees within the sign (0-30)")
    nakshatra: str = Field(description="Current nakshatra")
    pada: int = Field(description="Nakshatra pada (1-4)")
    house_from_natal_ascendant: int = Field(description="House number from birth ascendant")
    is_retrograde: bool = Field(description="Whether planet is retrograde")
    speed: float = Field(description="Current speed in degrees per day")

class TransitAspect(BaseModel):
    """Transit aspect to a natal planet."""
    transiting_planet: str = Field(description="Planet in transit")
    natal_planet: str = Field(description="Natal planet being aspected")
    aspect_type: str = Field(description="conjunction, sextile, square, trine, opposition")
    aspect_degree: int = Field(description="Aspect degree: 0, 60, 90, 120, 180")
    orb: float = Field(description="Distance from exact aspect in degrees")
    is_applying: bool = Field(description="True if aspect is applying (getting closer)")
    strength: str = Field(description="strong, moderate, weak")
    effect: str = Field(description="positive, neutral, challenging")
    interpretation: str = Field(description="What this aspect means")

class TransitHouseAnalysis(BaseModel):
    """Analysis of a transiting planet through a natal house."""
    planet: str
    house: int = Field(description="Natal house number (1-12)")
    house_meaning: str = Field(description="What this house signifies")
    effect: str = Field(description="How transit affects this house area")
    duration: str = Field(description="Approximate duration of this transit")
    advice: str = Field(description="Recommendations for this period")

class CurrentTransitsResponse(BaseModel):
    """Response for current transit analysis."""
    analysis_date: str = Field(description="Date of transit analysis")
    analysis_time: str = Field(description="Time of transit analysis")
    transit_location: Optional[Dict[str, Any]] = Field(
        None,
        description="Location used for transit calculation (important for Moon house positions)"
    )
    
    planetary_positions: List[TransitPlanetPosition] = Field(
        description="Current positions of all transiting planets"
    )
    
    aspects_to_natal: List[TransitAspect] = Field(
        description="Active aspects from transiting to natal planets"
    )
    
    house_transits: List[TransitHouseAnalysis] = Field(
        description="Analysis of transits through natal houses"
    )
    
    overall_energy: str = Field(
        description="Overall energy of current transits: positive, balanced, challenging"
    )
    
    key_themes: List[str] = Field(
        description="Main themes and focuses for this period"
    )
    
    recommendations: List[str] = Field(
        description="Practical advice for navigating current transits"
    )

class SignChangeEvent(BaseModel):
    """Predicted sign change event."""
    planet: str
    from_sign: str
    to_sign: str
    change_date: str = Field(description="Date of sign change")
    significance: str = Field(description="Why this change is important")

class AspectEvent(BaseModel):
    """Predicted aspect event."""
    transiting_planet: str
    natal_planet: str
    aspect_type: str
    exact_date: str = Field(description="Date when aspect becomes exact")
    effect_period_start: str = Field(description="When aspect influence begins")
    effect_period_end: str = Field(description="When aspect influence ends")
    significance: str = Field(description="Why this aspect is important")
    advice: str = Field(description="How to work with this aspect")

class RetrogradePeriod(BaseModel):
    """Retrograde period prediction."""
    planet: str
    retrograde_start: str = Field(description="Date retrograde begins")
    retrograde_end: str = Field(description="Date retrograde ends")
    affected_houses: List[int] = Field(description="Natal houses affected")
    areas_of_life: List[str] = Field(description="Life areas to review/revise")
    advice: str = Field(description="Guidance for this retrograde period")

class FutureTransitsResponse(BaseModel):
    """Response for future transit forecasting."""
    forecast_period: Dict[str, str] = Field(
        description="Start and end dates of forecast period"
    )
    
    sign_changes: List[SignChangeEvent] = Field(
        description="Predicted sign changes for tracked planets"
    )
    
    major_aspects: List[AspectEvent] = Field(
        description="Significant aspect events in the forecast period"
    )
    
    retrograde_periods: List[RetrogradePeriod] = Field(
        description="Retrograde periods for applicable planets"
    )
    
    most_significant_dates: List[Dict[str, str]] = Field(
        description="Most important dates and their significance"
    )
    
    monthly_themes: Dict[str, List[str]] = Field(
        description="Key themes for each month in the forecast period"
    )

class TransitErrorResponse(BaseModel):
    """Error response for transit calculations."""
    error: str = Field(description="Error type")
    message: str = Field(description="Detailed error message")
    details: Optional[Dict] = Field(None, description="Additional error details")
