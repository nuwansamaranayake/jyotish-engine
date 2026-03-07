"""
Panchanga Pydantic Response Models

Schemas for API request/response validation.
"""

from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, Field


# ─── Request Models ──────────────────────────────────────────────────────────


class PanchangaMomentRequest(BaseModel):
    """Request for panchanga at a specific moment."""

    datetime: str = Field(
        ..., description="ISO 8601 datetime, e.g. 2026-02-18T14:30:00"
    )
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    timezone: str = Field(..., description="IANA timezone, e.g. Asia/Colombo")
    ayanamsa: str = Field(default="lahiri")


class PanchangaRangeRequest(BaseModel):
    """Request for panchanga over a date range (muhurtha support)."""

    start_date: str = Field(..., description="Start date YYYY-MM-DD")
    end_date: str = Field(..., description="End date YYYY-MM-DD")
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    timezone: str = Field(..., description="IANA timezone, e.g. Asia/Colombo")
    resolution_minutes: int = Field(
        default=15, ge=5, le=60,
        description="Grid resolution in minutes (5-60)",
    )
    include_grid: bool = Field(default=True)
    include_planetary_positions: bool = Field(default=False)
    ayanamsa: str = Field(default="lahiri")


# ─── Response Models ─────────────────────────────────────────────────────────


class TithiResponse(BaseModel):
    number: int
    name: str
    paksha: str
    lord: str
    deity: str
    quality: str
    elapsed_degrees: float
    remaining_degrees: float
    end_time: str = ""


class NakshatraResponse(BaseModel):
    number: int
    name: str
    pada: int
    lord: str
    deity: str
    gana: str
    degree_in_nakshatra: float
    end_time: str = ""


class YogaResponse(BaseModel):
    number: int
    name: str
    quality: str
    end_time: str = ""


class KaranaResponse(BaseModel):
    number: int
    name: str
    quality: str
    end_time: str = ""


class VaraResponse(BaseModel):
    number: int
    name: str
    sanskrit: str
    lord: str


class SunTimesResponse(BaseModel):
    sunrise: str
    sunset: str
    day_duration_hours: float
    night_duration_hours: float


class TimeSegmentResponse(BaseModel):
    start: str
    end: str


class ChoghadiyaItem(BaseModel):
    name: str
    start: str
    end: str
    quality: str
    type: str  # day or night


class HoraItem(BaseModel):
    lord: str
    start: str
    end: str
    quality: str
    type: str


class AbhijitResponse(BaseModel):
    start: str
    end: str
    valid: bool
    duration_minutes: float


class SegmentsResponse(BaseModel):
    rahu_kaal: TimeSegmentResponse
    gulika_kaal: TimeSegmentResponse
    yamaghanda: TimeSegmentResponse
    abhijit_muhurtha: AbhijitResponse
    choghadiya: List[ChoghadiyaItem]
    hora: List[HoraItem]


class LocationResponse(BaseModel):
    latitude: float
    longitude: float
    timezone: str


class ConfigResponse(BaseModel):
    ayanamsa: str
    ephemeris: str = "swiss_ephemeris"


class PanchangaResponse(BaseModel):
    """Full panchanga for a single moment."""

    datetime: str
    location: LocationResponse
    sunrise: str
    sunset: str
    tithi: TithiResponse
    nakshatra: NakshatraResponse
    yoga: YogaResponse
    karana: KaranaResponse
    vara: VaraResponse
    segments: SegmentsResponse
    config: ConfigResponse


class TransitionEvent(BaseModel):
    type: str  # tithi, nakshatra, yoga, karana
    from_value: str = Field(alias="from")
    to_value: str = Field(alias="to")
    time: str

    model_config = {"populate_by_name": True}


class DayData(BaseModel):
    date: str
    sunrise: str
    sunset: str
    segments: SegmentsResponse
    transitions: List[TransitionEvent]


class GridPoint(BaseModel):
    datetime: str
    tithi: dict
    nakshatra: dict
    yoga: dict
    karana: dict
    lagna: Optional[dict] = None
    moon_longitude: float
    rahu_kaal_active: bool
    gulika_kaal_active: bool
    hora_lord: str
    choghadiya: dict
    abhijit_active: bool


class PanchangaRangeResponse(BaseModel):
    """Panchanga timeline for a date range."""

    location: LocationResponse
    date_range: dict
    resolution_minutes: int
    config: ConfigResponse
    days: List[DayData]
    grid: List[GridPoint] = []
