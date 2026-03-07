"""
Career API Endpoints

Provides REST API endpoints for career analysis using D10 Devata system.
"""

from fastapi import APIRouter, HTTPException, status, Depends
from datetime import datetime
from typing import Dict, Any
import logging

from src.models.career_models import CareerRequest, BirthDataRequest
from src.core.chart import Chart
from src.vedic.career.d10_devata import analyze_d10_career
from src.auth.api_keys import get_optional_api_key

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/career", tags=["career"])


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


def _create_career_data(birth_data: BirthDataRequest) -> Dict[str, Any]:
    """Generate career analysis from birth data."""
    try:
        birth_dt = _parse_datetime(birth_data.birth_datetime)
        
        logger.info(
            f"Calculating career for {birth_data.name} at "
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
        
        # Calculate divisional charts
        from src.core.divisional_charts import DivisionalChartCalculator
        div_calc = DivisionalChartCalculator()
        divisional_charts = div_calc.calculate_all_divisional_charts(
            chart_data['planetary_positions'],
            ['D10']
        )
        
        # Get D10 chart
        d10_chart = divisional_charts.get('D10', {})
        
        # Analyze career - check function signature
        career_analysis = analyze_d10_career(
            d10_chart=d10_chart,
            birth_chart=chart_data
        )
        
        result = {
            "success": True,
            "primary_devata": career_analysis.get("primary_devata", {}),
            "secondary_devata": career_analysis.get("secondary_devata", {}),
            "tertiary_devata": career_analysis.get("tertiary_devata", {}),
            "suitable_career_fields": career_analysis.get("suitable_career_fields", []),
            "d10_analysis": career_analysis.get("d10_analysis", {})
        }
        
        return result
        
    except Exception as e:
        logger.error(f"Error generating career analysis: {e}", exc_info=True)
        raise ValueError(f"Failed to generate career analysis: {str(e)}")


@router.post("/analyze", status_code=status.HTTP_200_OK)
async def analyze_career(
    request: CareerRequest,
    key_info: dict = Depends(get_optional_api_key)
):
    """
    Analyze career using D10 Devata system.
    
    This endpoint performs career analysis including:
    - **D10 Devata System**: Maps planets to 9 divine energies (each 3°20' division)
      * Indra: Leadership, politics, authority
      * Agni: Creativity, government, filmmaking
      * Yama: Law, regulations, technical work
      * Rakshas: Entrepreneurship, astrology, non-traditional
      * Varuna: Research, security, medicine
      * Vayu: Communication, psychology, marketing
      * Kuber: Finance, banking, accounting
      * Ishaan: Teaching, guidance, counseling
      * Brahma: Behind-scenes work, research, ancestry
    
    - **3-Layer Analysis**:
      * Layer 1 (Primary): D1 Asc Lord + D10 10th Lord devatas
      * Layer 2 (Secondary): D10 Asc Lord devata
      * Layer 3 (Tertiary): D1 10th Lord devata
    
    - **Suitable Career Fields**: Based on devata combinations
    - **D10 Strength Analysis**: Career promise and 10th house strength
    
    **Authentication**: Optional API key (JE_CLIENT_ or JE_ADMIN_)
    
    Args:
        request: Birth data and analysis preferences
        
    Returns:
        Complete career analysis with devata mappings
        
    Raises:
        HTTPException: If calculation fails
    """
    try:
        logger.info(f"Starting career analysis for {request.birth_data.name}")
        
        # Generate career analysis
        result = _create_career_data(birth_data=request.birth_data)
        
        # Add metadata
        result["metadata"] = {
            "api_version": "1.0.0",
            "module": "career",
            "person": request.birth_data.name,
            "location": request.birth_data.location_name,
            "features_included": {
                "devata_analysis": request.include_devata_analysis,
                "d10_analysis": request.include_d10_analysis,
                "suitable_fields": request.include_suitable_fields
            }
        }
        
        logger.info(
            f"Career analysis completed successfully for {request.birth_data.name}"
        )
        
        return result
        
    except ValueError as e:
        logger.error(f"Validation error in career analysis: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Career analysis error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Career analysis failed. Please check your input data."
        )


@router.get("/health", status_code=status.HTTP_200_OK)
async def career_health():
    """
    Health check endpoint for Career module.
    
    Returns:
        Module status and version information
    """
    return {
        "status": "healthy",
        "module": "career",
        "api_version": "1.0.0",
        "features": [
            "D10 (Dashamsha) analysis",
            "9 Devata system",
            "3-layer career analysis",
            "Suitable career fields",
            "Career timing"
        ]
    }
