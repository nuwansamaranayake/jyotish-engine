"""
Dagdha Lagna Models

Pydantic models for Dagdha Lagna (Burnt Ascendant) muhurta analysis.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from enum import Enum


class Weekday(str, Enum):
    """Days of the week"""
    MONDAY = "Monday"
    TUESDAY = "Tuesday"
    WEDNESDAY = "Wednesday"
    THURSDAY = "Thursday"
    FRIDAY = "Friday"
    SATURDAY = "Saturday"
    SUNDAY = "Sunday"


class DagdhaVerdict(str, Enum):
    """Final Dagdha verdict"""
    DAGDHA = "DAGDHA - INAUSPICIOUS"
    SAFE = "SAFE"
    SAFE_WITH_CANCELLATION = "SAFE (Dagdha cancelled)"


class DagdhaQuality(str, Enum):
    """Quality levels for Dagdha Lagna"""
    DAGDHA = "dagdha"  # Burnt/Inauspicious
    FAVORABLE = "favorable"  # Good for activities
    NEUTRAL = "neutral"  # Neither good nor bad


class DagdhaSeverity(str, Enum):
    """Severity of Dagdha"""
    CRITICAL = "critical"  # Avoid completely
    HIGH = "high"  # Strong caution
    MODERATE = "moderate"  # Some caution
    LOW = "low"  # Minor caution
    NONE = "none"  # No issue


class DagdhaLagnaCheck(BaseModel):
    """Single Dagdha Lagna check result"""
    weekday: str = Field(description="Day of week")
    ascendant_sign: str = Field(description="Rising sign")
    ascendant_degree: float = Field(description="Exact ascendant degree 0-360")
    is_dagdha: bool = Field(description="Whether this is Dagdha Lagna")
    quality: DagdhaQuality
    severity: DagdhaSeverity
    interpretation: str = Field(description="Human-readable interpretation")
    
    # Timing details
    datetime: str = Field(description="ISO format datetime")
    location: Dict = Field(description="Location coordinates")
    

class ActivitySuitability(BaseModel):
    """Suitability of time for specific activity"""
    activity_type: str = Field(description="Type of activity")
    suitable: bool = Field(description="Whether suitable for this time")
    reasons: List[str] = Field(default_factory=list)
    alternative_suggestion: Optional[str] = None


class DagdhaLagnaMuhurta(BaseModel):
    """Complete Dagdha Lagna muhurta analysis"""
    check_result: DagdhaLagnaCheck
    
    # Activity-specific analysis
    activities: List[ActivitySuitability] = Field(
        default_factory=list,
        description="Suitability for various activities"
    )
    
    # General recommendations
    general_suitability: str = Field(
        description="Overall assessment of this time"
    )
    precautions: List[str] = Field(
        default_factory=list,
        description="What to avoid at this time"
    )
    favorable_activities: List[str] = Field(
        default_factory=list,
        description="What can be done at this time"
    )
    
    # Reference data
    reference: Dict = Field(
        default_factory=dict,
        description="Dagdha Lagna reference table"
    )
    
    metadata: Dict = Field(default_factory=dict)


class DagdhaAnalysis(BaseModel):
    """Analysis of Dagdha Lagna for a specific time"""
    date_time: str = Field(description="ISO format datetime")
    weekday: Weekday
    ascendant_sign: str
    ascendant_degree: float
    
    # Dagdha status
    is_dagdha_combination: bool = Field(
        description="Whether weekday+sign combination is Dagdha"
    )
    dagdha_sign_for_day: str = Field(
        description="The prohibited sign for this weekday"
    )
    
    # Cancellation (Bhanga)
    cancellation_present: bool
    cancellation_reason: Optional[str] = None
    moon_sign: Optional[str] = None
    
    # Final verdict
    final_verdict: DagdhaVerdict
    severity: str = Field(
        description="high/medium/low/none"
    )
    recommendation: str
    
    # Additional context
    suitable_for: List[str] = Field(
        default_factory=list,
        description="Activities suitable/unsuitable for this timing"
    )


class SafeTimeWindow(BaseModel):
    """Safe (non-Dagdha) time window"""
    start_time: str = Field(description="HH:MM format")
    end_time: Optional[str] = Field(None, description="HH:MM format")
    ascendant_sign: str
    ascendant_degree_range: str
    status: str
    quality: str = Field(description="Excellent/Good/Average/Poor")
    panchanga_details: Optional[dict] = None


class DagdhaLagnaMuhurtaNew(BaseModel):
    """Dagdha Lagna analysis for muhurta (electional astrology)"""
    date: str = Field(description="YYYY-MM-DD")
    location: dict = Field(description="lat, lon, name")
    requested_time: Optional[str] = None
    
    # Analysis
    analysis: DagdhaAnalysis
    
    # Alternatives if Dagdha
    safe_windows: List[SafeTimeWindow] = Field(
        default_factory=list,
        description="Alternative safe timings on same day"
    )
    
    # Reference table
    dagdha_table: dict = Field(
        description="Complete Dagdha Lagna reference table"
    )
    
    metadata: Dict = Field(default_factory=dict)


class DagdhaNatalAnalysis(BaseModel):
    """Dagdha Lagna analysis for natal chart"""
    chart_id: str
    birth_datetime: str
    birth_weekday: Weekday
    ascendant_sign: str
    
    # Dagdha status at birth
    is_dagdha_birth: bool
    dagdha_details: DagdhaAnalysis
    
    # Interpretation
    life_impact: str = Field(
        description="How Dagdha birth affects life"
    )
    challenges: List[str]
    remedies: List[str]
    
    # Nullification factors
    nullification_factors: List[str] = Field(
        description="Factors that reduce Dagdha effects"
    )


class DagdhaLagnaReference(BaseModel):
    """Reference table for Dagdha Lagnas"""
    dagdha_combinations: Dict[str, List[str]] = Field(
        description="Weekday -> List of Dagdha signs"
    )
    source: str = Field(
        default="Muhurta Chintamani (Classical Text)",
        description="Source text"
    )
    usage_guidelines: str = Field(
        description="How to use this information"
    )
