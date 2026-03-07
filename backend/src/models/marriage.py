"""
Marriage Analysis Request/Response Models

Dual-input models for Marriage Analysis with self-contained birth_data support.
"""

from pydantic import BaseModel, Field, model_validator
from typing import Optional, Dict, Any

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

class MarriageAnalysisRequest(BaseModel):
    """
    Request for Marriage Analysis.
    
    Analyzes marriage prospects including:
    - Multi-system confidence scoring (KP, D9, Jaimini, Nadi, Sahams)
    - Kuja Dosha (Manglik) analysis
    - Birth time sensitivity assessment
    - Timing windows (multi-system convergence)
    
    Supports two input patterns:
    - Option A: Self-contained (birth_data)
    - Option B: Pre-calculated (chart_data) - for stored charts
    """
    
    # Option A: Self-contained
    birth_data: BirthDataRequest
    
    # Option B: Pre-calculated (backward compatibility - if charts are stored)
    
    
    # Common parameters
    include_timing_windows: bool = Field(True, description="Include timing window analysis")
    timing_years_ahead: int = Field(10, ge=1, le=30, description="Years ahead for timing")
    include_kuja_dosha: bool = Field(True, description="Include Kuja Dosha analysis")
    include_sensitivity: bool = Field(True, description="Include birth time sensitivity")
    
    
