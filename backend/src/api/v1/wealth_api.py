"""
Wealth API Endpoints

Provides REST API endpoints for wealth analysis using D3 (Dreshkana) chart.
"""

from fastapi import APIRouter, HTTPException, status, Depends
from datetime import datetime
from typing import Dict, Any
import logging

from src.models.wealth_models import WealthRequest, BirthDataRequest
from src.core.chart import Chart
from src.vedic.wealth.d3_analysis import analyze_d3_wealth
from src.auth.api_keys import get_optional_api_key

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/wealth", tags=["wealth"])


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


def _create_wealth_data(birth_data: BirthDataRequest) -> Dict[str, Any]:
    """Generate wealth analysis from birth data."""
    try:
        birth_dt = _parse_datetime(birth_data.birth_datetime)
        
        logger.info(
            f"Calculating wealth for {birth_data.name} at "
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
            ['D3']
        )
        
        # Get D3 chart
        d3_chart = divisional_charts.get('D3', {})
        
        # Get birth ascendant lord
        asc_sign = int(chart_data['ascendant'] / 30)
        from src.core.planets import RASHI_LORDS
        birth_asc_lord = RASHI_LORDS[asc_sign]
        
        # Analyze wealth
        wealth_analysis = analyze_d3_wealth(
            d3_chart=d3_chart,
            birth_asc_lord=birth_asc_lord
        )
        
        result = {
            "success": True,
            "wealth_score": wealth_analysis.get("wealth_score", "MEDIUM"),
            "d3_indicators": wealth_analysis.get("d3_indicators", {}),
            "wealth_generating_planets": wealth_analysis.get("wealth_generating_planets", []),
            "detailed_analysis": wealth_analysis.get("detailed_analysis", {})
        }
        
        return result
        
    except Exception as e:
        logger.error(f"Error generating wealth analysis: {e}", exc_info=True)
        raise ValueError(f"Failed to generate wealth analysis: {str(e)}")


@router.post("/analyze", status_code=status.HTTP_200_OK)
async def analyze_wealth(
    request: WealthRequest,
    key_info: dict = Depends(get_optional_api_key)
):
    """
    Analyze wealth indicators using D3 chart.
    
    This endpoint performs wealth analysis including:
    - **D3 Analysis**: 5 wealth indicator rules
      * Rule 1: D3 Asc Lord in Kendra (1,4,7,10) = Wealth guaranteed
      * Rule 2: D3 Asc Lord aspects D3 Ascendant = Wealth will come
      * Rule 3: Strong planet in D3 Ascendant = Wealth indicator
      * Rule 4: Exalted/Own sign planet in D3 Kendra = Wealth through dasha
      * Rule 5: Birth Asc Lord + D3 Asc Lord both in Kendra = Ensures wealth
    
    - **Wealth Score**: HIGH, MEDIUM, or LOW based on indicator rules
    - **Wealth-Generating Planets**: Planets that indicate wealth periods
    - **Dhana Yogas**: Wealth combinations (if enabled)
    - **Dasha Periods**: Favorable wealth periods (if enabled)
    
    **Authentication**: Optional API key (JE_CLIENT_ or JE_ADMIN_)
    
    Args:
        request: Birth data and analysis preferences
        
    Returns:
        Complete wealth analysis with D3 indicators
        
    Raises:
        HTTPException: If calculation fails
    """
    try:
        logger.info(f"Starting wealth analysis for {request.birth_data.name}")
        
        # Generate wealth analysis
        result = _create_wealth_data(birth_data=request.birth_data)
        
        # Add metadata
        result["metadata"] = {
            "api_version": "1.0.0",
            "module": "wealth",
            "person": request.birth_data.name,
            "location": request.birth_data.location_name,
            "features_included": {
                "d3_analysis": request.include_d3_analysis,
                "dhana_yogas": request.include_dhana_yogas,
                "dasha_periods": request.include_dasha_periods
            }
        }
        
        logger.info(
            f"Wealth analysis completed successfully for {request.birth_data.name}"
        )
        
        return result
        
    except ValueError as e:
        logger.error(f"Validation error in wealth analysis: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Wealth analysis error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Wealth analysis failed. Please check your input data."
        )


@router.get("/health", status_code=status.HTTP_200_OK)
async def wealth_health():
    """
    Health check endpoint for Wealth module.
    
    Returns:
        Module status and version information
    """
    return {
        "status": "healthy",
        "module": "wealth",
        "api_version": "1.0.0",
        "features": [
            "D3 (Dreshkana) analysis",
            "5 wealth indicator rules",
            "Wealth score calculation",
            "Wealth-generating planets",
            "Dhana yogas",
            "Dasha periods"
        ]
    }
