"""
Marriage Analysis API Endpoints

Provides REST API endpoints for comprehensive marriage prediction analysis including:
- Multi-system confidence scoring (KP, D9, Jaimini, Nadi, Sahams)
- Kuja Dosha (Manglik) analysis with mitigations
- Birth time sensitivity assessment for timing predictions
- Multi-system timing window convergence analysis
"""

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional, List, Dict, Any
import logging

from src.services.comprehensive_chart_service import ComprehensiveChartService
from src.auth.api_keys import get_api_key, get_optional_api_key

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/marriage-analysis", tags=["marriage-prediction"])


# ============= REQUEST MODELS =============

class MarriageAnalysisRequest(BaseModel):
    """Request for comprehensive marriage analysis."""
    
    name: str = Field(..., min_length=1, max_length=100, description="Person's name")
    birth_datetime: str = Field(..., description="Birth datetime in ISO 8601 format")
    latitude: float = Field(..., ge=-90, le=90, description="Birth location latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Birth location longitude")
    location_name: str = Field(..., min_length=1, description="Name of birth location")
    timezone: str = Field(..., description="IANA timezone identifier (e.g., 'Asia/Kolkata')")
    ayanamsa: Optional[str] = Field('lahiri', description="Ayanamsa system (lahiri, raman, krishnamurti)")
    include_timing_windows: bool = Field(True, description="Include marriage timing window analysis")
    timing_years_ahead: int = Field(10, ge=1, le=30, description="Years ahead to analyze for timing windows")
    
    @validator('birth_datetime')
    def validate_datetime(cls, v):
        """Validate datetime format."""
        try:
            datetime.fromisoformat(v.replace('Z', '+00:00'))
            return v
        except ValueError:
            raise ValueError('Invalid datetime format. Use ISO 8601 format.')
    
    @validator('ayanamsa')
    def validate_ayanamsa(cls, v):
        """Validate ayanamsa type."""
        valid_ayanamsas = ['lahiri', 'raman', 'krishnamurti', 'yukteshwar']
        v_lower = v.lower()
        if v_lower not in valid_ayanamsas:
            raise ValueError(f'Ayanamsa must be one of: {", ".join(valid_ayanamsas)}')
        return v_lower


# ============= RESPONSE MODELS =============

class LayerScoreResponse(BaseModel):
    """Individual layer score in confidence system."""
    layer: str
    score: float
    max_score: float
    details: Dict[str, Any]
    interpretation: str


class ConfidenceAnalysisResponse(BaseModel):
    """Marriage confidence analysis response."""
    total_score: float
    level: str
    verdict: str
    interpretation: str
    layer_scores: List[LayerScoreResponse]
    badges: List[str]
    strengths: List[str]
    challenges: List[str]
    recommendations: List[str]


class KujaDoshaResponse(BaseModel):
    """Kuja Dosha analysis response."""
    present: bool
    severity: str
    mars_d1_house: int
    mars_d1_sign: str
    mars_d1_dignity: str
    mars_d9_house: int
    mars_d9_sign: str
    mitigations: List[str]
    recommendation: str
    note: str


class BirthTimeSensitivityResponse(BaseModel):
    """Birth time sensitivity assessment response."""
    lagna_degree: float
    sign_boundary_risk: str
    sign_boundary_note: str
    d9_sensitivity: str
    planets_near_d9_boundaries: List[str]
    d60_sensitivity: str
    timing_confidence: str
    confidence_note: str
    rectification_recommended: bool
    rectification_score: Optional[float]


class TimingWindowResponse(BaseModel):
    """Individual timing window response."""
    start_date: str
    end_date: str
    systems_supporting: List[str]
    convergence_strength: str
    confidence_score: float
    description: str
    key_factors: List[str]


class TimingWindowsResponse(BaseModel):
    """Complete timing windows analysis response."""
    high_probability: List[TimingWindowResponse]
    moderate_probability: List[TimingWindowResponse]
    strongest_window: Optional[TimingWindowResponse]
    convergence_found: bool


class MarriageAnalysisResponse(BaseModel):
    """Complete marriage analysis response."""
    success: bool
    message: str
    metadata: Dict[str, Any]
    confidence: ConfidenceAnalysisResponse
    kuja_dosha: KujaDoshaResponse
    birth_time_sensitivity: BirthTimeSensitivityResponse
    timing_windows: Optional[TimingWindowsResponse]
    timing_windows_note: Optional[str]


# ============= API ENDPOINTS =============

@router.post("/analyze", response_model=MarriageAnalysisResponse, status_code=status.HTTP_200_OK)
async def analyze_marriage_prospects(
    request: MarriageAnalysisRequest,
    key_info: dict = Depends(get_optional_api_key)
):
    """
    Generate comprehensive marriage prediction analysis.
    
    This endpoint performs a complete marriage analysis including:
    - **Confidence Scoring**: Multi-system 5-layer analysis (0-100 scale)
      * KP Layer (0-40): Precision timing via cusp sub-lords
      * D9 Layer (0-25): Navamsa dignity and strength
      * Jaimini Layer (±12): UL, A7, Darakaraka analysis
      * Nadi Layer (±10): Amsha analysis
      * Sahams Layer (±10): Vivaha Saham
    - **Kuja Dosha**: Mars position analysis with D9 cancellations and mitigations
    - **Birth Time Sensitivity**: Assesses reliability of timing predictions
    - **Timing Windows**: Multi-system convergence analysis for marriage timing
    
    **Requires**: Valid API key (JE_CLIENT_ or JE_ADMIN_)
    
    Args:
        request: Birth data and analysis preferences
        
    Returns:
        Complete marriage analysis with confidence score, dosha assessment,
        timing sensitivity, and predicted windows
        
    Raises:
        HTTPException: If analysis fails
    """
    try:
        logger.info(f"Starting marriage analysis for {request.name} at {request.location_name}")
        
        # Parse birth datetime - create naive datetime
        birth_dt_str = request.birth_datetime.replace('Z', '').replace('+00:00', '')
        if 'T' in birth_dt_str:
            birth_dt = datetime.fromisoformat(birth_dt_str)
        else:
            birth_dt = datetime.strptime(birth_dt_str, '%Y-%m-%d %H:%M:%S')
        
        # Make sure datetime is naive
        if birth_dt.tzinfo is not None:
            birth_dt = birth_dt.replace(tzinfo=None)
        
        # Initialize service
        service = ComprehensiveChartService()
        
        # Generate charts (we need D1, D9, D60 for analysis)
        charts = await service._build_all_charts(
            birth_dt,
            request.latitude,
            request.longitude,
            request.timezone,
            request.ayanamsa,
            include_charts=['D1', 'D9', 'D60']
        )
        
        # Perform marriage analysis
        marriage_analysis = await service._build_marriage_analysis(
            d1_chart=charts.d1_lagna,
            d9_chart=charts.d9_navamsa,
            charts_data=charts
        )
        
        if not marriage_analysis:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Marriage analysis failed to generate results"
            )
        
        # Build metadata
        metadata = {
            'name': request.name,
            'birth_datetime': request.birth_datetime,
            'location': request.location_name,
            'coordinates': {'latitude': request.latitude, 'longitude': request.longitude},
            'timezone': request.timezone,
            'ayanamsa': request.ayanamsa,
            'calculated_on': datetime.now().isoformat(),
            'analysis_version': '1.0'
        }
        
        # Convert to response models
        confidence_data = marriage_analysis['confidence']
        confidence = ConfidenceAnalysisResponse(
            total_score=confidence_data['total_score'],
            level=confidence_data['level'],
            verdict=confidence_data['verdict'],
            interpretation=confidence_data['interpretation'],
            layer_scores=[LayerScoreResponse(**score) for score in confidence_data['layer_scores']],
            badges=confidence_data['badges'],
            strengths=confidence_data['strengths'],
            challenges=confidence_data['challenges'],
            recommendations=confidence_data['recommendations']
        )
        
        dosha_data = marriage_analysis['kuja_dosha']
        kuja_dosha = KujaDoshaResponse(**dosha_data)
        
        sensitivity_data = marriage_analysis['birth_time_sensitivity']
        birth_time_sensitivity = BirthTimeSensitivityResponse(**sensitivity_data)
        
        # Handle timing windows
        timing_windows = None
        timing_windows_note = marriage_analysis.get('timing_windows_note')
        
        if marriage_analysis.get('timing_windows') and request.include_timing_windows:
            timing_data = marriage_analysis['timing_windows']
            timing_windows = TimingWindowsResponse(
                high_probability=[TimingWindowResponse(**w) for w in timing_data['high_probability']],
                moderate_probability=[TimingWindowResponse(**w) for w in timing_data['moderate_probability']],
                strongest_window=TimingWindowResponse(**timing_data['strongest_window']) if timing_data['strongest_window'] else None,
                convergence_found=timing_data['convergence_found']
            )
        
        response = MarriageAnalysisResponse(
            success=True,
            message="Marriage analysis completed successfully",
            metadata=metadata,
            confidence=confidence,
            kuja_dosha=kuja_dosha,
            birth_time_sensitivity=birth_time_sensitivity,
            timing_windows=timing_windows,
            timing_windows_note=timing_windows_note
        )
        
        logger.info(f"Marriage analysis completed for {request.name}: "
                   f"Confidence={confidence.total_score:.1f}, Dosha={kuja_dosha.severity}")
        return response
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Marriage analysis failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate marriage analysis: {str(e)}"
        )


@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    """
    Health check endpoint for marriage analysis service.
    
    Returns:
        Service status and version information
    """
    return {
        "status": "healthy",
        "service": "marriage-analysis",
        "version": "1.0.0",
        "features": [
            "confidence_scoring",
            "kuja_dosha_analysis",
            "birth_time_sensitivity",
            "timing_windows"
        ]
    }
