"""
Jaimini API Endpoints

Provides REST API endpoints for Jaimini astrology analysis including:
- Upapada Lagna (UL): Marriage lagna and spouse indicators
- A7 Arudha: Public perception of marriage
"""

from fastapi import APIRouter, HTTPException, status, Depends
from datetime import datetime
from typing import Dict, Any, List
import logging

from src.models.jaimini_models import (
    JaiminiRequest, BirthDataRequest,
    ArudhaRequest, ArudhaResponse, ArudhaPada, ArudhaSystem
)
from src.core.chart import Chart
from src.vedic.jaimini.upapada_calculator import UpapadaCalculator
from src.auth.api_keys import get_optional_api_key

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/jaimini", tags=["jaimini"])


def _parse_datetime(datetime_str: str) -> datetime:
    """Parse datetime string to datetime object."""
    clean_str = datetime_str.replace('Z', '').replace('+00:00', '')
    
    try:
        if 'T' in clean_str:
            dt = datetime.fromisoformat(clean_str)
        else:
            dt = datetime.strptime(clean_str, '%Y-%m-%d %H:%M:%S')
        
        if dt.tzinfo is not None:
            dt = dt.replace(tzinfo=None)
        
        return dt
    except Exception as e:
        logger.error(f"Failed to parse datetime '{datetime_str}': {e}")
        raise ValueError(f"Invalid datetime format: {datetime_str}")


def _create_jaimini_data(
    birth_data: BirthDataRequest,
    include_upapada: bool = True,
    include_a7_arudha: bool = True
) -> Dict[str, Any]:
    """Generate Jaimini analysis from birth data."""
    try:
        birth_dt = _parse_datetime(birth_data.birth_datetime)
        
        logger.info(
            f"Calculating Jaimini for {birth_data.name} at "
            f"{birth_data.location_name} on {birth_dt.strftime('%Y-%m-%d %H:%M:%S')}"
        )
        
        # Generate chart
        chart = Chart(
            birth_datetime=birth_dt,
            latitude=birth_data.latitude,
            longitude=birth_data.longitude,
            timezone=birth_data.timezone,
            location_name=birth_data.location_name,
            ayanamsa_type=birth_data.ayanamsa_type or "LAHIRI",
            house_system="W",
            name=birth_data.name
        )
        
        chart_data = chart.calculate()
        result = {"success": True}
        
        # Transform chart_data to format expected by UpapadaCalculator
        # UpapadaCalculator expects 'planets' key and 'ascendant' as dict with 'sign_number'
        transformed_data = {
            'ascendant': {
                'sign_number': int(chart_data['ascendant'] / 30),
                'longitude': chart_data['ascendant']
            },
            'planets': {}
        }
        
        # Transform planetary_positions to expected format
        for planet_name, planet_data in chart_data['planetary_positions'].items():
            if planet_name != 'Ascendant':  # Skip Ascendant in planets list
                transformed_data['planets'][planet_name] = {
                    'sign_number': planet_data['rashi']['rashi_number'] - 1,  # Convert to 0-indexed
                    'longitude': planet_data['longitude'],
                    'dignity': planet_data.get('dignity', 'Neutral')
                }
        
        # Initialize Upapada Calculator with transformed data
        upapada_calc = UpapadaCalculator(transformed_data)
        
        # Calculate Upapada Lagna
        if include_upapada:
            upapada = upapada_calc.calculate_upapada_lagna()
            result["upapada_lagna"] = {
                "sign": upapada.sign_name,
                "house": upapada.house_from_lagna,
                "lord": upapada.lord,
                "lord_placement": {
                    "house": upapada.lord_house,
                    "sign": upapada.lord_sign
                },
                "strength_score": upapada.strength_score,
                "second_from_ul": upapada.second_from_ul,
                "eighth_from_ul": upapada.eighth_from_ul,
                "benefic_aspects": upapada.benefic_aspects,
                "malefic_aspects": upapada.malefic_aspects,
                "interpretation": upapada.interpretation
            }
        
        # Calculate A7 Arudha
        if include_a7_arudha:
            a7 = upapada_calc.calculate_a7_arudha()
            result["a7_arudha"] = {
                "sign": a7.sign_name,
                "house": a7.house_from_lagna,
                "strength_score": a7.strength_score,
                "connection_to_ul": a7.connection_to_ul,
                "connection_to_7th": a7.connection_to_7th,
                "public_perception": a7.public_perception,
                "interpretation": a7.interpretation
            }
        
        return result
        
    except Exception as e:
        logger.error(f"Error generating Jaimini analysis: {e}", exc_info=True)
        raise ValueError(f"Failed to generate Jaimini analysis: {str(e)}")


@router.post("/analyze", status_code=status.HTTP_200_OK)
async def analyze_jaimini(
    request: JaiminiRequest,
    key_info: dict = Depends(get_optional_api_key)
):
    """
    Analyze Jaimini marriage indicators.
    
    This endpoint performs Jaimini analysis including:
    - **Upapada Lagna (UL)**: Marriage lagna calculated from 12th house lord
      * Shows reality of married life and spouse nature
      * 2nd from UL: Spouse's family and wealth
      * 8th from UL: Marriage stability and longevity
      * Strength scoring (0-100)
    
    - **A7 Arudha**: Arudha of 7th house (marriage)
      * Shows perceived image of marriage in society
      * How marriage is viewed by others
      * Connection to Upapada Lagna
    
    **Authentication**: Optional API key (JE_CLIENT_ or JE_ADMIN_)
    
    Args:
        request: Birth data and analysis preferences
        
    Returns:
        Complete Jaimini analysis with marriage indicators
        
    Raises:
        HTTPException: If calculation fails
    """
    try:
        logger.info(f"Starting Jaimini analysis for {request.birth_data.name}")
        
        # Generate Jaimini analysis
        result = _create_jaimini_data(
            birth_data=request.birth_data,
            include_upapada=request.include_upapada,
            include_a7_arudha=request.include_a7_arudha
        )
        
        # Add metadata
        result["metadata"] = {
            "api_version": "1.0.0",
            "module": "jaimini",
            "person": request.birth_data.name,
            "location": request.birth_data.location_name,
            "features_included": {
                "upapada_lagna": request.include_upapada,
                "a7_arudha": request.include_a7_arudha
            }
        }
        
        logger.info(
            f"Jaimini analysis completed successfully for {request.birth_data.name}"
        )
        
        return result
        
    except ValueError as e:
        logger.error(f"Validation error in Jaimini analysis: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Jaimini analysis error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Jaimini analysis failed. Please check your input data."
        )


@router.post("/arudha-padas", response_model=ArudhaResponse, status_code=status.HTTP_200_OK)
async def calculate_arudha_padas(
    request: ArudhaRequest,
    key_info: dict = Depends(get_optional_api_key)
):
    """
    Calculate all 12 Arudha Padas for comprehensive Jaimini analysis.
    
    ## What are Arudha Padas?
    
    **Arudha Pada** shows the **perceived/material manifestation** of each house:
    - Different from the house itself (which shows actual reality)
    - Shows how things appear vs how they actually are
    - Used for timing material events and understanding public perception
    
    ## Key Arudha Padas:
    
    - **AL (Arudha Lagna)**: Public image, how world sees you
    - **A2**: Wealth manifestation, family perception  
    - **A4**: Physical property, home environment
    - **A5**: Children's success, creative output
    - **A7**: Partnership quality, spouse's appearance
    - **A10**: Career reputation, professional status
    - **A12** (Upapada): Spouse's family nature
    
    ## Calculation Method:
    
    For each house H:
    1. Find lord of house H
    2. Count distance from H to lord's position
    3. Count same distance from lord → Arudha Pada
    4. Exception: If Arudha = same/7th house → Add 10 houses
    
    ## Use Cases:
    
    - Understanding gap between reality and perception
    - Material manifestation timing
    - Reputation analysis
    - Partnership quality assessment
    - Career planning
    - Property acquisition timing
    
    **Authentication**: Optional API key (JE_CLIENT_ or JE_ADMIN_)
    
    Args:
        request: Birth data for chart calculation
        
    Returns:
        Complete Arudha Pada system with all 12 Arudhas
        
    Raises:
        HTTPException: If calculation fails
    """
    try:
        logger.info(f"Starting Arudha Pada calculation for {request.birth_data.name}")
        
        # Parse datetime
        birth_dt = _parse_datetime(request.birth_data.birth_datetime)
        
        # Generate chart
        chart = Chart(
            birth_datetime=birth_dt,
            latitude=request.birth_data.latitude,
            longitude=request.birth_data.longitude,
            timezone=request.birth_data.timezone,
            location_name=request.birth_data.location_name,
            ayanamsa_type=request.birth_data.ayanamsa_type or "LAHIRI",
            house_system="W",
            name=request.birth_data.name
        )
        
        chart_data = chart.calculate()
        
        # Transform chart data for UpapadaCalculator
        transformed_data = {
            'ascendant': {
                'sign_number': int(chart_data['ascendant'] / 30),
                'longitude': chart_data['ascendant']
            },
            'planets': {}
        }
        
        for planet_name, planet_data in chart_data['planetary_positions'].items():
            if planet_name != 'Ascendant':
                transformed_data['planets'][planet_name] = {
                    'sign_number': planet_data['rashi']['rashi_number'] - 1,
                    'longitude': planet_data['longitude'],
                    'dignity': planet_data.get('dignity', 'Neutral')
                }
        
        # Calculate all Arudha Padas
        upapada_calc = UpapadaCalculator(transformed_data)
        arudha_padas_data = upapada_calc.calculate_all_arudha_padas()
        
        # Generate key insights
        insights = _generate_arudha_insights(arudha_padas_data)
        
        # Build ArudhaSystem
        arudha_system = ArudhaSystem(
            AL=ArudhaPada(**arudha_padas_data['AL']),
            A2=ArudhaPada(**arudha_padas_data['A2']),
            A3=ArudhaPada(**arudha_padas_data['A3']),
            A4=ArudhaPada(**arudha_padas_data['A4']),
            A5=ArudhaPada(**arudha_padas_data['A5']),
            A6=ArudhaPada(**arudha_padas_data['A6']),
            A7=ArudhaPada(**arudha_padas_data['A7']),
            A8=ArudhaPada(**arudha_padas_data['A8']),
            A9=ArudhaPada(**arudha_padas_data['A9']),
            A10=ArudhaPada(**arudha_padas_data['A10']),
            A11=ArudhaPada(**arudha_padas_data['A11']),
            A12=ArudhaPada(**arudha_padas_data['A12']),
            key_insights=insights,
            metadata={
                'system': 'Jaimini',
                'method': 'Classical Arudha Pada calculation',
                'calculated_at': datetime.utcnow().isoformat() + 'Z',
                'api_version': '1.0.0'
            }
        )
        
        logger.info(f"Arudha Pada calculation completed for {request.birth_data.name}")
        
        return ArudhaResponse(
            success=True,
            chart_id=request.chart_id,
            arudha_system=arudha_system,
            metadata={
                'person': request.birth_data.name,
                'location': request.birth_data.location_name
            }
        )
        
    except ValueError as e:
        logger.error(f"Validation error in Arudha Pada calculation: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Arudha Pada calculation error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Arudha Pada calculation failed: {str(e)}"
        )


def _generate_arudha_insights(arudha_data: Dict) -> List[str]:
    """
    Generate key insights from Arudha Pada analysis.
    
    Args:
        arudha_data: Dict with all Arudha Padas
        
    Returns:
        List of insight strings
    """
    insights = []
    
    # Insight 1: Arudha Lagna (most important)
    al = arudha_data['AL']
    insights.append(
        f"Your public image (AL) is in {al['arudha_pada_sign']} "
        f"({al['arudha_pada_house']}th house) - this is how the world perceives you"
    )
    
    # Insight 2: Career reputation (A10)
    a10 = arudha_data['A10']
    if a10['planets_in_arudha']:
        planets_str = ", ".join(a10['planets_in_arudha'])
        insights.append(
            f"Career reputation (A10) influenced by {planets_str} - "
            f"shapes your professional standing"
        )
    else:
        insights.append(
            f"Career reputation (A10) in {a10['arudha_pada_sign']} "
            f"shows natural professional perception"
        )
    
    # Insight 3: Wealth manifestation (A2)
    a2 = arudha_data['A2']
    insights.append(
        f"Wealth manifestation (A2) in {a2['arudha_pada_house']}th house - "
        f"indicates how material resources appear"
    )
    
    # Insight 4: Upapada (A12 - spouse's family)
    a12 = arudha_data['A12']
    insights.append(
        f"Spouse's family (A12/Upapada) in {a12['arudha_pada_sign']} "
        f"indicates their background and nature"
    )
    
    # Insight 5: Check if AL and A10 are together
    if al['arudha_pada_house'] == a10['arudha_pada_house']:
        insights.append(
            "AL and A10 together - public image strongly tied to career success"
        )
    
    # Insight 6: Check if multiple Arudhas in same house
    house_counts = {}
    for key, data in arudha_data.items():
        house = data['arudha_pada_house']
        house_counts[house] = house_counts.get(house, 0) + 1
    
    for house, count in house_counts.items():
        if count >= 3:
            insights.append(
                f"Multiple Arudhas ({count}) in {house}th house - "
                f"concentrated material manifestation in this life area"
            )
    
    return insights


@router.get("/arudha-padas/reference", status_code=status.HTTP_200_OK)
async def get_arudha_reference():
    """
    Get reference information about Arudha Padas.
    
    Provides:
    - Concept explanation
    - Calculation methodology
    - Key Arudha Padas and their meanings
    - Applications and usage
    - Classical text references
    
    Returns:
        Complete reference guide
    """
    return {
        "concept": {
            "name": "Arudha Pada",
            "meaning": "Mounted or Ascended position",
            "purpose": "Shows perceived reality vs actual reality",
            "origin": "Jaimini system of Vedic astrology",
            "difference_from_house": "House = actual reality, Arudha = how it manifests/appears"
        },
        "calculation": {
            "method": [
                "1. Find lord of house H",
                "2. Count distance from H to lord's position",
                "3. Count same distance from lord → Arudha Pada",
                "Exception: If lands in same/7th house, add 10 houses"
            ],
            "example": {
                "house": "10th house (Career)",
                "lord": "Mercury in 4th house",
                "distance": "7 houses from 10th to 4th",
                "calculation": "7 houses from 4th = 10th (exception!)",
                "result": "Add 10 → A10 in 8th house"
            }
        },
        "key_arudhas": {
            "AL": {
                "name": "Arudha Lagna",
                "importance": "Most important - Public image",
                "shows": "How the world perceives you"
            },
            "A2": {
                "name": "Dhana Arudha",
                "importance": "Wealth manifestation",
                "shows": "How wealth appears, family perception"
            },
            "A4": {
                "name": "Sukha Arudha",
                "importance": "Property and comfort",
                "shows": "Physical property, home environment"
            },
            "A5": {
                "name": "Putra Arudha",
                "importance": "Children success",
                "shows": "Children's achievements, creative output"
            },
            "A7": {
                "name": "Kalatra Arudha",
                "importance": "Partnership perception",
                "shows": "How marriage appears publicly"
            },
            "A10": {
                "name": "Karma Arudha",
                "importance": "Career reputation",
                "shows": "Professional status, public standing"
            },
            "A12": {
                "name": "Upapada",
                "importance": "Spouse's family",
                "shows": "Nature of in-laws, spouse background"
            }
        },
        "applications": [
            "Understanding perception vs reality gaps",
            "Timing material events and manifestations",
            "Reputation and public image analysis",
            "Partnership quality assessment",
            "Career and wealth planning",
            "Property acquisition timing",
            "Marriage analysis (Upapada)"
        ],
        "classical_sources": [
            "Jaimini Sutras (Upadesa Sutras)",
            "Jaimini Chara Dasha by K.N. Rao",
            "Brihat Parashara Hora Shastra (references)"
        ],
        "modern_applications": [
            "Social media presence (AL)",
            "Corporate reputation (A10)",
            "Real estate investments (A4)",
            "Business partnerships (A7)"
        ]
    }


@router.get("/health", status_code=status.HTTP_200_OK)
async def jaimini_health():
    """
    Health check endpoint for Jaimini module.
    
    Returns:
        Module status and version information
    """
    return {
        "status": "healthy",
        "module": "jaimini",
        "api_version": "1.0.0",
        "features": [
            "Upapada Lagna calculation",
            "A7 Arudha calculation",
            "All 12 Arudha Padas",
            "Marriage indicators",
            "Strength scoring",
            "Lord analysis"
        ]
    }
