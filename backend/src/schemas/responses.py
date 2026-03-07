"""
Strict Pydantic response models for Calculation Engine API.
All API responses MUST conform to these models - enforced by FastAPI response_model.
"""

from pydantic import BaseModel, Field, validator
from typing import List, Dict, Optional, Literal, Any
from datetime import datetime


# ===== Planet & Nakshatra =====

class Nakshatra(BaseModel):
    """Nakshatra information"""
    number: int = Field(..., ge=1, le=27, description="Nakshatra number 1-27")
    name: str = Field(..., description="Nakshatra name")
    pada: int = Field(..., ge=1, le=4, description="Pada 1-4")


class PlanetPosition(BaseModel):
    """Planet position in a chart"""
    name: str = Field(..., description="Planet name (Sun, Moon, Mars, etc.)")
    planet: str = Field(..., description="Planet name (same as name)")
    longitude: float = Field(..., ge=0.0, lt=360.0, description="Longitude in degrees 0-360")
    longitude_in_rashi: float = Field(..., ge=0.0, lt=30.0, description="Longitude within sign 0-30")
    sign: str = Field(..., description="Sign name (Aries, Taurus, etc.)")
    sign_name: str = Field(..., description="Sign name (same as sign)")
    sign_index: int = Field(..., ge=1, le=12, description="Sign index 1-12")
    house: int = Field(..., ge=1, le=12, description="House number 1-12")
    nakshatra: Nakshatra
    is_retrograde: bool
    dignity: Literal["Exalted", "Debilitated", "Own", "Friend", "Enemy", "Natural", "Rising"]


# ===== Houses =====

class House(BaseModel):
    """House in divisional chart"""
    house_number: int = Field(..., ge=1, le=12)
    cusp_degree: float = Field(..., ge=0.0, lt=360.0)
    sign: str
    lord: str = Field(..., description="Planet ruling this house")


class BhavaPlanet(BaseModel):
    """Planet in a Bhava house"""
    planet: str
    degree: float = Field(..., ge=0.0, lt=360.0)
    distance_from_madhya: float
    bhava_strength: float = Field(..., ge=0.0, le=100.0)
    strength_level: Literal["Very Strong", "Strong", "Moderate", "Weak"]
    retrograde: bool


class BhavaHouse(BaseModel):
    """Bhava house with planets"""
    house_number: int = Field(..., ge=1, le=12)
    cusp_degree: float = Field(..., ge=0.0, lt=360.0)
    bhava_madhya: float = Field(..., ge=0.0, lt=360.0)
    sign: str
    lord: str
    planets: List[BhavaPlanet]
    significations: List[str]


# ===== Divisional Charts =====

class DivisionalChart(BaseModel):
    """
    Divisional chart (D1, D9, D60, etc.)
    
    CRITICAL: planets and houses are ARRAYS, not objects!
    CRITICAL: ascendant is a FLOAT (degrees), not an object!
    """
    type: str = Field(..., description="Chart type: D1, D9, D60, etc.")
    description: str
    planets: List[PlanetPosition] = Field(..., description="⚠️ ARRAY of planet positions")
    houses: List[House] = Field(..., description="⚠️ ARRAY of houses")
    ascendant: float = Field(..., ge=0.0, lt=360.0, description="⚠️ FLOAT: Ascendant degree")
    ascendant_sign: str = Field(..., description="Ascendant sign name")
    ascendant_nakshatra: Optional[str] = Field(None, description="Ascendant nakshatra (optional)")

    @validator('planets')
    def validate_planets_is_list(cls, v):
        if not isinstance(v, list):
            raise ValueError(f"planets must be a list, got {type(v)}")
        return v

    @validator('houses')
    def validate_houses_is_list(cls, v):
        if not isinstance(v, list):
            raise ValueError(f"houses must be a list, got {type(v)}")
        return v

    @validator('ascendant')
    def validate_ascendant_is_float(cls, v):
        if not isinstance(v, (int, float)):
            raise ValueError(f"ascendant must be a number, got {type(v)}")
        return float(v)


# ===== Bhava Chart =====

class BhavaChartMetadata(BaseModel):
    """Bhava chart metadata"""
    calculated_at: str = Field(..., description="ISO timestamp")
    calculation_method: str


class BhavaChart(BaseModel):
    """Bhava (house-based) chart"""
    house_system: str = Field(..., description="House system used")
    ascendant_degree: float = Field(..., ge=0.0, lt=360.0)
    houses: List[BhavaHouse] = Field(..., description="⚠️ ARRAY of bhava houses")
    strongest_houses: List[int] = Field(..., description="House numbers of strongest houses")
    empty_houses: List[int] = Field(..., description="House numbers with no planets")
    metadata: BhavaChartMetadata


# ===== Dasha =====

class DashaPeriod(BaseModel):
    """Dasha period"""
    planet: str
    start_date: str = Field(..., description="ISO date string")
    end_date: str = Field(..., description="ISO date string")
    level: Literal["mahadasha", "antardasha", "pratyantardasha"]
    antardashas: Optional[List['DashaPeriod']] = Field(None, description="Sub-periods")


DashaPeriod.model_rebuild()  # Required for self-referencing model


class CurrentDasha(BaseModel):
    """Currently active dasha periods"""
    mahadasha: str
    mahadasha_lord: str
    antardasha: str
    antardasha_lord: str
    pratyantardasha: str
    pratyantardasha_lord: str


class DashaData(BaseModel):
    """Complete dasha information"""
    system: str = Field(..., description="Dasha system (e.g., vimshottari)")
    current_dasha: CurrentDasha
    periods: List[DashaPeriod]


# ===== Yogas =====

class Yoga(BaseModel):
    """Yoga formation"""
    name: str
    category: str
    strength: str
    planets_involved: List[str]
    description: str


# ===== Metadata =====

class BirthInfo(BaseModel):
    """Birth information"""
    date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$", description="YYYY-MM-DD")
    time: str = Field(..., pattern=r"^\d{2}:\d{2}$", description="HH:MM")
    timezone: str
    location_text: str
    coordinates: Dict[str, float] = Field(..., description="{lat: float, lon: float}")


class Metadata(BaseModel):
    """Chart metadata"""
    name: str
    birth: BirthInfo
    calculated_on: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$", description="YYYY-MM-DD")
    ayanamsha: str
    software: str


# ===== Complete Chart =====

class DivisionalCharts(BaseModel):
    """All divisional charts"""
    d1_lagna: DivisionalChart
    d2_hora: Optional[DivisionalChart] = None
    d3_drekkana: Optional[DivisionalChart] = None
    d4_chaturthamsha: Optional[DivisionalChart] = None
    d7_saptamsha: Optional[DivisionalChart] = None
    d9_navamsa: DivisionalChart
    d10_dasamsa: Optional[DivisionalChart] = None
    d12_dwadasamsa: Optional[DivisionalChart] = None
    d16_shodasamsa: Optional[DivisionalChart] = None
    d20_vimsamsa: Optional[DivisionalChart] = None
    d24_chaturvimsamsa: Optional[DivisionalChart] = None
    d27_bhamsa: Optional[DivisionalChart] = None
    d30_trimsamsa: Optional[DivisionalChart] = None
    d40_khavedamsa: Optional[DivisionalChart] = None
    d45_akshavedamsa: Optional[DivisionalChart] = None
    d60_shashtiamsa: DivisionalChart


class ComprehensiveChart(BaseModel):
    """
    Complete comprehensive birth chart.
    This is the EXACT structure returned by /api/v2/batch/generate endpoint.
    """
    metadata: Metadata
    charts: DivisionalCharts
    bhava_chart: BhavaChart
    dasha: DashaData
    yogas: List[Yoga]

    class Config:
        json_schema_extra = {
            "description": "Complete comprehensive birth chart with all components"
        }


# ===== Batch Response =====

class ChartResponse(BaseModel):
    """Single chart response in batch"""
    success: bool
    name: str
    chart: Optional[ComprehensiveChart] = Field(None, description="Present if success=True")
    error: Optional[str] = Field(None, description="Present if success=False")
    processed_at: Optional[str] = None
    
    class Config:
        # Allow arbitrary types to accept model instances
        from_attributes = True


class BatchGenerateResponse(BaseModel):
    """
    Response from /api/v2/batch/generate endpoint.
    This response model is ENFORCED by FastAPI and guarantees type consistency.
    """
    batch_id: str = Field(..., description="UUID of this batch")
    status: Literal["completed", "partial", "failed"]
    total_charts: int = Field(..., ge=0)
    successful: int = Field(..., ge=0)
    failed: int = Field(..., ge=0)
    charts: List[ChartResponse]
    errors: List[ChartResponse] = Field(default_factory=list)
    processed_at: str = Field(..., description="ISO timestamp")

    @validator('charts')
    def validate_charts_count(cls, v, values):
        """Ensure charts count matches total_charts"""
        total = values.get('total_charts', 0)
        if len(v) != values.get('successful', 0):
            raise ValueError(f"charts array length must equal successful count")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "batch_id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "completed",
                "total_charts": 2,
                "successful": 2,
                "failed": 0,
                "charts": [],
                "errors": [],
                "processed_at": "2025-12-05T19:54:00.000Z"
            }
        }
