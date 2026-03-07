"""
Pydantic Models for Nadi Astrology

Data structures for Nadi astrology system including:
- Amsha information (150 and 249 divisions)
- Karmic themes
- Special amsha flags
- Planetary amsha analysis
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional


# ============= AMSHA INFORMATION =============

class NadiNakshatraInfo(BaseModel):
    """Nakshatra information in Nadi context."""
    index: int = Field(ge=0, le=26, description="Nakshatra index (0-26)")
    name: str = Field(description="Nakshatra name")
    lord: str = Field(description="Nakshatra lord")
    pada: int = Field(ge=1, le=4, description="Pada (1-4)")


class NadiAmshaPosition(BaseModel):
    """Complete Nadi amsha information for a position."""
    longitude: float = Field(description="Absolute longitude (0-360)")
    amsha_150: int = Field(ge=1, le=150, description="150-fold amsha number")
    amsha_249: int = Field(ge=1, le=249, description="249-fold amsha number")
    theme_number: int = Field(ge=1, le=150, description="Karmic theme number")
    theme_name: str = Field(description="Name of karmic theme")
    theme_description: str = Field(description="Theme description")
    theme_category: str = Field(description="Theme category")
    special_flags: List[str] = Field(
        default=[],
        description="Special amsha flags (Kalpavriksha, Raja Yoga, etc.)"
    )
    strength: int = Field(
        ge=0, le=100,
        description="Theme manifestation strength (0-100)"
    )
    positive_significations: List[str] = Field(
        description="Positive karmic patterns"
    )
    challenging_significations: List[str] = Field(
        description="Challenging karmic patterns"
    )
    remedial_measures: List[str] = Field(
        description="Suggested remedies"
    )


class NadiPlanetAmsha(BaseModel):
    """Planet position with Nadi amsha analysis."""
    planet: str = Field(description="Planet name")
    amsha_info: NadiAmshaPosition = Field(description="Complete amsha information")


# ============= KARMIC THEMES =============

class KarmicThemeInfo(BaseModel):
    """Detailed karmic theme information."""
    theme_number: int = Field(ge=1, le=150, description="Theme number")
    theme_name: str = Field(description="Theme name")
    description: str = Field(description="Detailed description")
    category: str = Field(description="Theme category")
    positive_aspects: List[str] = Field(description="Positive manifestations")
    challenging_aspects: List[str] = Field(description="Challenges")
    remedies: List[str] = Field(description="Remedial measures")


class DominantTheme(BaseModel):
    """Dominant karmic theme in a chart."""
    theme_number: int = Field(description="Theme number")
    theme_name: str = Field(description="Theme name")
    planet_count: int = Field(description="Number of planets in this theme")
    planets: List[str] = Field(description="Planets occupying this theme")
    category: str = Field(description="Theme category")


# ============= SPECIAL AMSHAS =============

class SpecialAmshaInfo(BaseModel):
    """Information about special amsha types."""
    name: str = Field(description="Special amsha name")
    amshas: List[int] = Field(
        default=[],
        description="Amsha numbers with this quality"
    )
    description: str = Field(description="Significance and meaning")
    power: str = Field(description="Special power or blessing")
    remedies: List[str] = Field(description="How to enhance this energy")


# ============= PLANETARY COMPATIBILITY =============

class PlanetaryAmshaComparison(BaseModel):
    """Comparison of two planets' Nadi amshas."""
    planet1: str = Field(description="First planet name")
    planet2: str = Field(description="Second planet name")
    planet1_amsha: int = Field(description="First planet's amsha number")
    planet2_amsha: int = Field(description="Second planet's amsha number")
    same_amsha: bool = Field(description="Whether in same amsha")
    same_theme: bool = Field(description="Whether same theme")
    same_category: bool = Field(description="Whether same category")
    shared_flags: List[str] = Field(description="Shared special flags")
    compatibility_score: int = Field(
        ge=0, le=100,
        description="Compatibility score (0-100)"
    )
    analysis: str = Field(description="Human-readable analysis")


# ============= COMPLETE NADI ANALYSIS =============

class NadiAnalysis(BaseModel):
    """
    Complete Nadi Astrology Analysis.
    
    Main model aggregating all Nadi calculations for a chart.
    """
    enabled: bool = Field(
        default=True,
        description="Whether Nadi analysis is included"
    )
    division_system: int = Field(
        default=150,
        description="Division system used (150 or 249)"
    )
    planet_amshas: Dict[str, NadiPlanetAmsha] = Field(
        description="Amsha analysis for all planets"
    )
    dominant_themes: List[DominantTheme] = Field(
        description="Most dominant karmic themes in chart"
    )
    special_amshas_present: List[str] = Field(
        description="Special amsha flags present in chart"
    )
    karmic_focus: str = Field(
        description="Primary karmic focus area"
    )
    spiritual_indicators: List[str] = Field(
        description="Spiritual development indicators"
    )
    material_indicators: List[str] = Field(
        description="Material success indicators"
    )
    relationship_patterns: List[str] = Field(
        description="Relationship karmic patterns"
    )
    metadata: Dict = Field(
        default={
            "system": "Nadi Astrology",
            "version": "1.0",
            "divisions": "150/249",
            "themes": 150
        },
        description="Nadi system metadata"
    )


# ============= THEME DATABASE =============

class ThemeCategoryInfo(BaseModel):
    """Information about a theme category."""
    category_name: str = Field(description="Category name")
    theme_range: str = Field(description="Theme number range")
    theme_count: int = Field(description="Number of themes in category")
    description: str = Field(description="Category description")
    themes: List[KarmicThemeInfo] = Field(description="Themes in this category")


# ============= API REQUEST/RESPONSE MODELS =============

class NadiAnalysisRequest(BaseModel):
    """Request for Nadi analysis."""
    division: int = Field(
        default=150,
        description="Division system (150 or 249)"
    )
    include_dominant_themes: bool = Field(
        default=True,
        description="Include dominant theme analysis"
    )
    include_special_amshas: bool = Field(
        default=True,
        description="Include special amsha detection"
    )
    top_themes_count: int = Field(
        default=5,
        ge=1, le=20,
        description="Number of top themes to return"
    )


class NadiAmshaQueryRequest(BaseModel):
    """Request for amsha lookup."""
    longitude: float = Field(
        ge=0, lt=360,
        description="Longitude in degrees (0-360)"
    )
    division: int = Field(
        default=150,
        description="Division system (150 or 249)"
    )


class NadiAmshaQueryResponse(BaseModel):
    """Response for amsha lookup."""
    query_longitude: float = Field(description="Query longitude")
    division_used: int = Field(description="Division system used")
    result: NadiAmshaPosition = Field(description="Amsha information")


class NadiThemeQueryRequest(BaseModel):
    """Request for theme information."""
    theme_number: int = Field(
        ge=1, le=150,
        description="Theme number to query (1-150)"
    )


class NadiThemeQueryResponse(BaseModel):
    """Response for theme query."""
    theme: KarmicThemeInfo = Field(description="Complete theme information")


class NadiCategoryQueryRequest(BaseModel):
    """Request for theme category."""
    category: str = Field(
        description="Category name (Spiritual, Material, Relationships, etc.)"
    )


class NadiCategoryQueryResponse(BaseModel):
    """Response for category query."""
    category_info: ThemeCategoryInfo = Field(description="Category information")


class NadiCompatibilityRequest(BaseModel):
    """Request for planetary compatibility analysis."""
    planet1_longitude: float = Field(
        ge=0, lt=360,
        description="First planet longitude"
    )
    planet2_longitude: float = Field(
        ge=0, lt=360,
        description="Second planet longitude"
    )
    division: int = Field(
        default=150,
        description="Division system (150 or 249)"
    )


class NadiCompatibilityResponse(BaseModel):
    """Response for compatibility analysis."""
    comparison: PlanetaryAmshaComparison = Field(
        description="Compatibility analysis"
    )


class NadiSpecialAmshasResponse(BaseModel):
    """Response for special amshas information."""
    special_amshas: Dict[str, SpecialAmshaInfo] = Field(
        description="All special amsha types"
    )


# ============= CHART INTEGRATION =============

class NadiChartRequest(BaseModel):
    """Request for Nadi chart analysis."""
    name: str = Field(..., min_length=1, max_length=100, description="Person's name")
    birth_datetime: str = Field(..., description="Birth datetime in ISO 8601 format")
    latitude: float = Field(..., ge=-90, le=90, description="Birth location latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Birth location longitude")
    location_name: str = Field(..., min_length=1, description="Name of birth location")
    timezone: str = Field(..., description="IANA timezone identifier")
    division: int = Field(default=150, description="Division system (150 or 249)")
    include_dominant_themes: bool = Field(
        default=True,
        description="Include dominant theme analysis"
    )
    top_themes_count: int = Field(
        default=5,
        ge=1, le=20,
        description="Number of top themes"
    )
