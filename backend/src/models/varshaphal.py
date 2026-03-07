"""
Varshaphal (Annual Charts) Data Models

Pydantic models for Varshaphal API requests and responses.
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Dict, Optional


class SolarReturnTime(BaseModel):
    """Solar return moment details."""
    year: int = Field(..., description="Year of solar return")
    return_datetime: datetime = Field(..., description="Exact moment of solar return")
    sun_longitude: float = Field(..., description="Sun's longitude at return moment")
    location: Dict = Field(..., description="Location of solar return")


class TajikaAspect(BaseModel):
    """Tajika aspect between planets."""
    aspect_type: str = Field(..., description="Type: conjunction, opposition, trine, square, sextile")
    from_planet: str = Field(..., description="Planet forming the aspect")
    to_planet: str = Field(..., description="Planet receiving the aspect")
    separation_degrees: float = Field(..., description="Angular separation in degrees")
    orb: float = Field(..., description="Orb (deviation from exact aspect)")
    strength: float = Field(..., ge=0, le=1, description="Aspect strength (0-1)")
    is_applying: bool = Field(..., description="Whether aspect is applying or separating")
    exactness: float = Field(..., ge=0, le=1, description="How exact the aspect is (0-1)")


class MuddaDashaPeriod(BaseModel):
    """Enhanced Mudda Dasha period with comprehensive analysis."""
    planet: str = Field(..., description="Planet ruling this period")
    start_date: str = Field(..., description="Period start date (ISO 8601)")
    end_date: str = Field(..., description="Period end date (ISO 8601)")
    duration_days: int = Field(..., description="Duration in days")
    
    # Planet details in annual chart
    planet_house: int = Field(..., ge=1, le=12, description="House position in annual chart")
    planet_sign: str = Field(..., description="Sign position")
    planet_degree: float = Field(..., description="Degree in sign")
    
    # Interpretations
    key_themes: List[str] = Field(..., description="Main themes for this period")
    life_focus: List[str] = Field(..., description="Life areas to focus on")
    favorable_activities: List[str] = Field(..., description="Favorable activities")
    things_to_avoid: List[str] = Field(..., description="Things to avoid")
    
    # Month correlation
    months_covered: List[str] = Field(..., description="Calendar months this period covers")
    
    # Strength
    period_strength: str = Field(..., description="Strong/Moderate/Weak")
    overall_outlook: str = Field(..., description="Overall outlook for period")


class MuddaDashaSystem(BaseModel):
    """Complete Mudda Dasha for the year."""
    year: int = Field(..., description="Year")
    solar_return_date: str = Field(..., description="Solar return date")
    varshesh_planet: str = Field(..., description="Starting planet (Year Lord)")
    
    periods: List[MuddaDashaPeriod] = Field(..., description="All Mudda periods")
    
    # Analysis
    most_favorable_period: str = Field(..., description="Most favorable period")
    most_challenging_period: str = Field(..., description="Most challenging period")
    key_transition_dates: List[str] = Field(..., description="Important period change dates")
    
    metadata: Dict = Field(default_factory=dict, description="Calculation metadata")


class Muntha(BaseModel):
    """Muntha (Progressed Ascendant) position and analysis."""
    sign: str = Field(..., description="Zodiac sign of Muntha")
    sign_number: int = Field(..., ge=1, le=12, description="Sign number (1-12)")
    age: int = Field(..., description="Completed years of age")
    house_in_annual_chart: int = Field(..., ge=1, le=12, description="Muntha's house position in annual chart")
    lord: str = Field(..., description="Lord of Muntha sign")
    effect: str = Field(..., description="Effect based on house position")
    interpretation: str = Field(..., description="Detailed interpretation")


class Varshesh(BaseModel):
    """Varshesh (Year Lord) - Planet ruling the year."""
    planet: str = Field(..., description="Planet ruling the year")
    reason: str = Field(..., description="Why this planet is Varshesh")
    yearly_theme: str = Field(..., description="Overall theme for the year")
    strength: Optional[float] = Field(None, ge=0, le=60, description="Shadbala strength if available")
    house_position: int = Field(..., ge=1, le=12, description="House position in annual chart")
    sign: str = Field(..., description="Sign position")
    interpretation: str = Field(..., description="Detailed yearly interpretation")


class Nakshatra(BaseModel):
    """Nakshatra details."""
    number: int = Field(..., ge=1, le=27, description="Nakshatra number (1-27)")
    name: str = Field(..., description="Nakshatra name")
    pada: int = Field(..., ge=1, le=4, description="Pada (quarter) number")


class Saham(BaseModel):
    """Enhanced Saham (Arabic part) with comprehensive analysis."""
    name: str = Field(..., description="Name of the Saham")
    sanskrit_name: Optional[str] = Field(None, description="Sanskrit name")
    longitude: float = Field(..., ge=0, lt=360, description="Longitude in degrees")
    sign: str = Field(..., description="Zodiac sign")
    sign_number: int = Field(..., ge=1, le=12, description="Sign number (1-12)")
    house: int = Field(..., ge=1, le=12, description="House in annual chart")
    degree_in_sign: float = Field(..., ge=0, lt=30, description="Degrees within sign")
    nakshatra: Nakshatra = Field(..., description="Nakshatra details")
    
    # Meaning and interpretation
    meaning: str = Field(..., description="What this Saham signifies")
    formula: str = Field(..., description="Calculation formula")
    interpretation: str = Field(..., description="Interpretation for this placement")
    yearly_significance: List[str] = Field(..., description="Key themes for the year")
    
    # Strength assessment
    strength: str = Field(..., description="Strong/Moderate/Weak")
    favorable: bool = Field(..., description="Generally favorable placement?")
    
    # Aspects and associations
    aspected_by: List[str] = Field(default_factory=list, description="Planets aspecting this Saham")
    conjunct_with: List[str] = Field(default_factory=list, description="Planets conjunct this Saham")
    
    # Recommendations
    favorable_activities: List[str] = Field(default_factory=list, description="Recommended activities")
    things_to_avoid: List[str] = Field(default_factory=list, description="Things to be cautious about")


class SahamCollection(BaseModel):
    """All Sahams for the year."""
    punya_saham: Saham = Field(..., description="Part of Fortune")
    mrityu_saham: Saham = Field(..., description="Part of Death/Longevity (health focus)")
    vidya_saham: Saham = Field(..., description="Part of Learning")
    vivaha_saham: Saham = Field(..., description="Part of Marriage")
    rajya_saham: Saham = Field(..., description="Part of Kingdom/Authority")
    
    # Summary
    most_favorable: str = Field(..., description="Which Saham is strongest")
    key_focus_areas: List[str] = Field(..., description="Main areas to focus based on Sahams")
    overall_assessment: str = Field(..., description="Overall Saham assessment")


class TajikaYogaType(str):
    """Types of Tajik Yogas."""
    ISHRAF = "Ishraf"
    ITTHASALA = "Itthasala"
    IKABALA = "Ikabala"
    YAMAYA = "Yamaya"


class TajikaYoga(BaseModel):
    """Enhanced Tajik Yoga with comprehensive details."""
    name: str = Field(..., description="Yoga name with planets")
    type: str = Field(..., description="Ishraf/Itthasala/Ikabala/Yamaya")
    planets_involved: List[str] = Field(..., description="Planets forming this yoga")
    
    # Technical details
    details: Dict = Field(..., description="Technical yoga formation details")
    orb: Optional[float] = Field(None, description="Orb in degrees (if applicable)")
    exact_date: Optional[str] = Field(None, description="When yoga becomes exact")
    
    # Interpretation
    effect: str = Field(..., description="What this yoga indicates")
    strength: str = Field(..., description="Strong/Moderate/Weak")
    benefic: bool = Field(..., description="Generally benefic or malefic")
    
    # Manifestation
    timing: str = Field(..., description="When effects likely to manifest")
    life_areas_affected: List[str] = Field(..., description="Life areas affected")
    favorable_activities: List[str] = Field(default_factory=list, description="Favorable activities")
    
    # Classical reference
    classical_description: Optional[str] = Field(None, description="Classical reference")


class TajikaYogaCollection(BaseModel):
    """All Tajik Yogas in the year."""
    ishraf_yogas: List[TajikaYoga] = Field(default_factory=list, description="Ishraf yogas detected")
    itthasala_yogas: List[TajikaYoga] = Field(default_factory=list, description="Itthasala yogas detected")
    ikabala_yogas: List[TajikaYoga] = Field(default_factory=list, description="Ikabala yogas detected")
    yamaya_yogas: List[TajikaYoga] = Field(default_factory=list, description="Yamaya yogas detected")
    
    total_count: int = Field(..., description="Total number of yogas")
    strongest_yoga: Optional[str] = Field(None, description="Strongest yoga present")
    overall_effect: str = Field(..., description="Overall effect of all yogas")


class MonthlyHighlight(BaseModel):
    """Highlight for one month."""
    month: str = Field(..., description="Month name (e.g., 'January 2027')")
    month_number: int = Field(..., ge=1, le=12, description="Month number (1-12)")
    
    # Ruling influences
    mudda_planet: str = Field(..., description="Planet ruling this month")
    mudda_start: str = Field(..., description="Mudda period start date")
    mudda_end: str = Field(..., description="Mudda period end date")
    
    # Key focus
    primary_theme: str = Field(..., description="Primary theme for the month")
    key_focus_areas: List[str] = Field(..., description="Key focus areas")
    
    # Guidance
    favorable_activities: List[str] = Field(..., description="Favorable activities")
    caution_areas: List[str] = Field(..., description="Areas of caution")
    
    # Sahams influence
    active_sahams: List[Dict] = Field(default_factory=list, description="Sahams affecting this month")
    
    # Yogas
    active_yogas: List[str] = Field(default_factory=list, description="Active yogas this month")
    
    # Overall
    overall_outlook: str = Field(..., description="Overall outlook")
    success_probability: str = Field(..., description="High/Medium/Low")


class MonthlyPredictions(BaseModel):
    """Complete monthly predictions for the year."""
    year: int = Field(..., description="Year")
    months: Dict[str, MonthlyHighlight] = Field(..., description="Monthly highlights")
    
    # Summary
    best_months: List[str] = Field(..., description="Best months of the year")
    challenging_months: List[str] = Field(..., description="Challenging months")
    key_dates: List[Dict] = Field(default_factory=list, description="Important dates throughout year")


class VarshaphalChart(BaseModel):
    """Complete Enhanced Varshaphal (Annual) chart with all Tajik components."""
    year: int = Field(..., description="Year of solar return")
    solar_return_time: SolarReturnTime = Field(..., description="Solar return moment details")
    natal_chart_id: Optional[str] = Field(None, description="Reference to natal chart")
    
    # Chart data
    planetary_positions: Dict = Field(..., description="Planetary positions at solar return")
    ascendant: float = Field(..., description="Ascendant longitude")
    houses: Dict = Field(..., description="House cusps and data")
    
    # Key annual elements
    muntha: Muntha = Field(..., description="Muntha (progressed ascendant)")
    varshesh: Varshesh = Field(..., description="Varshesh (year lord)")
    
    # ENHANCEMENT 1: Comprehensive Sahams
    sahams: SahamCollection = Field(..., description="All 5 essential Sahams with analysis")
    
    # ENHANCEMENT 2: Tajik Yogas (4 types)
    tajika_yogas: TajikaYogaCollection = Field(..., description="All Tajik Yogas detected")
    
    # ENHANCEMENT 3: Enhanced Mudda Dasha
    mudda_dasha: MuddaDashaSystem = Field(..., description="Complete Mudda Dasha system")
    
    # ENHANCEMENT 4: Monthly Predictions
    monthly_predictions: MonthlyPredictions = Field(..., description="Month-by-month predictions")
    
    # Tajika aspects (degree-based)
    tajika_aspects: List[TajikaAspect] = Field(..., description="Tajika aspects")
    
    # Predictions
    yearly_themes: List[str] = Field(default_factory=list, description="Major themes for the year")
    quarterly_predictions: Dict[str, List[str]] = Field(
        default_factory=dict,
        description="Predictions by quarter (Q1, Q2, Q3, Q4)"
    )
    key_dates: List[Dict] = Field(default_factory=list, description="Important dates during the year")
    
    # Life area outlooks
    career_outlook: str = Field(..., description="Career and profession outlook")
    relationship_outlook: str = Field(..., description="Relationships and marriage outlook")
    health_outlook: str = Field(..., description="Health and vitality outlook")
    financial_outlook: str = Field(..., description="Financial and wealth outlook")
    
    # Comparison with natal
    natal_comparison: Optional[Dict] = Field(None, description="Comparison with natal chart")
    
    # Legacy field for backward compatibility
    predictions: Optional[Dict] = Field(None, description="Legacy predictions field")


class VarshaphalRequest(BaseModel):
    """Request for Varshaphal calculation."""
    name: str = Field(..., description="Person's name")
    birth_datetime: datetime = Field(..., description="Birth datetime")
    latitude: float = Field(..., ge=-90, le=90, description="Birth latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Birth longitude")
    location_name: str = Field(..., description="Birth location name")
    timezone: str = Field(..., description="IANA timezone identifier")
    return_year: int = Field(..., description="Year for annual chart")
    ayanamsa_type: Optional[str] = Field("lahiri", description="Ayanamsa system")


class SolarReturnTimeRequest(BaseModel):
    """Request for solar return time only."""
    natal_sun_longitude: float = Field(..., ge=0, lt=360, description="Natal Sun longitude")
    year: int = Field(..., description="Year for solar return")
    timezone: str = Field("UTC", description="IANA timezone identifier")


class MuddaDashaRequest(BaseModel):
    """Request for Mudda Dasha calculation."""
    varshaphal_ascendant: float = Field(..., ge=0, lt=360, description="Annual chart ascendant")
    solar_return_date: datetime = Field(..., description="Solar return date")


class SahamsRequest(BaseModel):
    """Request for Sahams calculation."""
    varshaphal_chart: Dict = Field(..., description="Annual chart data")
    natal_ascendant: float = Field(..., ge=0, lt=360, description="Natal ascendant")


class TajikaYogasRequest(BaseModel):
    """Request for Tajika yoga detection."""
    varshaphal_chart: Dict = Field(..., description="Annual chart data")
    tajika_aspects: List[Dict] = Field(..., description="Calculated Tajika aspects")
