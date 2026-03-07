"""
Yoga and Dosha Detection API Endpoints

Provides REST API endpoints for detecting various yogas and doshas in Vedic astrology charts.
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional, List, Dict, Any
import logging

from src.core.chart import Chart
from src.vedic.yoga_doshas import DoshaDetector

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/yogas", tags=["yogas", "doshas"])


# Request/Response Models
class BirthDataRequest(BaseModel):
    """Birth data input model for yoga/dosha detection."""
    
    name: str = Field(..., min_length=1, max_length=100, description="Person's name")
    birth_datetime: str = Field(..., description="Birth datetime in ISO 8601 format")
    latitude: float = Field(..., ge=-90, le=90, description="Birth location latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Birth location longitude")
    location_name: str = Field(..., min_length=1, description="Name of birth location")
    timezone: str = Field(..., description="IANA timezone identifier (e.g., 'Asia/Kolkata')")
    ayanamsa_type: Optional[str] = Field('LAHIRI', description="Ayanamsa system")
    house_system: Optional[str] = Field('W', description="House system (W=Whole Sign)")
    
    @validator('birth_datetime')
    def validate_datetime(cls, v):
        """Validate datetime format."""
        try:
            datetime.fromisoformat(v.replace('Z', '+00:00'))
            return v
        except ValueError:
            raise ValueError('Invalid datetime format. Use ISO 8601 format.')
    
    @validator('ayanamsa_type')
    def validate_ayanamsa(cls, v):
        """Validate ayanamsa type."""
        valid_ayanamsas = ['LAHIRI', 'RAMAN', 'KRISHNAMURTI', 'YUKTESHWAR']
        v_upper = v.upper()
        if v_upper not in valid_ayanamsas:
            raise ValueError(f'Ayanamsa must be one of: {", ".join(valid_ayanamsas)}')
        return v_upper


class DoshaInfo(BaseModel):
    """Information about a specific dosha."""
    
    name: str
    present: bool
    strength: Optional[str] = None
    description: str
    effects: List[str]
    cancellations: List[str] = []
    remedies: List[str] = []
    details: Dict[str, Any] = {}


class DoshaResponse(BaseModel):
    """Response model for dosha detection."""
    
    chart_id: str
    birth_data: Dict[str, Any]
    doshas: List[DoshaInfo]
    calculated_at: str
    
    class Config:
        schema_extra = {
            "example": {
                "chart_id": "550e8400-e29b-41d4-a716-446655440000",
                "birth_data": {
                    "name": "John Doe",
                    "birth_datetime": "1990-01-01T12:00:00",
                    "location": "Delhi, India"
                },
                "doshas": [
                    {
                        "name": "Manglik Dosha",
                        "present": True,
                        "strength": "Moderate",
                        "description": "Mars in 7th house causes delays in marriage",
                        "effects": [
                            "Delayed marriage",
                            "Marital discord possible"
                        ],
                        "cancellations": [
                            "Both partners have Manglik Dosha"
                        ],
                        "remedies": [
                            "Worship Lord Hanuman on Tuesdays",
                            "Recite Mars mantras"
                        ],
                        "details": {
                            "mars_house": 7,
                            "from_lagna": True,
                            "from_moon": False
                        }
                    }
                ],
                "calculated_at": "2024-01-15T10:30:00"
            }
        }


class YogaInfo(BaseModel):
    """Information about a specific yoga."""
    
    name: str
    present: bool
    strength: Optional[str] = None
    description: str
    effects: List[str]
    planets_involved: List[str] = []
    houses_involved: List[int] = []
    details: Dict[str, Any] = {}


class YogaResponse(BaseModel):
    """Response model for yoga detection."""
    
    chart_id: str
    birth_data: Dict[str, Any]
    yogas: List[YogaInfo]
    calculated_at: str


class AllYogaResponse(BaseModel):
    """Response model for all yogas and doshas."""
    
    chart_id: str
    birth_data: Dict[str, Any]
    beneficial_yogas: List[YogaInfo]
    malefic_doshas: List[DoshaInfo]
    mixed_combinations: List[YogaInfo]
    calculated_at: str


# API Endpoints

@router.post("/detect-all", response_model=AllYogaResponse, status_code=status.HTTP_200_OK)
async def detect_all_yogas_doshas(birth_data: BirthDataRequest):
    """
    Detect all yogas and doshas in a birth chart.
    
    Analyzes the chart for:
    - Beneficial yogas (Raj Yoga, Dhana Yoga, etc.)
    - Malefic doshas (Manglik, Kaal Sarp, etc.)
    - Mixed combinations and special planetary yogas
    
    Args:
        birth_data: Birth data including datetime, location, and calculation preferences
        
    Returns:
        Complete yoga and dosha analysis
        
    Raises:
        HTTPException: If analysis fails
    """
    try:
        logger.info(f"Detecting all yogas/doshas for {birth_data.name}")
        
        # Generate chart
        chart = _create_chart(birth_data)
        chart_data = chart.calculate()
        
        # Detect yogas and doshas
        detector = DoshaDetector(chart_data)
        
        # Get all doshas
        doshas = []
        dosha_methods = [
            ('manglik', detector.detect_manglik_dosha),
            ('kaal_sarp', detector.detect_kaal_sarp_dosha),
            ('putra', detector.detect_putra_dosha),
            ('pitra', detector.detect_pitra_dosha),
            ('arishta', detector.detect_arishta_yoga),
        ]
        
        for dosha_name, method in dosha_methods:
            try:
                result = method()
                if result and result.get('present'):
                    doshas.append(DoshaInfo(
                        name=result['name'],
                        present=result['present'],
                        strength=result.get('strength'),
                        description=result.get('description', ''),
                        effects=result.get('effects', []),
                        cancellations=result.get('cancellations', []),
                        remedies=result.get('remedies', []),
                        details=result.get('details', {})
                    ))
            except Exception as e:
                logger.warning(f"Failed to detect {dosha_name}: {e}")
        
        return AllYogaResponse(
            chart_id=chart.chart_id,
            birth_data=_extract_birth_info(birth_data),
            beneficial_yogas=[],  # TODO: Implement in Phase 2
            malefic_doshas=doshas,
            mixed_combinations=[],  # TODO: Implement in Phase 2
            calculated_at=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Yoga/Dosha detection failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to detect yogas/doshas: {str(e)}"
        )


@router.post("/doshas", response_model=DoshaResponse, status_code=status.HTTP_200_OK)
async def detect_doshas(birth_data: BirthDataRequest):
    """
    Detect all doshas (malefic combinations) in a birth chart.
    
    Analyzes the chart for critical doshas including:
    - Manglik Dosha (Mars affliction)
    - Kaal Sarp Dosha (Rahu-Ketu axis)
    - Putra Dosha (children-related afflictions)
    - Pitra Dosha (ancestral afflictions)
    - Arishta Yogas (health indicators)
    
    Args:
        birth_data: Birth data including datetime and location
        
    Returns:
        Complete dosha analysis with remedies
        
    Raises:
        HTTPException: If analysis fails
    """
    try:
        logger.info(f"Detecting doshas for {birth_data.name}")
        
        # Generate chart
        chart = _create_chart(birth_data)
        chart_data = chart.calculate()
        
        # Detect doshas
        detector = DoshaDetector(chart_data)
        
        doshas = []
        
        # Manglik Dosha
        manglik = detector.detect_manglik_dosha()
        if manglik and manglik.get('present'):
            doshas.append(DoshaInfo(**manglik))
        
        # Kaal Sarp Dosha
        kaal_sarp = detector.detect_kaal_sarp_dosha()
        if kaal_sarp and kaal_sarp.get('present'):
            doshas.append(DoshaInfo(**kaal_sarp))
        
        # Putra Dosha
        putra = detector.detect_putra_dosha()
        if putra and putra.get('present'):
            doshas.append(DoshaInfo(**putra))
        
        # Pitra Dosha
        pitra = detector.detect_pitra_dosha()
        if pitra and pitra.get('present'):
            doshas.append(DoshaInfo(**pitra))
        
        # Arishta Yoga
        arishta = detector.detect_arishta_yoga()
        if arishta and arishta.get('present'):
            doshas.append(DoshaInfo(**arishta))
        
        return DoshaResponse(
            chart_id=chart.chart_id,
            birth_data=_extract_birth_info(birth_data),
            doshas=doshas,
            calculated_at=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Dosha detection failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to detect doshas: {str(e)}"
        )


@router.post("/doshas/manglik", response_model=Dict[str, Any], status_code=status.HTTP_200_OK)
async def detect_manglik_dosha(birth_data: BirthDataRequest):
    """
    Detect Manglik Dosha (Mars affliction) in a birth chart.
    
    Checks Mars placement from Ascendant, Moon, and Venus.
    Includes cancellation conditions and strength grading.
    
    Args:
        birth_data: Birth data including datetime and location
        
    Returns:
        Detailed Manglik Dosha analysis
    """
    try:
        chart = _create_chart(birth_data)
        chart_data = chart.calculate()
        
        detector = DoshaDetector(chart_data)
        result = detector.detect_manglik_dosha()
        
        return {
            "chart_id": chart.chart_id,
            "birth_data": _extract_birth_info(birth_data),
            "dosha": result,
            "calculated_at": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Manglik Dosha detection failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to detect Manglik Dosha: {str(e)}"
        )


@router.post("/doshas/kaal-sarp", response_model=Dict[str, Any], status_code=status.HTTP_200_OK)
async def detect_kaal_sarp_dosha(birth_data: BirthDataRequest):
    """
    Detect Kaal Sarp Dosha (Rahu-Ketu axis) in a birth chart.
    
    Identifies one of 12 types based on Rahu's house position.
    Checks for full vs partial variations.
    
    Args:
        birth_data: Birth data including datetime and location
        
    Returns:
        Detailed Kaal Sarp Dosha analysis
    """
    try:
        chart = _create_chart(birth_data)
        chart_data = chart.calculate()
        
        detector = DoshaDetector(chart_data)
        result = detector.detect_kaal_sarp_dosha()
        
        return {
            "chart_id": chart.chart_id,
            "birth_data": _extract_birth_info(birth_data),
            "dosha": result,
            "calculated_at": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Kaal Sarp Dosha detection failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to detect Kaal Sarp Dosha: {str(e)}"
        )


@router.post("/doshas/putra", response_model=Dict[str, Any], status_code=status.HTTP_200_OK)
async def detect_putra_dosha(birth_data: BirthDataRequest):
    """
    Detect Putra Dosha (children-related afflictions) in a birth chart.
    
    Analyzes 5th house and Jupiter for issues related to progeny.
    
    Args:
        birth_data: Birth data including datetime and location
        
    Returns:
        Detailed Putra Dosha analysis
    """
    try:
        chart = _create_chart(birth_data)
        chart_data = chart.calculate()
        
        detector = DoshaDetector(chart_data)
        result = detector.detect_putra_dosha()
        
        return {
            "chart_id": chart.chart_id,
            "birth_data": _extract_birth_info(birth_data),
            "dosha": result,
            "calculated_at": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Putra Dosha detection failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to detect Putra Dosha: {str(e)}"
        )


# Helper functions

def _create_chart(birth_data: BirthDataRequest) -> Chart:
    """Create Chart object from birth data request."""
    birth_dt_str = birth_data.birth_datetime.replace('Z', '').replace('+00:00', '')
    if 'T' in birth_dt_str:
        birth_dt = datetime.fromisoformat(birth_dt_str)
    else:
        birth_dt = datetime.strptime(birth_dt_str, '%Y-%m-%d %H:%M:%S')
    
    if birth_dt.tzinfo is not None:
        birth_dt = birth_dt.replace(tzinfo=None)
    
    return Chart(
        birth_datetime=birth_dt,
        latitude=birth_data.latitude,
        longitude=birth_data.longitude,
        timezone=birth_data.timezone,
        location_name=birth_data.location_name,
        ayanamsa_type=birth_data.ayanamsa_type,
        house_system=birth_data.house_system,
        name=birth_data.name
    )


def _extract_birth_info(birth_data: BirthDataRequest) -> Dict[str, Any]:
    """Extract birth information for response."""
    return {
        "name": birth_data.name,
        "birth_datetime": birth_data.birth_datetime,
        "location": birth_data.location_name,
        "latitude": birth_data.latitude,
        "longitude": birth_data.longitude,
        "timezone": birth_data.timezone
    }


@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    """
    Health check endpoint for the yogas API.
    
    Returns:
        Status message
    """
    return {
        "status": "healthy",
        "service": "yogas-doshas",
        "version": "1.0.0",
        "features": [
            "Manglik Dosha",
            "Kaal Sarp Dosha",
            "Putra Dosha",
            "Pitra Dosha",
            "Arishta Yoga",
            "Comprehensive detection"
        ]
    }
