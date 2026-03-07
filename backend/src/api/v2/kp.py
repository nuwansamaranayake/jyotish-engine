"""
KP Astrology API Endpoints

Provides REST API endpoints for Krishnamurti Paddhati (KP) astrology including:
- Complete KP analysis (Placidus houses, sub-lords, significators)
- Sub-lord lookup queries
- Event promise analysis
- KP predictions based on dasha periods
"""

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional, List, Dict, Any
import logging

from src.core.chart import Chart
from src.core.ephemeris import get_ephemeris_engine
from src.services.kp_service import KPService
from src.auth.api_keys import get_api_key, get_optional_api_key
from src.models.kp import KPRequest, BirthDataRequest
from src.models.kp_models import (
    KPAnalysis,
    KPAnalysisRequest,
    KPSubLordQueryRequest,
    KPSubLordQueryResponse,
    KPEventQueryRequest,
    KPEventQueryResponse,
    KPSubLordPosition,
    KPEventPromise,
    KPEventHouses
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/kp", tags=["kp-astrology"])


def _create_kp_data(birth_data: BirthDataRequest) -> Dict[str, Any]:
    """
    Generate KP chart data from birth_data.
    
    Returns:
        Dict with planetary_positions, cusps, julian_day, and other KP data
    """
    try:
        # Parse datetime
        birth_dt_str = birth_data.birth_datetime.replace('Z', '').replace('+00:00', '')
        if 'T' in birth_dt_str:
            birth_dt = datetime.fromisoformat(birth_dt_str)
        else:
            birth_dt = datetime.strptime(birth_dt_str, '%Y-%m-%d %H:%M:%S')
        
        # Make sure datetime is naive
        if birth_dt.tzinfo is not None:
            birth_dt = birth_dt.replace(tzinfo=None)
        
        # Get ephemeris engine and calculate Julian day
        ephem_engine = get_ephemeris_engine()
        julian_day = ephem_engine.datetime_to_julian(
            birth_dt,
            birth_data.timezone
        )
        
        # Calculate basic chart to get planetary positions
        chart = Chart(
            birth_datetime=birth_dt,
            latitude=birth_data.latitude,
            longitude=birth_data.longitude,
            timezone=birth_data.timezone,
            location_name=birth_data.location_name,
            ayanamsa_type=birth_data.ayanamsa_type,
            house_system='W',  # Not used for KP, but required
            name=birth_data.name
        )
        
        chart_data = chart.calculate()
        
        # Extract planet longitudes
        planet_positions = {
            planet: data['longitude']
            for planet, data in chart_data['planetary_positions'].items()
            if planet != 'Ascendant'  # Exclude ascendant, will be calculated separately
        }
        
        return {
            'planetary_positions': planet_positions,
            'julian_day': julian_day,
            'latitude': birth_data.latitude,
            'longitude': birth_data.longitude,
            'chart_data': chart_data
        }
        
    except Exception as e:
        logger.error(f"Error generating KP data: {e}")
        raise ValueError(f"Failed to generate KP data: {str(e)}")


# ============= REQUEST MODELS =============

class KPChartRequest(BaseModel):
    """Request for KP chart analysis."""
    
    name: str = Field(..., min_length=1, max_length=100, description="Person's name")
    birth_datetime: str = Field(..., description="Birth datetime in ISO 8601 format")
    latitude: float = Field(..., ge=-90, le=90, description="Birth location latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Birth location longitude")
    location_name: str = Field(..., min_length=1, description="Name of birth location")
    timezone: str = Field(..., description="IANA timezone identifier (e.g., 'Asia/Kolkata')")
    ayanamsa: Optional[str] = Field('KRISHNAMURTI', description="Ayanamsa system for KP")
    include_significators: bool = Field(True, description="Include 7-rule significator analysis")
    include_event_analysis: bool = Field(True, description="Include event promise analysis")
    include_comparison: bool = Field(False, description="Compare Placidus with Whole Sign houses")
    current_dasha_planet: Optional[str] = Field(None, description="Current dasha planet for analysis")
    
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
        valid_ayanamsas = ['LAHIRI', 'RAMAN', 'KRISHNAMURTI', 'YUKTESHWAR']
        v_upper = v.upper()
        if v_upper not in valid_ayanamsas:
            raise ValueError(f'Ayanamsa must be one of: {", ".join(valid_ayanamsas)}')
        return v_upper


# ============= API ENDPOINTS =============

@router.post("/analyze", response_model=KPAnalysis, status_code=status.HTTP_200_OK)
async def analyze_kp_chart(
    request: KPChartRequest,
    key_info: dict = Depends(get_optional_api_key)
):
    """
    Generate complete KP astrology analysis for a birth chart.
    
    This endpoint performs a full KP analysis including:
    - Placidus house system with sub-lords for each cusp
    - KP sub-lord analysis for all planets
    - 7-rule significator system for all houses
    - Event promise analysis (marriage, career, wealth, etc.)
    - Optional current dasha period analysis
    - Optional comparison with Vedic Whole Sign houses
    
    **Requires**: Valid API key (JE_CLIENT_ or JE_ADMIN_)
    
    Args:
        request: Birth data and analysis preferences
        
    Returns:
        Complete KP analysis including houses, planets, significators, and predictions
        
    Raises:
        HTTPException: If analysis fails
    """
    try:
        logger.info(f"Starting KP analysis for {request.name} at {request.location_name}")
        
        # Parse birth datetime - create naive datetime
        birth_dt_str = request.birth_datetime.replace('Z', '').replace('+00:00', '')
        if 'T' in birth_dt_str:
            birth_dt = datetime.fromisoformat(birth_dt_str)
        else:
            birth_dt = datetime.strptime(birth_dt_str, '%Y-%m-%d %H:%M:%S')
        
        # Make sure datetime is naive
        if birth_dt.tzinfo is not None:
            birth_dt = birth_dt.replace(tzinfo=None)
        
        # Get ephemeris engine and calculate Julian day
        ephem_engine = get_ephemeris_engine()
        julian_day = ephem_engine.datetime_to_julian(
            birth_dt,
            request.timezone
        )
        
        # Calculate basic chart to get planetary positions
        chart = Chart(
            birth_datetime=birth_dt,
            latitude=request.latitude,
            longitude=request.longitude,
            timezone=request.timezone,
            location_name=request.location_name,
            ayanamsa_type=request.ayanamsa,
            house_system='W',  # Not used for KP, but required
            name=request.name
        )
        
        chart_data = chart.calculate()
        
        # Extract planet longitudes
        planet_positions = {
            planet: data['longitude']
            for planet, data in chart_data['planetary_positions'].items()
            if planet != 'Ascendant'  # Exclude ascendant, will be calculated separately
        }
        
        # Generate KP analysis
        kp_analysis = KPService.generate_kp_analysis(
            julian_day=julian_day,
            latitude=request.latitude,
            longitude=request.longitude,
            planet_positions=planet_positions,
            ayanamsa=request.ayanamsa,
            include_significators=request.include_significators,
            include_event_analysis=request.include_event_analysis,
            include_comparison=request.include_comparison,
            current_dasha_planet=request.current_dasha_planet
        )
        
        logger.info(f"KP analysis completed for {request.name}")
        return kp_analysis
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"KP analysis failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate KP analysis: {str(e)}"
        )


@router.post("/sublord-lookup", response_model=KPSubLordQueryResponse, status_code=status.HTTP_200_OK)
async def lookup_sub_lord(
    request: KPSubLordQueryRequest,
    key_info: dict = Depends(get_optional_api_key)
):
    """
    Look up KP sub-lord information for a specific longitude.
    
    This is a utility endpoint that returns the star lord, sub-lord,
    and sub-sub-lord for any given longitude. Useful for:
    - Understanding planet positions in KP
    - Analyzing specific degrees in the zodiac
    - Educational purposes
    
    **Requires**: Valid API key (JE_CLIENT_ or JE_ADMIN_)
    
    Args:
        request: Longitude query (0-360 degrees)
        
    Returns:
        Complete sub-lord information including nakshatra, star lord, sub-lord, etc.
        
    Raises:
        HTTPException: If query fails
    """
    try:
        logger.info(f"Sub-lord lookup for longitude: {request.longitude}")
        
        sub_lord_info = KPService.query_sub_lord(request.longitude)
        
        return KPSubLordQueryResponse(
            query_longitude=request.longitude,
            result=sub_lord_info
        )
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Sub-lord lookup failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to lookup sub-lord: {str(e)}"
        )


@router.get("/event-houses", response_model=KPEventHouses, status_code=status.HTTP_200_OK)
async def get_event_houses(
    key_info: dict = Depends(get_optional_api_key)
):
    """
    Get the house combinations used for different life events in KP.
    
    Returns the standard KP house combinations for various life events:
    - Marriage: Houses 2, 7, 11
    - Career: Houses 2, 6, 10, 11
    - Education: Houses 4, 5, 9, 11
    - Wealth: Houses 2, 11
    - Children: Houses 2, 5, 11
    - Travel: Houses 3, 9, 12
    - Health: Houses 1, 6, 8
    - Spirituality: Houses 5, 8, 9, 12
    
    **Optional**: API key (JE_CLIENT_ or JE_ADMIN_) - not required for local development
    
    Returns:
        House combinations for all major life events
    """
    try:
        return KPEventHouses()
    except Exception as e:
        logger.error(f"Failed to get event houses: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve event houses: {str(e)}"
        )


@router.post("/analyze-v2", response_model=KPAnalysis, status_code=status.HTTP_200_OK)
async def analyze_kp_v2(
    request: KPRequest,
    key_info: dict = Depends(get_optional_api_key)
):
    """
    KP Astrology analysis with dual-input support (API v3.0.0).
    
    Accepts either:
    - birth_data: Self-contained input (generates chart internally)
    - Pre-calculated data: planetary_positions, cusps, julian_day (legacy)
    
    This endpoint performs a full KP analysis including:
    - Placidus house system with sub-lords for each cusp
    - KP sub-lord analysis for all planets
    - 7-rule significator system for all houses
    - Event promise analysis (marriage, career, wealth, etc.)
    - Optional current dasha period analysis
    - Optional comparison with Vedic Whole Sign houses
    
    **Requires**: Valid API key (JE_CLIENT_ or JE_ADMIN_)
    
    Returns:
        Complete KP analysis with metadata indicating input type
    """
    try:
        # Determine input type and extract data
        if request.birth_data:
            input_type = 'birth_data'
            logger.info(f"KP analysis (birth_data) for {request.birth_data.name}")
            
            # Generate KP data from birth_data
            kp_data = _create_kp_data(request.birth_data)
            
            julian_day = kp_data['julian_day']
            latitude = kp_data['latitude']
            longitude = kp_data['longitude']
            planet_positions = kp_data['planetary_positions']
            ayanamsa = request.birth_data.ayanamsa_type or request.ayanamsa
            
        else:
            input_type = 'pre_calculated'
            logger.info("KP analysis (pre-calculated data)")
            
            julian_day = request.julian_day
            latitude = request.cusps[1]['latitude'] if 'latitude' in request.cusps[1] else 0.0
            longitude = request.cusps[1]['longitude'] if 'longitude' in request.cusps[1] else 0.0
            planet_positions = request.planetary_positions
            ayanamsa = request.ayanamsa
        
        # Generate KP analysis using service
        kp_analysis = KPService.generate_kp_analysis(
            julian_day=julian_day,
            latitude=latitude,
            longitude=longitude,
            planet_positions=planet_positions,
            ayanamsa=ayanamsa,
            include_significators=request.include_significators,
            include_event_analysis=request.include_event_analysis,
            include_comparison=request.include_comparison,
            current_dasha_planet=request.current_dasha_planet
        )
        
        # Add metadata
        kp_analysis.metadata.update({
            'input_type': input_type,
            'api_version': '3.0.0',
            'calculated_at': datetime.utcnow().isoformat(),
            'module': 'kp_astrology'
        })
        
        logger.info("KP analysis completed successfully")
        return kp_analysis
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"KP analysis failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate KP analysis: {str(e)}"
        )


@router.get("/info", status_code=status.HTTP_200_OK)
async def get_kp_system_info(
    key_info: dict = Depends(get_optional_api_key)
):
    """
    Get information about the KP astrology system.
    
    Returns details about:
    - KP system principles
    - Sub-lord divisions (249 per sign)
    - Placidus house system
    - Significator rules
    - Event prediction methodology
    
    **Optional**: API key (JE_CLIENT_ or JE_ADMIN_) - not required for local development
    
    Returns:
        Information about KP astrology system
    """
    try:
        return {
            "system": "Krishnamurti Paddhati (KP)",
            "version": "1.0",
            "description": "Advanced predictive astrology system developed by Prof. K.S. Krishnamurti",
            "key_features": {
                "sub_divisions": {
                    "total_per_sign": 249,
                    "description": "Each sign divided into 249 sub-lord divisions based on Vimshottari dasha proportions",
                    "precision": "Most precise system for event timing"
                },
                "house_system": {
                    "type": "Placidus",
                    "description": "Uses Placidus house system for unequal house divisions",
                    "advantage": "More accurate for event predictions compared to Whole Sign"
                },
                "significators": {
                    "rules": 7,
                    "description": "7-rule significator system to determine which planets influence which houses",
                    "hierarchy": [
                        "1. Planets in star of house occupants (strongest)",
                        "2. Planets in star of house lord",
                        "3. Planets occupying the house",
                        "4. Planets aspecting the house (optional)",
                        "5. Planets in star of sign occupants",
                        "6. Planets in star of sign lord",
                        "7. House lord itself"
                    ]
                },
                "predictions": {
                    "method": "Dasha-Bhukti-Antara analysis with significators",
                    "accuracy": "Event occurs when dasha/bhukti/antara planets are significators of related houses",
                    "timing_precision": "Can predict events to the day or week"
                },
                "ayanamsa": {
                    "default": "KRISHNAMURTI",
                    "description": "KP system uses Krishnamurti ayanamsa by default",
                    "alternatives": ["LAHIRI", "RAMAN", "YUKTESHWAR"]
                }
            },
            "use_cases": [
                "Precise event timing (marriage, job change, childbirth, etc.)",
                "Yes/No horary astrology",
                "Dasha period analysis",
                "Understanding karmic patterns through sub-lords",
                "Comparing with traditional Vedic predictions"
            ],
            "advantages": [
                "More precise than traditional Vedic for event timing",
                "Removes ambiguity in house cusp interpretation",
                "Systematic significator rules reduce subjectivity",
                "Excellent for horary and muhurta applications"
            ],
            "api_endpoints": {
                "/kp/analyze": "Complete KP analysis for a birth chart",
                "/kp/sublord-lookup": "Query sub-lord for any longitude",
                "/kp/event-houses": "Get house combinations for life events",
                "/kp/info": "This endpoint - system information"
            }
        }
    except Exception as e:
        logger.error(f"Failed to get KP info: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve KP information: {str(e)}"
        )
