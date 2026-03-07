"""
Varshaphal (Annual Charts) API Endpoints

REST API for calculating Varshaphal (Solar Return) charts and components.
"""

import logging
from fastapi import APIRouter, HTTPException, status
from datetime import datetime
from typing import Dict, Any

from src.vedic.varshaphal import VarshaphalCalculator
from src.models.varshaphal_v2 import VarshaphalRequestV2, BirthDataRequest
from src.models.varshaphal import (
    VarshaphalRequest,
    VarshaphalChart,
    SolarReturnTimeRequest,
    MuddaDashaRequest,
    SahamsRequest,
    TajikaYogasRequest,
    SolarReturnTime,
    MuddaDashaPeriod,
    Saham,
    TajikaYoga,
    TajikaAspect
)
from src.core.chart import Chart

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/varshaphal", tags=["Varshaphal"])


def _create_varshaphal_from_birth_data(
    birth_data: BirthDataRequest,
    return_year: int,
    location_type: str = "natal",
    current_latitude: float = None,
    current_longitude: float = None,
    current_location_name: str = None
) -> VarshaphalChart:
    """
    Generate Varshaphal chart from birth_data.
    
    Returns:
        Complete VarshaphalChart with all annual calculations
    """
    try:
        # Parse birth datetime
        birth_dt_str = birth_data.birth_datetime.replace('Z', '').replace('+00:00', '')
        if 'T' in birth_dt_str:
            birth_dt = datetime.fromisoformat(birth_dt_str)
        else:
            birth_dt = datetime.strptime(birth_dt_str, '%Y-%m-%d %H:%M:%S')
        
        if birth_dt.tzinfo is not None:
            birth_dt = birth_dt.replace(tzinfo=None)
        
        # Initialize calculator
        calc = VarshaphalCalculator()
        
        # Generate natal chart
        natal_chart = Chart(
            birth_datetime=birth_dt,
            latitude=birth_data.latitude,
            longitude=birth_data.longitude,
            timezone=birth_data.timezone,
            location_name=birth_data.location_name,
            ayanamsa_type=birth_data.ayanamsa_type or "LAHIRI"
        )
        
        natal_data = natal_chart.calculate()
        natal_sun_longitude = natal_data['planetary_positions']['Sun']['longitude']
        natal_asc = natal_data['ascendant']
        
        # Calculate solar return time
        solar_return_dt = calc.calculate_solar_return_time(
            natal_sun_longitude=natal_sun_longitude,
            return_year=return_year,
            timezone_name=birth_data.timezone
        )
        
        # Determine location for annual chart
        if location_type == "current" and current_latitude and current_longitude:
            latitude = current_latitude
            longitude = current_longitude
            location_name = current_location_name or "Current Location"
        else:
            latitude = birth_data.latitude
            longitude = birth_data.longitude
            location_name = birth_data.location_name
        
        # Generate varshaphal chart
        varshaphal_chart_obj = Chart(
            birth_datetime=solar_return_dt,
            latitude=latitude,
            longitude=longitude,
            timezone=birth_data.timezone,
            location_name=location_name,
            ayanamsa_type=birth_data.ayanamsa_type or "LAHIRI"
        )
        
        varshaphal_data = varshaphal_chart_obj.calculate()
        
        # Calculate Tajika aspects
        tajika_aspects = calc.calculate_tajika_aspects(
            varshaphal_data['planetary_positions']
        )
        
        # Calculate Mudda Dasha
        mudda_dasha_periods = calc.calculate_mudda_dasha(
            varshaphal_ascendant=varshaphal_data['ascendant'],
            solar_return_date=solar_return_dt
        )
        
        # Calculate Sahams
        sahams = calc.calculate_sahams(
            varshaphal_chart=varshaphal_data,
            natal_ascendant=natal_asc
        )
        
        # Detect Tajika yogas
        tajika_yogas = calc.detect_tajika_yogas(
            varshaphal_chart=varshaphal_data,
            tajika_aspects=tajika_aspects
        )
        
        # Calculate Muntha
        age = return_year - birth_dt.year
        muntha = calc.calculate_muntha(
            natal_ascendant=natal_asc,
            age=age,
            varshaphal_ascendant=varshaphal_data['ascendant']
        )
        
        # Determine Varshesh
        varshesh = calc.calculate_varshesh(
            muntha_sign_number=muntha['sign_number'],
            varshaphal_chart=varshaphal_data
        )
        
        # Generate life area outlooks
        life_outlooks = calc.generate_life_area_outlooks(
            varshaphal_chart=varshaphal_data,
            muntha=muntha,
            varshesh=varshesh,
            tajika_yogas=tajika_yogas
        )
        
        # Generate quarterly predictions
        quarterly_predictions = calc.generate_quarterly_predictions(
            mudda_dasha=mudda_dasha_periods,
            varshesh=varshesh
        )
        
        # Generate yearly themes
        yearly_themes = [
            varshesh['yearly_theme'],
            f"Muntha in {muntha['sign']} brings focus to {muntha['effect'].split('-')[1].strip() if '-' in muntha['effect'] else muntha['effect']}"
        ]
        
        # Generate basic predictions
        predictions = _generate_predictions(
            varshaphal_data, tajika_aspects, sahams, tajika_yogas
        )
        
        # Construct response
        from src.models.varshaphal import Muntha as MunthaModel, Varshesh as VarsheshModel
        
        response = VarshaphalChart(
            year=return_year,
            solar_return_time=SolarReturnTime(
                year=return_year,
                return_datetime=solar_return_dt,
                sun_longitude=varshaphal_data['planetary_positions']['Sun']['longitude'],
                location={
                    'name': location_name,
                    'latitude': latitude,
                    'longitude': longitude
                }
            ),
            natal_chart_id=None,
            planetary_positions=varshaphal_data['planetary_positions'],
            ascendant=varshaphal_data['ascendant'],
            houses=varshaphal_data['houses'],
            muntha=MunthaModel(**muntha),
            varshesh=VarsheshModel(**varshesh),
            tajika_aspects=[TajikaAspect(**asp) for asp in tajika_aspects],
            mudda_dasha=[MuddaDashaPeriod(**period) for period in mudda_dasha_periods],
            sahams={k: Saham(**v) for k, v in sahams.items()},
            tajika_yogas=[TajikaYoga(**yoga) for yoga in tajika_yogas],
            yearly_themes=yearly_themes,
            quarterly_predictions=quarterly_predictions,
            key_dates=[],
            career_outlook=life_outlooks['career_outlook'],
            relationship_outlook=life_outlooks['relationship_outlook'],
            health_outlook=life_outlooks['health_outlook'],
            financial_outlook=life_outlooks['financial_outlook'],
            natal_comparison=None,
            predictions=predictions
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Varshaphal generation failed: {e}", exc_info=True)
        raise ValueError(f"Failed to generate Varshaphal: {str(e)}")


@router.post("/calculate", response_model=VarshaphalChart, status_code=status.HTTP_200_OK)
async def calculate_varshaphal(request: VarshaphalRequest):
    """
    Calculate complete Varshaphal (Solar Return) chart for a specific year.
    
    This endpoint generates:
    - Solar return time (exact moment Sun returns to natal position)
    - Annual chart for that moment
    - Tajika aspects (degree-based)
    - Mudda Dasha periods (year-long system)
    - Sahams (Arabic parts)
    - Tajika yogas
    - Annual predictions
    
    Returns complete JSON with all annual calculations.
    """
    try:
        logger.info(f"Calculating Varshaphal for {request.name}, year {request.return_year}")
        
        # Initialize calculator
        calc = VarshaphalCalculator()
        
        # Step 1: Generate natal chart to get Sun position
        natal_chart = Chart(
            birth_datetime=request.birth_datetime,
            latitude=request.latitude,
            longitude=request.longitude,
            timezone=request.timezone,
            location_name=request.location_name,
            ayanamsa_type=request.ayanamsa_type or "LAHIRI"
        )
        
        natal_data = natal_chart.calculate()
        natal_sun_longitude = natal_data['planetary_positions']['Sun']['longitude']
        natal_asc = natal_data['ascendant']
        
        logger.info(f"Natal Sun at {natal_sun_longitude:.4f}°, Asc at {natal_asc:.4f}°")
        
        # Step 2: Calculate solar return time
        solar_return_dt = calc.calculate_solar_return_time(
            natal_sun_longitude=natal_sun_longitude,
            return_year=request.return_year,
            timezone_name=request.timezone
        )
        
        logger.info(f"Solar return time: {solar_return_dt}")
        
        # Step 3: Generate chart for solar return moment
        varshaphal_chart_obj = Chart(
            birth_datetime=solar_return_dt,
            latitude=request.latitude,
            longitude=request.longitude,
            timezone=request.timezone,
            location_name=request.location_name,
            ayanamsa_type=request.ayanamsa_type or "LAHIRI"
        )
        
        varshaphal_data = varshaphal_chart_obj.calculate()
        
        # Step 4: Calculate Tajika aspects
        tajika_aspects = calc.calculate_tajika_aspects(
            varshaphal_data['planetary_positions']
        )
        
        # Step 5: Calculate Mudda Dasha
        mudda_dasha_periods = calc.calculate_mudda_dasha(
            varshaphal_ascendant=varshaphal_data['ascendant'],
            solar_return_date=solar_return_dt
        )
        
        # Step 6: Calculate Sahams
        sahams = calc.calculate_sahams(
            varshaphal_chart=varshaphal_data,
            natal_ascendant=natal_asc
        )
        
        # Step 7: Detect Tajika yogas
        tajika_yogas = calc.detect_tajika_yogas(
            varshaphal_chart=varshaphal_data,
            tajika_aspects=tajika_aspects
        )
        
        # Step 8: Calculate Muntha (NEW)
        age = request.return_year - request.birth_datetime.year
        muntha = calc.calculate_muntha(
            natal_ascendant=natal_asc,
            age=age,
            varshaphal_ascendant=varshaphal_data['ascendant']
        )
        
        # Step 9: Determine Varshesh (NEW)
        varshesh = calc.calculate_varshesh(
            muntha_sign_number=muntha['sign_number'],
            varshaphal_chart=varshaphal_data
        )
        
        # Step 10: Generate life area outlooks (NEW)
        life_outlooks = calc.generate_life_area_outlooks(
            varshaphal_chart=varshaphal_data,
            muntha=muntha,
            varshesh=varshesh,
            tajika_yogas=tajika_yogas
        )
        
        # Step 11: Generate quarterly predictions (NEW)
        quarterly_predictions = calc.generate_quarterly_predictions(
            mudda_dasha=mudda_dasha_periods,
            varshesh=varshesh
        )
        
        # Step 12: Generate yearly themes (NEW)
        yearly_themes = [
            varshesh['yearly_theme'],
            f"Muntha in {muntha['sign']} brings focus to {muntha['effect'].split('-')[1].strip() if '-' in muntha['effect'] else muntha['effect']}"
        ]
        
        # Step 13: Generate basic predictions (legacy)
        predictions = _generate_predictions(
            varshaphal_data, tajika_aspects, sahams, tajika_yogas
        )
        
        # Construct response
        from src.models.varshaphal import Muntha as MunthaModel, Varshesh as VarsheshModel
        
        response = VarshaphalChart(
            year=request.return_year,
            solar_return_time=SolarReturnTime(
                year=request.return_year,
                return_datetime=solar_return_dt,
                sun_longitude=varshaphal_data['planetary_positions']['Sun']['longitude'],
                location={
                    'name': request.location_name,
                    'latitude': request.latitude,
                    'longitude': request.longitude
                }
            ),
            natal_chart_id=None,  # Could be added if chart is stored
            planetary_positions=varshaphal_data['planetary_positions'],
            ascendant=varshaphal_data['ascendant'],
            houses=varshaphal_data['houses'],
            
            # NEW: Muntha and Varshesh
            muntha=MunthaModel(**muntha),
            varshesh=VarsheshModel(**varshesh),
            
            # Tajika calculations
            tajika_aspects=[TajikaAspect(**asp) for asp in tajika_aspects],
            mudda_dasha=[MuddaDashaPeriod(**period) for period in mudda_dasha_periods],
            sahams={k: Saham(**v) for k, v in sahams.items()},
            tajika_yogas=[TajikaYoga(**yoga) for yoga in tajika_yogas],
            
            # NEW: Enhanced predictions
            yearly_themes=yearly_themes,
            quarterly_predictions=quarterly_predictions,
            key_dates=[],  # Can be enhanced later with transit analysis
            
            # NEW: Life area outlooks
            career_outlook=life_outlooks['career_outlook'],
            relationship_outlook=life_outlooks['relationship_outlook'],
            health_outlook=life_outlooks['health_outlook'],
            financial_outlook=life_outlooks['financial_outlook'],
            
            # Optional: Natal comparison (can be enhanced)
            natal_comparison=None,
            
            # Legacy field for backward compatibility
            predictions=predictions
        )
        
        logger.info(f"Varshaphal calculation complete for {request.name}")
        return response
        
    except Exception as e:
        logger.error(f"Varshaphal calculation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate Varshaphal: {str(e)}"
        )


@router.post("/solar-return-time", response_model=SolarReturnTime, status_code=status.HTTP_200_OK)
async def calculate_solar_return_time(request: SolarReturnTimeRequest):
    """
    Find exact time of solar return for a specific year.
    
    Returns the precise moment when the Sun returns to its natal position.
    Useful for pre-calculation or verification.
    """
    try:
        calc = VarshaphalCalculator()
        
        solar_return_dt = calc.calculate_solar_return_time(
            natal_sun_longitude=request.natal_sun_longitude,
            return_year=request.year,
            timezone_name=request.timezone
        )
        
        return SolarReturnTime(
            year=request.year,
            return_datetime=solar_return_dt,
            sun_longitude=request.natal_sun_longitude,
            location={'timezone': request.timezone}
        )
        
    except Exception as e:
        logger.error(f"Solar return time calculation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate solar return time: {str(e)}"
        )


@router.post("/mudda-dasha", status_code=status.HTTP_200_OK)
async def calculate_mudda_dasha(request: MuddaDashaRequest):
    """
    Calculate Mudda Dasha periods for annual chart.
    
    Mudda Dasha is a year-long period system where each of the 7 planets
    rules specific months starting from the ascendant lord.
    """
    try:
        calc = VarshaphalCalculator()
        
        mudda_periods = calc.calculate_mudda_dasha(
            varshaphal_ascendant=request.varshaphal_ascendant,
            solar_return_date=request.solar_return_date
        )
        
        return {
            'success': True,
            'mudda_dasha_periods': mudda_periods,
            'total_periods': len(mudda_periods)
        }
        
    except Exception as e:
        logger.error(f"Mudda Dasha calculation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate Mudda Dasha: {str(e)}"
        )


@router.post("/sahams", status_code=status.HTTP_200_OK)
async def calculate_sahams(request: SahamsRequest):
    """
    Calculate Sahams (Arabic parts) for annual chart.
    
    Returns important Sahams including:
    - Fortune (Punya Saham)
    - Prosperity (Vidya Saham)
    - Marriage (Vivaha Saham)
    - Children (Putra Saham)
    - Career (Karma Saham)
    """
    try:
        calc = VarshaphalCalculator()
        
        sahams = calc.calculate_sahams(
            varshaphal_chart=request.varshaphal_chart,
            natal_ascendant=request.natal_ascendant
        )
        
        return {
            'success': True,
            'sahams': sahams,
            'total_sahams': len(sahams)
        }
        
    except Exception as e:
        logger.error(f"Sahams calculation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate Sahams: {str(e)}"
        )


@router.post("/tajika-yogas", status_code=status.HTTP_200_OK)
async def detect_tajika_yogas(request: TajikaYogasRequest):
    """
    Detect Tajika yogas in annual chart.
    
    Identifies special planetary combinations specific to annual predictions including:
    - Ishrafa Yoga (career aspects)
    - Nakta Yoga (Moon-Sun relationship)
    - Benefic/Malefic combinations
    """
    try:
        calc = VarshaphalCalculator()
        
        yogas = calc.detect_tajika_yogas(
            varshaphal_chart=request.varshaphal_chart,
            tajika_aspects=request.tajika_aspects
        )
        
        return {
            'success': True,
            'tajika_yogas': yogas,
            'total_yogas': len(yogas),
            'positive_yogas': len([y for y in yogas if y.get('type') == 'positive']),
            'negative_yogas': len([y for y in yogas if y.get('type') == 'negative'])
        }
        
    except Exception as e:
        logger.error(f"Tajika yoga detection failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to detect Tajika yogas: {str(e)}"
        )


@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    """Health check for Varshaphal API."""
    return {
        "status": "healthy",
        "service": "varshaphal",
        "version": "1.0.0"
    }


def _generate_predictions(
    varshaphal_data: Dict,
    tajika_aspects: list,
    sahams: Dict,
    tajika_yogas: list
) -> Dict:
    """
    Generate basic annual predictions based on chart analysis.
    
    This is a simplified prediction system - can be enhanced with AI/ML.
    """
    predictions = {
        'overall': '',
        'career': '',
        'relationships': '',
        'health': '',
        'wealth': ''
    }
    
    # Count positive vs negative yogas
    positive_count = len([y for y in tajika_yogas if y.get('type') == 'positive'])
    negative_count = len([y for y in tajika_yogas if y.get('type') == 'negative'])
    
    # Overall prediction
    if positive_count > negative_count:
        predictions['overall'] = "Generally favorable year with good opportunities"
    elif negative_count > positive_count:
        predictions['overall'] = "Challenging year requiring caution and patience"
    else:
        predictions['overall'] = "Mixed year with both opportunities and challenges"
    
    # Career prediction (based on Karma Saham and aspects)
    career_saham = sahams.get('career', {})
    career_house = career_saham.get('house', 0)
    if career_house in [1, 10, 11]:
        predictions['career'] = "Strong potential for professional growth and recognition"
    else:
        predictions['career'] = "Steady progress with focus on skill development"
    
    # Relationship prediction (based on Marriage Saham)
    marriage_saham = sahams.get('marriage', {})
    marriage_house = marriage_saham.get('house', 0)
    if marriage_house in [1, 7, 11]:
        predictions['relationships'] = "Harmonious relationships and possible new connections"
    else:
        predictions['relationships'] = "Relationships require attention and communication"
    
    # Wealth prediction (based on Fortune and Prosperity Sahams)
    fortune_saham = sahams.get('fortune', {})
    prosperity_saham = sahams.get('prosperity', {})
    if fortune_saham.get('house', 0) in [2, 11] or prosperity_saham.get('house', 0) in [2, 11]:
        predictions['wealth'] = "Financial gains likely through various channels"
    else:
        predictions['wealth'] = "Financial stability with careful management"
    
    # Health prediction (simplified)
    predictions['health'] = "Maintain good health practices and regular checkups"
    
    return predictions
