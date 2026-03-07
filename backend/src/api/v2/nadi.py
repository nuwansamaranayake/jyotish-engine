"""
Nadi Astrology API Endpoints

Provides REST API endpoints for Nadi astrology including:
- Complete Nadi analysis (150/249 amsha divisions)
- Amsha lookup queries  
- Karmic theme information
- Special amsha detection
- Compatibility analysis
"""

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional, Dict, Any
import logging

from src.core.chart import Chart
from src.core.ephemeris import get_ephemeris_engine
from src.services.nadi_service import NadiService
from src.auth.api_keys import get_api_key
from src.models.nadi import NadiRequest, BirthDataRequest
from src.models.nadi_models import (
    NadiAnalysis,
    NadiAmshaQueryRequest,
    NadiAmshaQueryResponse,
    NadiThemeQueryRequest,
    NadiThemeQueryResponse,
    NadiCategoryQueryRequest,
    NadiCategoryQueryResponse,
    NadiCompatibilityRequest,
    NadiCompatibilityResponse,
    NadiSpecialAmshasResponse,
    NadiChartRequest,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/nadi", tags=["nadi-astrology"])


def _create_nadi_data(birth_data: BirthDataRequest) -> Dict[str, Any]:
    """
    Generate Nadi chart data from birth_data.
    
    Returns:
        Dict with planetary positions and other Nadi-specific data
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
        
        # Calculate chart
        chart = Chart(
            birth_datetime=birth_dt,
            latitude=birth_data.latitude,
            longitude=birth_data.longitude,
            timezone=birth_data.timezone,
            location_name=birth_data.location_name,
            ayanamsa_type=birth_data.ayanamsa_type,
            house_system=birth_data.house_system,
            name=birth_data.name
        )
        
        chart_data = chart.calculate()
        
        # Extract planet longitudes
        planet_positions = {
            planet: data['longitude']
            for planet, data in chart_data['planetary_positions'].items()
            if planet != 'Ascendant'
        }
        
        return {
            'planetary_positions': planet_positions,
            'chart_data': chart_data
        }
        
    except Exception as e:
        logger.error(f"Error generating Nadi data: {e}")
        raise ValueError(f"Failed to generate Nadi data: {str(e)}")


# ============= API ENDPOINTS =============

@router.post("/analyze", response_model=NadiAnalysis, status_code=status.HTTP_200_OK)
async def analyze_nadi_chart(
    request: NadiChartRequest,
    key_info: dict = Depends(get_api_key)
):
    """
    Generate complete Nadi astrology analysis for a birth chart.
    
    Performs full Nadi analysis including:
    - Amsha calculations (150 or 249 fold)
    - Karmic theme interpretation for all planets
    - Dominant theme analysis
    - Special amsha detection (Kalpavriksha, Raja Yoga, Moksha, etc.)
    - Spiritual, material, and relationship indicators
    
    **Requires**: Valid API key (JE_CLIENT_ or JE_ADMIN_)
    
    Args:
        request: Birth data and analysis preferences
        
    Returns:
        Complete Nadi analysis with karmic themes and patterns
        
    Raises:
        HTTPException: If analysis fails
    """
    try:
        logger.info(f"Starting Nadi analysis for {request.name}")
        
        # Parse birth datetime
        birth_dt_str = request.birth_datetime.replace('Z', '').replace('+00:00', '')
        if 'T' in birth_dt_str:
            birth_dt = datetime.fromisoformat(birth_dt_str)
        else:
            birth_dt = datetime.strptime(birth_dt_str, '%Y-%m-%d %H:%M:%S')
        
        if birth_dt.tzinfo is not None:
            birth_dt = birth_dt.replace(tzinfo=None)
        
        # Calculate basic chart for planetary positions
        chart = Chart(
            birth_datetime=birth_dt,
            latitude=request.latitude,
            longitude=request.longitude,
            timezone=request.timezone,
            location_name=request.location_name,
            ayanamsa_type='LAHIRI',
            house_system='W',
            name=request.name
        )
        
        chart_data = chart.calculate()
        
        # Extract planet longitudes
        planet_positions = {
            planet: data['longitude']
            for planet, data in chart_data['planetary_positions'].items()
            if planet != 'Ascendant'
        }
        
        # Generate Nadi analysis
        nadi_analysis = NadiService.generate_nadi_analysis(
            planet_positions=planet_positions,
            division=request.division,
            include_dominant_themes=request.include_dominant_themes,
            top_themes_count=request.top_themes_count
        )
        
        logger.info(f"Nadi analysis completed for {request.name}")
        return nadi_analysis
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Nadi analysis failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate Nadi analysis: {str(e)}"
        )


@router.post("/analyze-v2", response_model=NadiAnalysis, status_code=status.HTTP_200_OK)
async def analyze_nadi_v2(
    request: NadiRequest,
    key_info: dict = Depends(get_api_key)
):
    """
    Nadi Astrology analysis with dual-input support (API v3.0.0).
    
    Accepts either:
    - birth_data: Self-contained input (generates chart internally)
    - planetary_positions: Pre-calculated data (legacy)
    
    Performs full Nadi analysis including:
    - Amsha calculations (150 or 249 fold)
    - Karmic theme interpretation for all planets
    - Dominant theme analysis
    - Special amsha detection (Kalpavriksha, Raja Yoga, Moksha, etc.)
    - Spiritual, material, and relationship indicators
    
    **Requires**: Valid API key (JE_CLIENT_ or JE_ADMIN_)
    
    Returns:
        Complete Nadi analysis with metadata indicating input type
    """
    try:
        # Determine input type and extract data
        if request.birth_data:
            input_type = 'birth_data'
            logger.info(f"Nadi analysis (birth_data) for {request.birth_data.name}")
            
            # Generate Nadi data from birth_data
            nadi_data = _create_nadi_data(request.birth_data)
            planet_positions = nadi_data['planetary_positions']
            
        else:
            input_type = 'pre_calculated'
            logger.info("Nadi analysis (pre-calculated data)")
            planet_positions = request.planetary_positions
        
        # Generate Nadi analysis using service
        nadi_analysis = NadiService.generate_nadi_analysis(
            planet_positions=planet_positions,
            division=request.division,
            include_dominant_themes=request.include_dominant_themes,
            top_themes_count=request.top_themes_count
        )
        
        # Add metadata
        nadi_analysis.metadata.update({
            'input_type': input_type,
            'api_version': '3.0.0',
            'calculated_at': datetime.utcnow().isoformat(),
            'module': 'nadi_astrology',
            'division': request.division
        })
        
        logger.info("Nadi analysis completed successfully")
        return nadi_analysis
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Nadi analysis failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate Nadi analysis: {str(e)}"
        )


@router.post("/amsha-lookup", response_model=NadiAmshaQueryResponse, status_code=status.HTTP_200_OK)
async def lookup_amsha(
    request: NadiAmshaQueryRequest,
    key_info: dict = Depends(get_api_key)
):
    """
    Look up Nadi amsha information for a specific longitude.
    
    Returns the karmic theme, special flags, and detailed amsha
    information for any given longitude.
    
    **Requires**: Valid API key (JE_CLIENT_ or JE_ADMIN_)
    
    Args:
        request: Longitude and division system
        
    Returns:
        Complete amsha information with karmic theme
        
    Raises:
        HTTPException: If query fails
    """
    try:
        logger.info(f"Amsha lookup for longitude: {request.longitude}")
        
        amsha_info = NadiService.query_amsha(
            request.longitude,
            request.division
        )
        
        return NadiAmshaQueryResponse(
            query_longitude=request.longitude,
            division_used=request.division,
            result=amsha_info
        )
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Amsha lookup failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to lookup amsha: {str(e)}"
        )


@router.post("/theme", response_model=NadiThemeQueryResponse, status_code=status.HTTP_200_OK)
async def get_theme_info(
    request: NadiThemeQueryRequest,
    key_info: dict = Depends(get_api_key)
):
    """
    Get detailed information about a specific karmic theme.
    
    Returns complete information about any of the 150 Nadi karmic themes
    including positive aspects, challenges, and remedies.
    
    **Requires**: Valid API key (JE_CLIENT_ or JE_ADMIN_)
    
    Args:
        request: Theme number (1-150)
        
    Returns:
        Complete theme information
        
    Raises:
        HTTPException: If theme not found
    """
    try:
        theme_info = NadiService.get_theme_info(request.theme_number)
        
        return NadiThemeQueryResponse(theme=theme_info)
        
    except ValueError as e:
        logger.error(f"Theme not found: {e}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Theme query failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get theme info: {str(e)}"
        )


@router.post("/category", response_model=NadiCategoryQueryResponse, status_code=status.HTTP_200_OK)
async def get_category_themes(
    request: NadiCategoryQueryRequest,
    key_info: dict = Depends(get_api_key)
):
    """
    Get all themes in a specific category.
    
    Categories:
    - Spiritual: Themes 1-20
    - Material: Themes 21-40
    - Relationships: Themes 41-60
    - Knowledge: Themes 61-80
    - Action: Themes 81-100
    - Transformation: Themes 101-120
    - Service: Themes 121-140
    - Completion: Themes 141-150
    
    **Requires**: Valid API key (JE_CLIENT_ or JE_ADMIN_)
    
    Args:
        request: Category name
        
    Returns:
        All themes in the category
        
    Raises:
        HTTPException: If category not found
    """
    try:
        category_info = NadiService.get_category_themes(request.category)
        
        return NadiCategoryQueryResponse(category_info=category_info)
        
    except ValueError as e:
        logger.error(f"Category not found: {e}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Category query failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get category: {str(e)}"
        )


@router.post("/compatibility", response_model=NadiCompatibilityResponse, status_code=status.HTTP_200_OK)
async def analyze_compatibility(
    request: NadiCompatibilityRequest,
    key_info: dict = Depends(get_api_key)
):
    """
    Analyze karmic compatibility between two planetary positions.
    
    Useful for:
    - Relationship analysis (Venus-Mars, Sun-Moon compatibility)
    - Planetary combinations
    - Synastry compatibility
    
    **Requires**: Valid API key (JE_CLIENT_ or JE_ADMIN_)
    
    Args:
        request: Two planet longitudes and division system
        
    Returns:
        Compatibility analysis with score and reasoning
        
    Raises:
        HTTPException: If analysis fails
    """
    try:
        compatibility = NadiService.analyze_compatibility(
            request.planet1_longitude,
            request.planet2_longitude,
            request.division
        )
        
        return NadiCompatibilityResponse(comparison=compatibility)
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Compatibility analysis failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze compatibility: {str(e)}"
        )


@router.get("/special-amshas", response_model=NadiSpecialAmshasResponse, status_code=status.HTTP_200_OK)
async def get_special_amshas(
    key_info: dict = Depends(get_api_key)
):
    """
    Get information about all special amsha types.
    
    Returns details about:
    - Kalpavriksha (wish-fulfilling)
    - Raja Yoga (power and leadership)
    - Moksha (spiritual liberation)
    - Pushkara (prosperity)
    - Amrita (healing and longevity)
    
    **Requires**: Valid API key (JE_CLIENT_ or JE_ADMIN_)
    
    Returns:
        Information about all special amshas
    """
    try:
        special_amshas = NadiService.get_special_amshas_info()
        
        return NadiSpecialAmshasResponse(special_amshas=special_amshas)
        
    except Exception as e:
        logger.error(f"Failed to get special amshas: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve special amshas: {str(e)}"
        )


@router.get("/info", status_code=status.HTTP_200_OK)
async def get_nadi_system_info(
    key_info: dict = Depends(get_api_key)
):
    """
    Get information about the Nadi astrology system.
    
    Returns details about:
    - Nadi system principles
    - Amsha divisions (150 and 249)
    - Karmic themes (8 categories)
    - Special amshas
    - Usage and interpretation
    
    **Requires**: Valid API key (JE_CLIENT_ or JE_ADMIN_)
    
    Returns:
        Information about Nadi astrology system
    """
    try:
        return {
            "system": "Nadi Astrology",
            "version": "1.0",
            "description": "Ancient karmic analysis system using amsha (subdivision) based theme interpretation",
            "key_features": {
                "amsha_divisions": {
                    "150_fold": "Primary system with 2.4° per amsha",
                    "249_fold": "Finer division with 1.446° per amsha",
                    "precision": "Highly precise karmic pattern detection"
                },
                "karmic_themes": {
                    "total": 150,
                    "categories": 8,
                    "description": "Each amsha maps to specific karmic pattern or life lesson",
                    "categories_list": [
                        "Spiritual Evolution (1-20)",
                        "Material Foundations (21-40)",
                        "Relationships & Connections (41-60)",
                        "Knowledge & Wisdom (61-80)",
                        "Action & Karma (81-100)",
                        "Transformation & Growth (101-120)",
                        "Service & Dharma (121-140)",
                        "Completion & Liberation (141-150)"
                    ]
                },
                "special_amshas": {
                    "types": 5,
                    "kalpavriksha": "Wish-fulfilling amshas",
                    "raja_yoga": "Power and leadership",
                    "moksha": "Spiritual liberation",
                    "pushkara": "Prosperity and success",
                    "amrita": "Healing and rejuvenation"
                },
                "analysis_features": {
                    "planetary_amshas": "Theme for each planet",
                    "dominant_themes": "Most prominent karmic patterns",
                    "spiritual_indicators": "Spiritual development markers",
                    "material_indicators": "Material success potential",
                    "relationship_patterns": "Karmic relationship dynamics",
                    "compatibility": "Planetary amsha compatibility"
                }
            },
            "use_cases": [
                "Deep karmic pattern analysis",
                "Understanding soul's journey and purpose",
                "Identifying life lessons and themes",
                "Spiritual growth indicators",
                "Relationship compatibility from karmic perspective",
                "Material vs spiritual balance",
                "Finding special blessings (Kalpavriksha, Raja Yoga, etc.)"
            ],
            "advantages": [
                "150 precise karmic themes vs traditional broad categories",
                "Identifies specific life lessons and patterns",
                "Detects special blessings and auspicious periods",
                "Complementary to traditional Vedic and KP systems",
                "Excellent for spiritual counseling and guidance"
            ],
            "api_endpoints": {
                "/nadi/analyze": "Complete Nadi analysis for birth chart",
                "/nadi/amsha-lookup": "Query amsha for any longitude",
                "/nadi/theme": "Get detailed theme information",
                "/nadi/category": "Get all themes in category",
                "/nadi/compatibility": "Analyze planetary compatibility",
                "/nadi/special-amshas": "Get special amsha information",
                "/nadi/info": "This endpoint - system information"
            }
        }
    except Exception as e:
        logger.error(f"Failed to get Nadi info: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve Nadi information: {str(e)}"
        )
