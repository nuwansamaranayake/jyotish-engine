"""
Transit Analysis API Endpoints

Endpoints for calculating current transits, future transit predictions,
and analyzing transit-natal aspects.
"""

import logging
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import ValidationError

from src.models.transit import (
    TransitRequest,
    FutureTransitRequest,
    CurrentTransitsResponse,
    FutureTransitsResponse,
    TransitErrorResponse,
    TransitPlanetPosition,
    TransitAspect,
    TransitHouseAnalysis,
    SignChangeEvent,
    AspectEvent,
    RetrogradePeriod
)
from src.vedic.transits import TransitCalculator
from src.vedic.dynamic_transits import DynamicTransitCalculator, Granularity
from src.vedic.transits_extended import ExtendedTransitCalculator, TransitAnalyzer
from src.core.chart import Chart
from src.config.settings import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/transits", tags=["Transits"])


def _create_chart(birth_data):
    """Create Chart object from BirthDataRequest."""
    from src.models.transit import BirthDataRequest
    
    # Parse birth datetime
    birth_dt_str = birth_data.birth_datetime.replace('Z', '').replace('+00:00', '')
    if 'T' in birth_dt_str:
        birth_dt = datetime.fromisoformat(birth_dt_str)
    else:
        birth_dt = datetime.strptime(birth_dt_str, '%Y-%m-%d %H:%M:%S')
    
    # Make sure datetime is naive
    if birth_dt.tzinfo is not None:
        birth_dt = birth_dt.replace(tzinfo=None)
    
    return Chart(
        birth_datetime=birth_dt,
        latitude=birth_data.latitude,
        longitude=birth_data.longitude,
        timezone=birth_data.timezone,
        location_name=birth_data.location_name,
        ayanamsa_type=birth_data.ayanamsa_type or 'LAHIRI',
        house_system=birth_data.house_system or 'W',
        name=birth_data.name
    )


@router.post(
    "/current-from-chart",
    response_model=CurrentTransitsResponse,
    summary="Calculate Transits Using Pre-Calculated Natal Chart",
    description="""
    Calculate transits using a pre-calculated natal chart (bypasses birth_data timezone parsing).
    
    **This endpoint is optimized for cached workflows** where natal charts are already calculated.
    Pass natal planetary positions directly to avoid re-calculating the birth chart.
    
    **Key Advantages:**
    - No timezone conversion needed (natal positions already calculated)
    - Faster (skips natal chart calculation)
    - Works with any timezone format in cached charts
    
    **Use Cases:**
    - Transit calculations for cached natal charts
    - Event timing analysis in validation pipelines
    - Bulk transit processing
    """
)
async def calculate_transits_from_chart(request: dict):
    """
    Calculate transits using pre-calculated natal chart data.
    
    Parameters:
    - natal_chart_data: Pre-calculated chart with planetary_positions and houses
    - transit_date: YYYY-MM-DD (defaults to current date)
    - transit_time: Optional HH:MM (defaults to 12:00)
    
    Returns:
    - Planetary positions at transit date
    - Active aspects to natal planets
    - House transit analysis
    """
    try:
        # Extract natal data (already calculated, no timezone parsing needed)
        natal_chart_data = request.get("natal_chart_data")
        if not natal_chart_data:
            raise HTTPException(
                status_code=400,
                detail="natal_chart_data is required"
            )
        
        # Parse transit date and time
        transit_date_str = request.get("transit_date")
        if transit_date_str:
            transit_time = request.get("transit_time", "12:00") or "12:00"
            transit_datetime = datetime.strptime(f"{transit_date_str} {transit_time}", "%Y-%m-%d %H:%M")
        else:
            transit_datetime = datetime.utcnow()
        
        transit_time = transit_datetime.strftime("%H:%M")
        
        # Initialize transit calculator
        transit_calc = TransitCalculator(ephemeris_path=settings.ephemeris_path)
        
        # Extract natal positions from pre-calculated chart
        natal_positions = {
            planet_name: planet_data['longitude']
            for planet_name, planet_data in natal_chart_data.get('planetary_positions', {}).items()
        }
        
        if not natal_positions:
            raise HTTPException(
                status_code=400,
                detail="natal_chart_data missing planetary_positions"
            )
        
        # Use natal house cusps for transit house analysis
        natal_house_cusps = natal_chart_data.get('houses', {}).get('cusps', [])
        if not natal_house_cusps:
            raise HTTPException(
                status_code=400,
                detail="natal_chart_data missing houses.cusps"
            )
        
        # Calculate current transits (no Chart object needed - just date arithmetic)
        transit_data = transit_calc.calculate_current_transits(
            natal_positions=natal_positions,
            natal_houses=natal_house_cusps,
            current_date=transit_datetime
        )
        
        # Convert to response format
        planetary_positions = _convert_planet_positions(
            transit_data['current_positions'],
            transit_data['transit_houses'],
            transit_datetime
        )
        
        aspects_to_natal = _convert_aspects(transit_data['aspects'])
        house_transits = _convert_house_transits(transit_data['transit_houses'])
        overall_energy = _assess_overall_energy(transit_data['aspects'])
        key_themes = _extract_key_themes(transit_data['interpretations'])
        recommendations = _generate_recommendations(transit_data['interpretations'])
        
        response = CurrentTransitsResponse(
            analysis_date=transit_datetime.strftime("%Y-%m-%d"),
            analysis_time=transit_time,
            transit_location={"note": "Transit calculations use natal chart reference"},
            planetary_positions=planetary_positions,
            aspects_to_natal=aspects_to_natal,
            house_transits=house_transits,
            overall_energy=overall_energy,
            key_themes=key_themes,
            recommendations=recommendations
        )
        
        # Add metadata
        response_dict = response.model_dump()
        response_dict['metadata'] = {
            "api_version": "1.0.0",
            'transit_datetime': transit_datetime.isoformat(),
            'module': 'transits',
            'method': 'from_cached_chart'
        }
        
        return response_dict
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error calculating transits from chart: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to calculate transits: {str(e)}"
        )


@router.post(
    "/current",
    response_model=CurrentTransitsResponse,
    summary="Calculate Transits for Any Date/Time/Location",
    description="""
    Analyze planetary transits for any specific date, time, and location.
    
    **Key Features:**
    - Calculate transits for ANY date (past, present, or future)
    - Specify transit location (important for Moon due to fast movement)
    - Defaults to current date/time and birth location if not specified
    - Shows aspects to natal planets and house transits
    
    **Use Cases:**
    - Current transits: Omit transit_date (uses now)
    - Past transits: Provide historical date (e.g., "2020-01-15")
    - Future transits: Provide future date (e.g., "2027-06-30")
    - Different location: Provide transit_latitude/longitude (e.g., travel charts)
    
    **Location Importance:**
    Moon moves ~13°/day, so location matters significantly for accurate house positions.
    """
)
async def calculate_current_transits(request: TransitRequest):
    """
    Calculate transits for any date, time, and location.
    
    Parameters:
    - birth_data: Complete natal chart information
    - transit_date: Optional YYYY-MM-DD (defaults to current date)
    - transit_time: Optional HH:MM (defaults to 12:00)
    - transit_latitude/longitude/timezone: Optional location (defaults to birth location)
    
    Returns:
    - Planetary positions at transit location
    - Active aspects to natal planets
    - House transit analysis from natal ascendant
    - Overall energy assessment
    - Key themes and recommendations
    """
    try:
        # Determine input method
        # Always use birth_data (v1.0)
        chart = _create_chart(request.birth_data)
        natal_chart_data = chart.calculate()
        
        # Parse transit date and time - default to current date/time
        transit_datetime = datetime.utcnow()
        if hasattr(request, 'transit_date') and request.transit_date:
            transit_time = getattr(request, 'transit_time', '12:00') or "12:00"
            transit_datetime = datetime.strptime(f"{request.transit_date} {transit_time}", "%Y-%m-%d %H:%M")
        else:
            transit_datetime = datetime.utcnow()
        
        transit_time = transit_datetime.strftime("%H:%M")
        
        # Determine transit location - default to birth location
        transit_latitude = getattr(request, 'transit_latitude', None) or request.birth_data.latitude
        transit_longitude = getattr(request, 'transit_longitude', None) or request.birth_data.longitude
        transit_timezone = getattr(request, 'transit_timezone', None) or request.birth_data.timezone
        
        # Create transit chart at transit location (for accurate house positions)
        # This is important for fast-moving Moon which can change houses based on location
        transit_chart = Chart(
            birth_datetime=transit_datetime,
            latitude=transit_latitude,
            longitude=transit_longitude,
            timezone=transit_timezone,
            location_name="Transit Location",
            ayanamsa_type=request.birth_data.ayanamsa_type or 'LAHIRI',
            house_system=request.birth_data.house_system or 'W',
            name="Transit Chart"
        )
        transit_chart_data = transit_chart.calculate()
        
        # Initialize transit calculator
        transit_calc = TransitCalculator(ephemeris_path=settings.ephemeris_path)
        
        # Extract natal positions
        natal_positions = {
            planet_name: planet_data['longitude']
            for planet_name, planet_data in natal_chart_data['planetary_positions'].items()
        }
        
        # Use natal house cusps for transit house analysis (transits relative to natal ascendant)
        natal_house_cusps = natal_chart_data['houses']['cusps']
        
        # Calculate current transits
        transit_data = transit_calc.calculate_current_transits(
            natal_positions=natal_positions,
            natal_houses=natal_house_cusps,
            current_date=transit_datetime
        )
        
        # Convert to response format
        planetary_positions = _convert_planet_positions(
            transit_data['current_positions'],
            transit_data['transit_houses'],
            transit_datetime
        )
        
        aspects_to_natal = _convert_aspects(transit_data['aspects'])
        
        house_transits = _convert_house_transits(transit_data['transit_houses'])
        
        overall_energy = _assess_overall_energy(transit_data['aspects'])
        
        key_themes = _extract_key_themes(transit_data['interpretations'])
        
        recommendations = _generate_recommendations(transit_data['interpretations'])
        
        # Prepare transit location info
        transit_location_info = {
            'latitude': transit_latitude,
            'longitude': transit_longitude,
            'timezone': transit_timezone,
            'is_birth_location': transit_latitude == request.birth_data.latitude and 
                                transit_longitude == request.birth_data.longitude
        }
        
        response = CurrentTransitsResponse(
            analysis_date=transit_datetime.strftime("%Y-%m-%d"),
            analysis_time=transit_time,
            transit_location=transit_location_info,
            planetary_positions=planetary_positions,
            aspects_to_natal=aspects_to_natal,
            house_transits=house_transits,
            overall_energy=overall_energy,
            key_themes=key_themes,
            recommendations=recommendations
        )
        
        # Add metadata
        response_dict = response.model_dump()
        response_dict['metadata'] = {
            "api_version": "1.0.0",
            'transit_datetime': transit_datetime.isoformat(),
            'module': 'transits'
        }
        
        return response_dict
        
    except ValidationError as e:
        logger.error(f"Validation error in current transits: {e}")
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Error calculating current transits: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to calculate transits: {str(e)}"
        )


@router.post(
    "/calculate",
    summary="Calculate Dynamic Transits",
    description="Flexible transit calculation with custom date ranges, planet/house filters, and variable granularity"
)
async def calculate_dynamic_transits(
    from_date: str = Query(..., description="Start date (YYYY-MM-DD)"),
    to_date: str = Query(..., description="End date (YYYY-MM-DD)"),
    birth_date: str = Query(..., description="Birth date (YYYY-MM-DD)"),
    birth_time: str = Query(..., description="Birth time (HH:MM)"),
    birth_lat: float = Query(..., description="Birth latitude"),
    birth_lon: float = Query(..., description="Birth longitude"),
    planets: Optional[str] = Query(None, description="Comma-separated planet names (e.g., Saturn,Jupiter,Rahu)"),
    houses: Optional[str] = Query(None, description="Comma-separated house numbers (e.g., 6,10,11)"),
    granularity: str = Query("daily", description="Calculation granularity: hourly, daily, weekly, monthly"),
    ayanamsa: str = Query("Lahiri", description="Ayanamsa system"),
    include_aspects: bool = Query(True, description="Include aspect calculations"),
    include_nakshatras: bool = Query(False, description="Include nakshatra information")
):
    """
    Calculate transits dynamically for any date range with flexible filtering.
    
    This endpoint provides AI-optimized transit data with:
    - Arbitrary date range queries
    - Selective planet and house filtering
    - Multiple granularity levels (hourly to monthly)
    - Aspect detection and strength rating
    - Sign change event detection
    - Comprehensive metadata
    
    Perfect for:
    - AI agents analyzing specific time periods
    - Custom transit reports
    - Focused house/planet analysis
    - Variable resolution queries
    """
    try:
        logger.info(f"Dynamic transit calculation: {from_date} to {to_date}")
        
        # Parse dates
        from_datetime = datetime.strptime(from_date, "%Y-%m-%d")
        to_datetime = datetime.strptime(to_date, "%Y-%m-%d")
        birth_datetime = datetime.strptime(f"{birth_date} {birth_time}", "%Y-%m-%d %H:%M")
        
        # Validate date range
        if to_datetime <= from_datetime:
            raise HTTPException(
                status_code=400,
                detail="to_date must be after from_date"
            )
        
        days_range = (to_datetime - from_datetime).days
        if days_range > 1095:  # 3 years max
            raise HTTPException(
                status_code=400,
                detail="Date range cannot exceed 3 years (1095 days)"
            )
        
        # Parse optional filters
        planet_list = None
        if planets:
            planet_list = [p.strip() for p in planets.split(',')]
            # Validate planet names
            valid_planets = list(DynamicTransitCalculator.PLANETS.keys())
            for planet in planet_list:
                if planet not in valid_planets:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Invalid planet name: {planet}. Valid names: {', '.join(valid_planets)}"
                    )
        
        house_list = None
        if houses:
            try:
                house_list = [int(h.strip()) for h in houses.split(',')]
                for house in house_list:
                    if house < 1 or house > 12:
                        raise ValueError(f"Invalid house number: {house}")
            except ValueError as e:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid house specification: {str(e)}"
                )
        
        # Validate granularity
        try:
            gran = Granularity(granularity.lower())
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid granularity: {granularity}. Valid values: hourly, daily, weekly, monthly"
            )
        
        # Calculate natal chart
        natal_chart = Chart(
            birth_datetime=birth_datetime,
            latitude=birth_lat,
            longitude=birth_lon,
            timezone="UTC",
            location_name="",
            ayanamsa_type=ayanamsa.upper(),
            house_system="W"
        )
        natal_chart_data = natal_chart.calculate()
        
        # Extract natal positions and houses
        natal_positions = {
            planet_name: planet_data['longitude']
            for planet_name, planet_data in natal_chart_data['planetary_positions'].items()
        }
        natal_house_cusps = natal_chart_data['houses']['cusps']
        
        # Initialize dynamic transit calculator
        dynamic_calc = DynamicTransitCalculator(
            ephemeris_path=settings.ephemeris_path,
            ayanamsa=ayanamsa
        )
        
        # Calculate dynamic transits
        result = dynamic_calc.calculate_transits(
            from_date=from_datetime,
            to_date=to_datetime,
            natal_positions=natal_positions,
            natal_houses=natal_house_cusps,
            planets=planet_list,
            houses=house_list,
            granularity=gran,
            include_aspects=include_aspects,
            include_nakshatras=include_nakshatras
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in dynamic transit calculation: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to calculate dynamic transits: {str(e)}"
        )


@router.post(
    "/future",
    response_model=FutureTransitsResponse,
    summary="Forecast Future Transits",
    description="Predict significant future transits for a specified time period"
)
async def forecast_future_transits(request: FutureTransitRequest):
    """
    Forecast significant future transits.
    
    Returns:
    - Sign changes for tracked planets
    - Major aspect formations
    - Retrograde periods
    - Most significant dates
    - Monthly themes
    """
    try:
        logger.info(f"Forecasting future transits from {request.start_date} to {request.end_date}")
        
        # Validate date range
        start_date = datetime.strptime(request.start_date, "%Y-%m-%d")
        end_date = datetime.strptime(request.end_date, "%Y-%m-%d")
        
        if end_date <= start_date:
            raise HTTPException(
                status_code=400,
                detail="End date must be after start date"
            )
        
        days_ahead = (end_date - start_date).days
        if days_ahead > 730:  # 2 years max
            raise HTTPException(
                status_code=400,
                detail="Forecast period cannot exceed 2 years (730 days)"
            )
        
        # Initialize transit calculator
        transit_calc = TransitCalculator(ephemeris_path=settings.ephemeris_path)
        
        # Parse birth date and time
        birth_datetime = datetime.strptime(f"{request.birth_date} {request.birth_time}", "%Y-%m-%d %H:%M")
        
        # Calculate natal chart using Chart class
        natal_chart = Chart(
            birth_datetime=birth_datetime,
            latitude=request.birth_lat,
            longitude=request.birth_lon,
            timezone="UTC",  # Assume UTC for now
            location_name="",
            ayanamsa_type=request.ayanamsha.upper(),
            house_system="W"
        )
        natal_chart_data = natal_chart.calculate()
        
        # Extract natal positions
        natal_positions = {
            planet_name: planet_data['longitude']
            for planet_name, planet_data in natal_chart_data['planetary_positions'].items()
        }
        
        natal_house_cusps = natal_chart_data['houses']['cusps']
        
        # Calculate future transits
        future_events = transit_calc.calculate_future_transits(
            natal_positions=natal_positions,
            natal_houses=natal_house_cusps,
            start_date=start_date,
            days_ahead=days_ahead
        )
        
        # Process and categorize events
        sign_changes = _extract_sign_changes(future_events)
        major_aspects = _extract_major_aspects(future_events, start_date, end_date)
        retrograde_periods = _extract_retrograde_periods(start_date, end_date)
        significant_dates = _identify_significant_dates(future_events)
        monthly_themes = _generate_monthly_themes(future_events, start_date, end_date)
        
        return FutureTransitsResponse(
            forecast_period={
                "start": request.start_date,
                "end": request.end_date
            },
            sign_changes=sign_changes,
            major_aspects=major_aspects,
            retrograde_periods=retrograde_periods,
            most_significant_dates=significant_dates,
            monthly_themes=monthly_themes
        )
        
    except ValidationError as e:
        logger.error(f"Validation error in future transits: {e}")
        raise HTTPException(status_code=422, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error forecasting future transits: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to forecast transits: {str(e)}"
        )


# Helper functions

def _convert_planet_positions(
    positions: dict,
    transit_houses: dict,
    transit_date: datetime
) -> list[TransitPlanetPosition]:
    """Convert planet positions to response format."""
    result = []
    
    for planet, longitude in positions.items():
        sign_num = int(longitude / 30)
        degrees_in_sign = longitude % 30
        
        sign_names = [
            'Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
            'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
        ]
        
        # Calculate nakshatra
        nakshatra_num = int(longitude / 13.333333)
        nakshatra_names = [
            'Ashwini', 'Bharani', 'Krittika', 'Rohini', 'Mrigashira', 'Ardra',
            'Punarvasu', 'Pushya', 'Ashlesha', 'Magha', 'Purva Phalguni', 'Uttara Phalguni',
            'Hasta', 'Chitra', 'Swati', 'Vishakha', 'Anuradha', 'Jyeshtha',
            'Mula', 'Purva Ashadha', 'Uttara Ashadha', 'Shravana', 'Dhanishta', 'Shatabhisha',
            'Purva Bhadrapada', 'Uttara Bhadrapada', 'Revati'
        ]
        
        nakshatra = nakshatra_names[nakshatra_num % 27]
        pada = int((longitude % 13.333333) / 3.333333) + 1
        
        result.append(TransitPlanetPosition(
            planet=planet,
            longitude=round(longitude, 4),
            sign=sign_names[sign_num],
            degrees_in_sign=round(degrees_in_sign, 4),
            nakshatra=nakshatra,
            pada=pada,
            house_from_natal_ascendant=transit_houses.get(planet, 1),
            is_retrograde=False,  # TODO: Add retrograde detection
            speed=1.0  # TODO: Calculate actual speed
        ))
    
    return result


def _convert_aspects(aspects: list) -> list[TransitAspect]:
    """Convert aspects to response format."""
    result = []
    
    for aspect in aspects[:20]:  # Limit to top 20
        result.append(TransitAspect(
            transiting_planet=aspect['transiting_planet'],
            natal_planet=aspect['natal_planet'],
            aspect_type=aspect['aspect_type'],
            aspect_degree={'conjunction': 0, 'sextile': 60, 'square': 90, 'trine': 120, 'opposition': 180}.get(aspect['aspect_type'], 0),
            orb=aspect['orb'],
            is_applying=aspect['is_applying'],
            strength=aspect['strength'],
            effect='positive' if aspect['aspect_type'] in ['trine', 'sextile'] else 
                   'challenging' if aspect['aspect_type'] in ['square', 'opposition'] else 'neutral',
            interpretation=aspect['interpretation']
        ))
    
    return result


def _convert_house_transits(transit_houses: dict) -> list[TransitHouseAnalysis]:
    """Convert house transits to response format."""
    result = []
    
    house_meanings = {
        1: "Self, personality, physical body, new beginnings",
        2: "Finances, possessions, values, speech",
        3: "Communication, siblings, short travels, courage",
        4: "Home, mother, emotional foundation, property",
        5: "Creativity, children, romance, speculation",
        6: "Health, service, enemies, daily routines",
        7: "Partnerships, marriage, business relations",
        8: "Transformation, occult, inheritance, longevity",
        9: "Higher learning, spirituality, long travels, dharma",
        10: "Career, reputation, authority, public status",
        11: "Gains, friendships, aspirations, social networks",
        12: "Spirituality, losses, foreign lands, isolation"
    }
    
    for planet, house in transit_houses.items():
        result.append(TransitHouseAnalysis(
            planet=planet,
            house=house,
            house_meaning=house_meanings.get(house, "Unknown"),
            effect=f"{planet}'s energy activates themes of this house",
            duration="Varies by planet speed",
            advice=f"Focus on {house_meanings.get(house, 'this').split(',')[0].lower()} matters"
        ))
    
    return result


def _assess_overall_energy(aspects: list) -> str:
    """Assess overall transit energy."""
    if not aspects:
        return "balanced"
    
    positive_count = sum(1 for a in aspects if a['aspect_type'] in ['trine', 'sextile'])
    challenging_count = sum(1 for a in aspects if a['aspect_type'] in ['square', 'opposition'])
    
    if positive_count > challenging_count * 1.5:
        return "positive"
    elif challenging_count > positive_count * 1.5:
        return "challenging"
    else:
        return "balanced"


def _extract_key_themes(interpretations: list) -> list[str]:
    """Extract key themes from interpretations."""
    if not interpretations:
        return ["Regular daily energies", "Focus on routine activities"]
    
    themes = []
    for interp in interpretations[:5]:
        if 'description' in interp:
            themes.append(interp['description'])
    
    return themes or ["Regular daily energies"]


def _generate_recommendations(interpretations: list) -> list[str]:
    """Generate practical recommendations."""
    if not interpretations:
        return ["Maintain regular routines", "Stay grounded and present"]
    
    recommendations = []
    for interp in interpretations[:5]:
        if 'advice' in interp:
            recommendations.append(interp['advice'])
    
    return recommendations or ["Maintain awareness of current energies"]


def _extract_sign_changes(events: list) -> list[SignChangeEvent]:
    """Extract sign change events."""
    sign_changes = []
    
    for event in events:
        if event.get('event_type') == 'sign_change':
            # Parse the description to extract details
            desc = event.get('description', '')
            parts = desc.split(' ')
            if len(parts) >= 3:
                planet = parts[0]
                to_sign = parts[-1]
                
                sign_changes.append(SignChangeEvent(
                    planet=planet,
                    from_sign="Previous sign",  # TODO: Track previous sign
                    to_sign=to_sign,
                    change_date=event.get('date'),
                    significance=event.get('interpretation', '')
                ))
    
    return sign_changes


def _extract_major_aspects(events: list, start_date: datetime, end_date: datetime) -> list[AspectEvent]:
    """Extract major aspect events."""
    aspect_events = []
    
    for event in events:
        if event.get('event_type') == 'aspect' and event.get('significance') in ['high', 'very_high']:
            aspect_events.append(AspectEvent(
                transiting_planet=event.get('description', '').split()[0],
                natal_planet=event.get('description', '').split()[-1] if 'natal' in event.get('description', '') else 'Unknown',
                aspect_type=event.get('description', '').split()[1] if len(event.get('description', '').split()) > 1 else 'conjunction',
                exact_date=event.get('date'),
                effect_period_start=(datetime.fromisoformat(event.get('date')) - timedelta(days=7)).isoformat(),
                effect_period_end=(datetime.fromisoformat(event.get('date')) + timedelta(days=7)).isoformat(),
                significance=event.get('interpretation', ''),
                advice="Work consciously with this energy for best results"
            ))
    
    return aspect_events[:15]  # Limit to top 15


def _extract_retrograde_periods(start_date: datetime, end_date: datetime) -> list[RetrogradePeriod]:
    """Extract retrograde periods (placeholder - requires ephemeris calculation)."""
    # TODO: Calculate actual retrograde periods from ephemeris
    return []


def _identify_significant_dates(events: list) -> list[dict]:
    """Identify most significant dates."""
    significant = []
    
    # Group by date and significance
    date_events = {}
    for event in events:
        date = event.get('date')
        sig = event.get('significance', 'low')
        
        if date and sig in ['high', 'very_high']:
            if date not in date_events:
                date_events[date] = []
            date_events[date].append(event)
    
    # Get top 10 dates
    sorted_dates = sorted(
        date_events.items(),
        key=lambda x: len(x[1]),
        reverse=True
    )[:10]
    
    for date, date_events_list in sorted_dates:
        descriptions = [e.get('description', '') for e in date_events_list]
        significant.append({
            "date": date,
            "significance": "; ".join(descriptions[:3])  # Top 3 events
        })
    
    return significant


def _generate_monthly_themes(events: list, start_date: datetime, end_date: datetime) -> dict:
    """Generate monthly themes."""
    monthly = {}
    
    current_month = start_date.replace(day=1)
    while current_month <= end_date:
        month_key = current_month.strftime("%Y-%m")
        month_start = current_month
        month_end = (current_month + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        
        # Find events in this month
        month_events = [
            e for e in events
            if month_start <= datetime.fromisoformat(e.get('date', '2000-01-01')) <= month_end
        ]
        
        # Extract themes
        themes = []
        for event in month_events[:5]:
            if 'interpretation' in event:
                themes.append(event['interpretation'])
        
        if not themes:
            themes = ["Regular monthly activities"]
        
        monthly[month_key] = themes
        
        # Move to next month
        current_month = (current_month + timedelta(days=32)).replace(day=1)
    
    return monthly


@router.get(
    "/extended",
    summary="Calculate Extended Transit Windows",
    description="Calculate extended transit windows (±540 days) for Jupiter, Saturn, Rahu, and Ketu"
)
async def get_extended_transits(
    reference_date: str = Query(..., description="Reference date YYYY-MM-DD"),
    days_before: int = Query(540, description="Days to look back (default 540 = ~18 months)"),
    days_after: int = Query(540, description="Days to look forward (default 540 = ~18 months)"),
    sampling_days: int = Query(7, description="Sampling frequency in days (default 7 = weekly)"),
    ayanamsa: str = Query("LAHIRI", description="Ayanamsa type: LAHIRI, RAMAN, KRISHNAMURTI, YUKTESHWAR")
):
    """
    Get extended transit window for major planets (Jupiter, Saturn, Rahu, Ketu).
    
    This endpoint provides comprehensive transit analysis over a ±540 day window:
    - Weekly snapshots of planetary positions
    - Sign change detection and timing
    - Retrograde period identification
    - Station points (retrograde/direct)
    - Exaltation/debilitation detection
    - Significance ratings for all events
    
    Perfect for:
    - Long-term prediction timing
    - Major life event planning
    - Understanding slow-moving planet influences
    - AI agents analyzing extended patterns
    
    Returns:
    - Complete timeline with ~154 snapshots (3-year window)
    - Special events (sign changes, stations)
    - Retrograde periods with durations
    - Significant transits at reference date
    """
    try:
        logger.info(f"Extended transits request for {reference_date}")
        
        # Parse reference date
        try:
            ref_date = datetime.strptime(reference_date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Invalid date format. Use YYYY-MM-DD"
            )
        
        # Validate parameters
        if days_before < 0 or days_before > 1095:
            raise HTTPException(
                status_code=400,
                detail="days_before must be between 0 and 1095 (3 years)"
            )
        
        if days_after < 0 or days_after > 1095:
            raise HTTPException(
                status_code=400,
                detail="days_after must be between 0 and 1095 (3 years)"
            )
        
        if sampling_days < 1 or sampling_days > 30:
            raise HTTPException(
                status_code=400,
                detail="sampling_days must be between 1 and 30"
            )
        
        # Validate ayanamsa
        valid_ayanamsas = ["LAHIRI", "RAMAN", "KRISHNAMURTI", "YUKTESHWAR"]
        if ayanamsa.upper() not in valid_ayanamsas:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid ayanamsa. Valid values: {', '.join(valid_ayanamsas)}"
            )
        
        # Initialize extended transit calculator
        extended_calc = ExtendedTransitCalculator(
            ephemeris_path=settings.ephemeris_path
        )
        
        # Calculate extended transits
        result = extended_calc.calculate_extended_transits(
            reference_date=ref_date,
            days_before=days_before,
            days_after=days_after,
            sampling_days=sampling_days,
            ayanamsa_type=ayanamsa.upper()
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in extended transit calculation: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to calculate extended transits: {str(e)}"
        )


@router.get(
    "/extended/{chart_id}",
    summary="Get Extended Transits for Stored Chart",
    description="Get extended transits using a stored chart's birth date as reference"
)
async def get_extended_transits_for_chart(
    chart_id: str,
    days_before: int = Query(540, description="Days to look back"),
    days_after: int = Query(540, description="Days to look forward"),
    sampling_days: int = Query(7, description="Sampling frequency in days")
):
    """
    Get extended transits for an existing chart.
    
    Uses the birth date from the stored chart as reference.
    This is useful for analyzing transits relative to a birth chart.
    
    Note: Chart database integration not yet implemented.
    """
    try:
        # TODO: Fetch chart from database
        # birth_date = fetch_chart_birth_date(chart_id)
        
        raise HTTPException(
            status_code=501,
            detail="Chart-based transit calculation not yet implemented. Use /extended endpoint with reference_date instead."
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching chart transits: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/major-transits",
    summary="Analyze Major Transits for Birth Chart",
    description="Get simplified major transit analysis for a birth chart"
)
async def analyze_major_transits(
    birth_date: str = Query(..., description="Birth date YYYY-MM-DD"),
    analysis_date: Optional[str] = Query(None, description="Analysis date YYYY-MM-DD (default: today)")
):
    """
    Get major transit analysis for a birth chart.
    
    This is a simplified high-level analysis that returns:
    - Top 10 upcoming significant events
    - Currently retrograde planets
    - Current significant transits (exaltations, debilitations)
    
    Perfect for quick transit overviews and dashboard displays.
    """
    try:
        # Parse dates
        try:
            b_date = datetime.strptime(birth_date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Invalid birth_date format. Use YYYY-MM-DD"
            )
        
        if analysis_date:
            try:
                a_date = datetime.strptime(analysis_date, "%Y-%m-%d")
            except ValueError:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid analysis_date format. Use YYYY-MM-DD"
                )
        else:
            a_date = datetime.now()
        
        # Initialize transit analyzer
        analyzer = TransitAnalyzer(
            ephemeris_path=settings.ephemeris_path
        )
        
        # Get major transits
        result = analyzer.get_major_transits(
            birth_date=b_date,
            analysis_date=a_date
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in major transit analysis: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to analyze major transits: {str(e)}"
        )
