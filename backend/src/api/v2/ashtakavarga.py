"""
Ashtakavarga API endpoints for Vedic Astrology.
Provides Bhinna Ashtakavarga, Sarvashtakavarga, and transit predictions.
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any, Optional
from datetime import datetime

from src.vedic.ashtakavarga import AshtakavargaCalculator
from src.core.chart import Chart
from src.models.ashtakavarga import (
    AshtakavargaRequest,
    BhinnaAshtakavargaRequest,
    BirthDataRequest
)

router = APIRouter(prefix="/ashtakavarga", tags=["Ashtakavarga"])


def _create_chart(birth_data: BirthDataRequest) -> Chart:
    """Helper to create chart from birth data."""
    from dateutil import parser
    birth_dt = parser.isoparse(birth_data.birth_datetime)
    birth_dt_clean = birth_dt.replace(tzinfo=None) if birth_dt.tzinfo else birth_dt
    
    return Chart(
        birth_datetime=birth_dt_clean,
        latitude=birth_data.latitude,
        longitude=birth_data.longitude,
        timezone=birth_data.timezone,
        location_name=birth_data.location_name,
        ayanamsa_type=birth_data.ayanamsa_type,
        house_system=birth_data.house_system,
        name=birth_data.name
    )


@router.post("/calculate")
async def calculate_ashtakavarga(request: AshtakavargaRequest):
    """
    Calculate complete Ashtakavarga system.
    
    Supports dual input:
    - Option A: birth_data (self-contained)
    - Option B: birth_datetime, latitude, longitude, timezone (legacy)
    
    Returns:
    - Bhinna Ashtakavarga for each planet (Sun through Saturn)
    - Sarvashtakavarga (combined scores from all planets)
    - House-wise interpretations
    - Planetary strength analysis
    - Transit predictions for each house
    
    Ashtakavarga is a highly accurate predictive system that assigns benefic points (bindus)
    to each house based on planetary positions. It's especially useful for:
    - Timing events and activities
    - Understanding house strength
    - Transit predictions
    - Identifying favorable and challenging periods
    """
    try:
        # Determine input type and create chart
        if request.birth_data:
            chart = _create_chart(request.birth_data)
            input_type = 'birth_data'
        else:
            # Legacy input
            birth_dt_clean = request.birth_datetime.replace(tzinfo=None) if request.birth_datetime.tzinfo else request.birth_datetime
            chart = Chart(
                birth_datetime=birth_dt_clean,
                latitude=request.latitude,
                longitude=request.longitude,
                timezone=request.timezone,
                location_name="Ashtakavarga Calculation",
                ayanamsa_type=request.ayanamsa_type or "lahiri",
                house_system="W",
                name="Ashtakavarga Chart"
            )
            input_type = 'pre_calculated'
        
        chart_data = chart.calculate()
        
        # Prepare planetary positions
        planetary_positions = {}
        for planet_name, position in chart_data['planetary_positions'].items():
            if planet_name not in ["Ascendant", "Rahu", "Ketu"]:
                planetary_positions[planet_name] = position
        
        # Calculate Ashtakavarga
        ashtakavarga_calc = AshtakavargaCalculator()
        ashtakavarga_data = ashtakavarga_calc.calculate_complete_ashtakavarga(planetary_positions)
        
        return {
            "status": "success",
            "ashtakavarga": ashtakavarga_data,
            "calculation_notes": [
                "Bhinna Ashtakavarga shows individual planet contributions",
                "Sarvashtakavarga combines all planetary contributions",
                "House scores above 30 bindus are considered very favorable",
                "Transit scores indicate timing for activities in each house area",
                "Planetary strength percentage shows effectiveness relative to standard"
            ],
            "metadata": {
                "input_type": input_type,
                "api_version": "3.0.0",
                "module": "ashtakavarga",
                "endpoint": "calculate"
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error calculating Ashtakavarga: {str(e)}"
        )


@router.post("/sarvashtakavarga")
async def calculate_sarvashtakavarga_only(request: AshtakavargaRequest):
    """
    Calculate Sarvashtakavarga (combined house scores) only.
    
    Returns combined benefic points for each house from all planets.
    This is the most commonly used Ashtakavarga for practical predictions.
    
    Interpretation guide:
    - 35+ bindus: Excellent, very auspicious
    - 30-34 bindus: Very good, highly favorable
    - 25-29 bindus: Good, favorable outcomes
    - 20-24 bindus: Moderate, mixed results
    - Below 20: Challenging, requires extra effort
    """
    try:
        # Determine input type and create chart
        if request.birth_data:
            chart = _create_chart(request.birth_data)
            input_type = 'birth_data'
        else:
            # Legacy input
            birth_dt_clean = request.birth_datetime.replace(tzinfo=None) if request.birth_datetime.tzinfo else request.birth_datetime
            chart = Chart(
                birth_datetime=birth_dt_clean,
                latitude=request.latitude,
                longitude=request.longitude,
                timezone=request.timezone,
                location_name="Sarvashtakavarga Calculation",
                ayanamsa_type=request.ayanamsa_type or "lahiri",
                house_system="W",
                name="Sarvashtakavarga Chart"
            )
            input_type = 'pre_calculated'
        
        chart_data = chart.calculate()
        
        # Prepare planetary positions
        planetary_positions = {}
        for planet_name, position in chart_data['planetary_positions'].items():
            if planet_name not in ["Ascendant", "Rahu", "Ketu"]:
                planetary_positions[planet_name] = position
        
        # Calculate Ashtakavarga
        ashtakavarga_calc = AshtakavargaCalculator()
        ashtakavarga_data = ashtakavarga_calc.calculate_complete_ashtakavarga(planetary_positions)
        
        return {
            "status": "success",
            "sarvashtakavarga": ashtakavarga_data['sarvashtakavarga'],
            "interpretations": ashtakavarga_data['interpretations'],
            "house_meanings": {
                1: "Self, personality, health, vitality",
                2: "Wealth, family, speech, values",
                3: "Siblings, courage, short journeys, communication",
                4: "Mother, home, property, emotional foundation",
                5: "Children, creativity, intelligence, past karma",
                6: "Health, enemies, service, daily work",
                7: "Spouse, partnerships, business, relationships",
                8: "Longevity, transformation, inheritance, occult",
                9: "Father, luck, dharma, higher learning, long journeys",
                10: "Career, status, authority, public life",
                11: "Gains, income, aspirations, elder siblings",
                12: "Losses, expenses, spirituality, foreign lands"
            },
            "metadata": {
                "input_type": input_type,
                "api_version": "3.0.0",
                "module": "ashtakavarga",
                "endpoint": "sarvashtakavarga"
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error calculating Sarvashtakavarga: {str(e)}"
        )


@router.post("/bhinna/{planet}")
async def calculate_bhinna_ashtakavarga(planet: str, request: BhinnaAshtakavargaRequest):
    """
    Calculate Bhinna Ashtakavarga for a specific planet.
    
    Available planets: Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn
    
    Returns the individual contribution of the specified planet to house scores.
    Each planet has standard expected bindus:
    - Sun: 49, Moon: 49, Mars: 39, Mercury: 54
    - Jupiter: 56, Venus: 52, Saturn: 39
    
    Use this for:
    - Understanding planet-specific influences in different houses
    - Timing activities related to specific planetary significations
    - Assessing planetary strength across the chart
    """
    try:
        planet = planet.capitalize()
        valid_planets = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
        
        if planet not in valid_planets:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid planet. Must be one of: {', '.join(valid_planets)}"
            )
        
        # Determine input type and create chart
        if request.birth_data:
            chart = _create_chart(request.birth_data)
            input_type = 'birth_data'
        else:
            # Legacy input
            birth_dt_clean = request.birth_datetime.replace(tzinfo=None) if request.birth_datetime.tzinfo else request.birth_datetime
            chart = Chart(
                birth_datetime=birth_dt_clean,
                latitude=request.latitude,
                longitude=request.longitude,
                timezone=request.timezone,
                location_name="Bhinna Ashtakavarga Calculation",
                ayanamsa_type=request.ayanamsa_type or "lahiri",
                house_system="W",
                name="Bhinna Ashtakavarga Chart"
            )
            input_type = 'pre_calculated'
        
        chart_data = chart.calculate()
        
        # Prepare planetary positions
        planetary_positions = {}
        for planet_name, position in chart_data['planetary_positions'].items():
            if planet_name not in ["Ascendant", "Rahu", "Ketu"]:
                planetary_positions[planet_name] = position
        
        # Calculate Ashtakavarga
        ashtakavarga_calc = AshtakavargaCalculator()
        ashtakavarga_data = ashtakavarga_calc.calculate_complete_ashtakavarga(planetary_positions)
        
        if planet not in ashtakavarga_data['bhinna_ashtakavarga']:
            raise HTTPException(
                status_code=404,
                detail=f"Bhinna Ashtakavarga data not found for {planet}"
            )
        
        bhinna_data = ashtakavarga_data['bhinna_ashtakavarga'][planet]
        planetary_strength = ashtakavarga_data['interpretations']['planetary_strength'].get(planet, {})
        
        return {
            "status": "success",
            "planet": planet,
            "bhinna_ashtakavarga": bhinna_data,
            "strength_analysis": planetary_strength,
            "interpretation_guide": {
                "house_scores": "Points contributed by this planet to each house",
                "total_bindus": "Total benefic points from this planet",
                "standard": "Expected standard bindus for this planet",
                "percentage": "Actual vs standard percentage (>90% = strong)"
            },
            "metadata": {
                "input_type": input_type,
                "api_version": "3.0.0",
                "module": "ashtakavarga",
                "endpoint": "bhinna",
                "planet": planet
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error calculating Bhinna Ashtakavarga: {str(e)}"
        )


@router.post("/transit-predictions")
async def get_transit_predictions(request: AshtakavargaRequest):
    """
    Get transit predictions based on Ashtakavarga scores.
    
    Returns guidance for transiting planets through each house based on
    the Ashtakavarga scores. Higher scores indicate more favorable transits.
    
    Use this for:
    - Determining best times for house-specific activities
    - Understanding current transit impacts
    - Planning important events and initiatives
    """
    try:
        # Determine input type and create chart
        if request.birth_data:
            chart = _create_chart(request.birth_data)
            input_type = 'birth_data'
        else:
            # Legacy input
            birth_dt_clean = request.birth_datetime.replace(tzinfo=None) if request.birth_datetime.tzinfo else request.birth_datetime
            chart = Chart(
                birth_datetime=birth_dt_clean,
                latitude=request.latitude,
                longitude=request.longitude,
                timezone=request.timezone,
                location_name="Transit Predictions",
                ayanamsa_type=request.ayanamsa_type or "lahiri",
                house_system="W",
                name="Transit Chart"
            )
            input_type = 'pre_calculated'
        
        chart_data = chart.calculate()
        
        # Prepare planetary positions
        planetary_positions = {}
        for planet_name, position in chart_data['planetary_positions'].items():
            if planet_name not in ["Ascendant", "Rahu", "Ketu"]:
                planetary_positions[planet_name] = position
        
        # Calculate Ashtakavarga
        ashtakavarga_calc = AshtakavargaCalculator()
        ashtakavarga_data = ashtakavarga_calc.calculate_complete_ashtakavarga(planetary_positions)
        
        return {
            "status": "success",
            "transit_predictions": ashtakavarga_data['transit_scores'],
            "guidance": {
                "favorable": "Houses with 28+ bindus - excellent for activities",
                "moderate": "Houses with 22-27 bindus - proceed with caution",
                "challenging": "Houses below 22 bindus - delay major activities",
                "usage": "Match transiting planet positions with house scores"
            },
            "house_meanings": {
                1: "Health, vitality, new beginnings",
                2: "Income, family matters, acquisitions",
                3: "Short travels, communication, siblings",
                4: "Property, vehicles, emotional matters",
                5: "Children, investments, creative projects",
                6: "Competition, health issues, service",
                7: "Partnerships, marriage, business deals",
                8: "Unexpected changes, inheritance, research",
                9: "Long journeys, education, spiritual growth",
                10: "Career advancement, public recognition",
                11: "Gains, fulfillment of desires, networking",
                12: "Expenses, foreign travel, spiritual retreat"
            },
            "metadata": {
                "input_type": input_type,
                "api_version": "3.0.0",
                "module": "ashtakavarga",
                "endpoint": "transit_predictions"
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating transit predictions: {str(e)}"
        )


@router.get("/info")
async def get_ashtakavarga_info():
    """
    Get information about the Ashtakavarga system.
    
    Returns educational content about Ashtakavarga calculation,
    interpretation, and usage in Vedic astrology.
    """
    return {
        "name": "Ashtakavarga System",
        "description": "A predictive method in Vedic astrology that assigns benefic points (bindus) to each house based on planetary positions",
        "types": {
            "bhinna_ashtakavarga": {
                "description": "Individual planet contributions",
                "planets": ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"],
                "standard_bindus": {
                    "Sun": 49, "Moon": 49, "Mars": 39, "Mercury": 54,
                    "Jupiter": 56, "Venus": 52, "Saturn": 39
                }
            },
            "sarvashtakavarga": {
                "description": "Combined scores from all planets",
                "total_bindus": "Typically around 330-340 for average chart",
                "interpretation": {
                    "excellent": "35+ bindus per house",
                    "very_good": "30-34 bindus per house",
                    "good": "25-29 bindus per house",
                    "moderate": "20-24 bindus per house",
                    "challenging": "Below 20 bindus per house"
                }
            }
        },
        "applications": [
            "Timing events and activities",
            "Understanding house strength",
            "Transit predictions",
            "Identifying favorable periods",
            "Event planning and muhurta",
            "Life pattern analysis"
        ],
        "calculation_method": {
            "step_1": "Each planet contributes points to specific houses",
            "step_2": "Points are based on traditional benefic position rules",
            "step_3": "Bhinna (individual) scores calculated for each planet",
            "step_4": "Sarva (combined) scores totaled for each house",
            "step_5": "Scores interpreted for strength and timing"
        },
        "usage_tips": [
            "Use Sarvashtakavarga for general predictions",
            "Check Bhinna Ashtakavarga for planet-specific matters",
            "Combine with dasha periods for accurate timing",
            "Higher scores indicate better support and outcomes",
            "Transit through high-scoring houses brings better results",
            "Low scores suggest need for extra effort or caution"
        ]
    }
