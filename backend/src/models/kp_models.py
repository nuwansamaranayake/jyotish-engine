"""
Pydantic Models for KP Astrology

Data structures for Krishnamurti Paddhati (KP) system including:
- Sub-lord information
- KP houses (Placidus)
- Significators (7-rule system)
- Event predictions
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime


# ============= NAKSHATRA & SUB-LORD =============

class KPNakshatraInfo(BaseModel):
    """Nakshatra information in KP context."""
    index: int = Field(ge=0, le=26, description="Nakshatra index (0-26)")
    name: str = Field(description="Nakshatra name")
    lord: str = Field(description="Nakshatra lord (star lord)")
    pada: int = Field(ge=1, le=4, description="Pada (1-4)")
    longitude: float = Field(description="Absolute longitude in degrees")


class StarLordBalance(BaseModel):
    """Remaining dasha balance for star lord."""
    years: int = Field(ge=0, description="Years remaining")
    months: int = Field(ge=0, le=11, description="Months remaining")
    days: int = Field(ge=0, le=31, description="Days remaining")
    total_days: float = Field(description="Total remaining days")


class KPSubLordPosition(BaseModel):
    """Complete KP sub-lord information for a planetary position."""
    longitude: float = Field(description="Absolute longitude (0-360)")
    sign: int = Field(ge=0, le=11, description="Sign number (0-11)")
    sign_name: str = Field(description="Sign name")
    degree_in_sign: float = Field(ge=0, lt=30, description="Degree within sign")
    nakshatra: KPNakshatraInfo = Field(description="Nakshatra details")
    star_lord: str = Field(description="Star lord (nakshatra lord)")
    sub_lord: str = Field(description="Sub-lord (most important in KP)")
    sub_sub_lord: str = Field(description="Sub-sub-lord (finer division)")
    star_lord_balance: StarLordBalance = Field(description="Remaining dasha balance")
    kp_number: int = Field(ge=1, le=249, description="KP cusp sub number (1-249)")


class KPPlanetPosition(BaseModel):
    """Planet position with KP analysis."""
    planet: str = Field(description="Planet name")
    kp_position: KPSubLordPosition = Field(description="KP sub-lord details")
    house: int = Field(ge=1, le=12, description="House in Placidus system")
    significations: List[int] = Field(
        description="Houses this planet signifies (1-12)"
    )
    strong_significations: List[int] = Field(
        description="Houses with strong signification"
    )


# ============= KP HOUSES (PLACIDUS) =============

class KPHouseCusp(BaseModel):
    """KP house cusp with sub-lord analysis."""
    house_number: int = Field(ge=1, le=12, description="House number")
    cusp_longitude: float = Field(description="Cusp longitude (0-360)")
    sign: int = Field(ge=0, le=11, description="Sign number")
    sign_name: str = Field(description="Sign name")
    degree_in_sign: float = Field(ge=0, lt=30, description="Degree in sign")
    star_lord: str = Field(description="Star lord of cusp")
    sub_lord: str = Field(description="Sub-lord of cusp (critical for KP)")
    sub_sub_lord: str = Field(description="Sub-sub-lord")
    nakshatra: KPNakshatraInfo = Field(description="Nakshatra of cusp")
    kp_number: int = Field(ge=1, le=249, description="KP sub number")


class KPHouseSystem(BaseModel):
    """Complete KP Placidus house system."""
    cusps: Dict[int, KPHouseCusp] = Field(
        description="House cusps (1-12) with sub-lord info"
    )
    ascendant: KPSubLordPosition = Field(description="Ascendant with KP analysis")
    mc: float = Field(description="Midheaven (MC) longitude")
    house_system: str = Field(default="Placidus", description="House system used")
    ayanamsa: str = Field(default="KRISHNAMURTI", description="Ayanamsa used")


# ============= SIGNIFICATORS (7-RULE SYSTEM) =============

class KPSignificatorRules(BaseModel):
    """Breakdown of significators by the 7-rule system."""
    rule1_planets: List[str] = Field(
        description="Planets in star of occupants (strongest)"
    )
    rule2_planets: List[str] = Field(
        description="Planets in star of house lord"
    )
    rule3_planets: List[str] = Field(
        description="Planets occupying the house"
    )
    rule4_planets: List[str] = Field(
        default=[],
        description="Planets aspecting the house (optional)"
    )
    rule5_planets: List[str] = Field(
        description="Planets in star of sign occupants"
    )
    rule6_planets: List[str] = Field(
        description="Planets in star of sign lord"
    )
    rule7_planets: List[str] = Field(
        description="House lord itself"
    )


class KPHouseSignificators(BaseModel):
    """Significators for a single house."""
    house_number: int = Field(ge=1, le=12, description="House number")
    cusp_sub_lord: str = Field(description="Sub-lord of cusp (primary significator)")
    rules_breakdown: KPSignificatorRules = Field(description="7-rule breakdown")
    all_significators: List[str] = Field(
        description="All significators ordered by strength"
    )
    strong_significators: List[str] = Field(
        description="Strong significators (rules 1-3)"
    )


class KPSignificatorAnalysis(BaseModel):
    """Complete significator analysis for all houses."""
    houses: Dict[int, KPHouseSignificators] = Field(
        description="Significators for each house (1-12)"
    )
    planet_significations: Dict[str, List[int]] = Field(
        description="Houses signified by each planet"
    )
    planet_strong_significations: Dict[str, List[int]] = Field(
        description="Houses strongly signified by each planet"
    )


# ============= EVENT PREDICTIONS =============

class KPEventHouses(BaseModel):
    """Houses associated with specific life events."""
    marriage: List[int] = Field(default=[2, 7, 11], description="Houses for marriage")
    career: List[int] = Field(default=[2, 6, 10, 11], description="Houses for career")
    education: List[int] = Field(default=[4, 5, 9, 11], description="Houses for education")
    wealth: List[int] = Field(default=[2, 11], description="Houses for wealth")
    children: List[int] = Field(default=[2, 5, 11], description="Houses for children")
    travel: List[int] = Field(default=[3, 9, 12], description="Houses for travel")
    health: List[int] = Field(default=[1, 6, 8], description="Houses for health")
    spirituality: List[int] = Field(default=[5, 8, 9, 12], description="Houses for spirituality")


class KPEventPromise(BaseModel):
    """Analysis of whether a planet promises an event."""
    planet: str = Field(description="Planet being analyzed")
    event_type: str = Field(description="Type of event (marriage, career, etc.)")
    event_houses: List[int] = Field(description="Houses required for this event")
    signified_houses: List[int] = Field(
        description="Houses signified by this planet"
    )
    strong_signified_houses: List[int] = Field(
        description="Houses strongly signified"
    )
    promises_event: bool = Field(
        description="Whether planet promises the event"
    )
    promises_strongly: bool = Field(
        description="Whether promise is strong"
    )
    signification_percentage: float = Field(
        ge=0, le=100,
        description="Percentage of required houses signified"
    )
    strong_signification_percentage: float = Field(
        ge=0, le=100,
        description="Percentage strongly signified"
    )
    reasoning: str = Field(description="Human-readable reasoning")


class KPDashaPrediction(BaseModel):
    """KP prediction for a dasha/bhukti period."""
    dasha_planet: str = Field(description="Mahadasha planet")
    bhukti_planet: Optional[str] = Field(None, description="Bhukti planet")
    period_start: Optional[datetime] = Field(None, description="Period start date")
    period_end: Optional[datetime] = Field(None, description="Period end date")
    event_promises: List[KPEventPromise] = Field(
        description="Events this period may deliver"
    )
    favorable_events: List[str] = Field(
        description="Events with strong promise"
    )
    possible_events: List[str] = Field(
        description="Events with partial promise"
    )
    unlikely_events: List[str] = Field(
        description="Events unlikely to manifest"
    )


# ============= COMPLETE KP ANALYSIS =============

class KPAnalysis(BaseModel):
    """
    Complete KP Astrology Analysis.
    
    This is the main model that aggregates all KP calculations
    and can be optionally included in the comprehensive chart.
    """
    enabled: bool = Field(
        default=True,
        description="Whether KP analysis is included"
    )
    house_system: KPHouseSystem = Field(
        description="Placidus houses with sub-lord analysis"
    )
    planet_positions: Dict[str, KPPlanetPosition] = Field(
        description="All planets with KP analysis"
    )
    significators: KPSignificatorAnalysis = Field(
        description="7-rule significator analysis"
    )
    event_houses: KPEventHouses = Field(
        description="House combinations for various events"
    )
    current_dasha_analysis: Optional[KPDashaPrediction] = Field(
        None,
        description="KP analysis of current dasha period"
    )
    comparison_with_vedic: Optional[Dict] = Field(
        None,
        description="Comparison between KP Placidus and Vedic Whole Sign houses"
    )
    metadata: Dict = Field(
        default={
            "system": "Krishnamurti Paddhati",
            "version": "1.0",
            "sub_divisions": 249,
            "house_system": "Placidus",
            "ayanamsa": "KRISHNAMURTI"
        },
        description="KP system metadata"
    )


# ============= LOOKUP & REFERENCE =============

class KPSubLordLookup(BaseModel):
    """Lookup table for sub-lord at any longitude."""
    longitude: float = Field(description="Query longitude")
    sub_lord_info: KPSubLordPosition = Field(description="Sub-lord details")


class KPRulingPlanets(BaseModel):
    """Ruling planets at a specific moment (KP horary)."""
    ascendant_sub_lord: str = Field(description="Ascendant sub-lord")
    moon_star_lord: str = Field(description="Moon's star lord")
    moon_sub_lord: str = Field(description="Moon's sub-lord")
    day_lord: str = Field(description="Weekday lord")
    ruling_planets: List[str] = Field(
        description="Combined ruling planets for the moment"
    )
    query_time: datetime = Field(description="Time of query")


# ============= API REQUEST/RESPONSE MODELS =============

class KPAnalysisRequest(BaseModel):
    """Request for KP analysis."""
    include_significators: bool = Field(
        default=True,
        description="Include 7-rule significator analysis"
    )
    include_event_analysis: bool = Field(
        default=True,
        description="Include event promise analysis"
    )
    include_dasha_analysis: bool = Field(
        default=False,
        description="Include current dasha KP analysis"
    )
    include_comparison: bool = Field(
        default=False,
        description="Compare with Whole Sign houses"
    )
    ayanamsa: str = Field(
        default="KRISHNAMURTI",
        description="Ayanamsa to use (KRISHNAMURTI, LAHIRI, etc.)"
    )


class KPSubLordQueryRequest(BaseModel):
    """Request for sub-lord lookup."""
    longitude: float = Field(
        ge=0, lt=360,
        description="Longitude in degrees (0-360)"
    )


class KPSubLordQueryResponse(BaseModel):
    """Response for sub-lord lookup."""
    query_longitude: float = Field(description="Query longitude")
    result: KPSubLordPosition = Field(description="Sub-lord information")


class KPEventQueryRequest(BaseModel):
    """Request for event promise query."""
    event_type: str = Field(
        description="Event type: marriage, career, education, etc."
    )
    planet: Optional[str] = Field(
        None,
        description="Specific planet to analyze (optional, analyzes all if not provided)"
    )


class KPEventQueryResponse(BaseModel):
    """Response for event promise query."""
    event_type: str = Field(description="Event type queried")
    event_houses: List[int] = Field(description="Houses required for event")
    promises: List[KPEventPromise] = Field(
        description="Promise analysis for relevant planets"
    )
    summary: str = Field(description="Summary of event promise")
