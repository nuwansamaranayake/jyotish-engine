"""
Primary Block Builder Service

This module contains helper methods for building the Primary block
and processing charts with the new AI disambiguation structure.
"""

from typing import List, Dict, Optional
from src.models.comprehensive_chart import (
    Primary, AscendantData, PlanetDataPrimary, ChartStrengthSummary,
    Chart, PlanetInChart
)
from src.utils.chart_metadata import get_chart_metadata


# Sign lordship mapping
SIGN_LORDS = {
    "Aries": "Mars",
    "Taurus": "Venus",
    "Gemini": "Mercury",
    "Cancer": "Moon",
    "Leo": "Sun",
    "Virgo": "Mercury",
    "Libra": "Venus",
    "Scorpio": "Mars",
    "Sagittarius": "Jupiter",
    "Capricorn": "Saturn",
    "Aquarius": "Saturn",
    "Pisces": "Jupiter"
}

# Nakshatra lordship mapping
NAKSHATRA_LORDS = {
    "Ashwini": "Ketu",
    "Bharani": "Venus",
    "Krittika": "Sun",
    "Rohini": "Moon",
    "Mrigashira": "Mars",
    "Ardra": "Rahu",
    "Punarvasu": "Jupiter",
    "Pushya": "Saturn",
    "Ashlesha": "Mercury",
    "Magha": "Ketu",
    "Purva Phalguni": "Venus",
    "Uttara Phalguni": "Sun",
    "Hasta": "Moon",
    "Chitra": "Mars",
    "Swati": "Rahu",
    "Vishakha": "Jupiter",
    "Anuradha": "Saturn",
    "Jyeshtha": "Mercury",
    "Mula": "Ketu",
    "Purva Ashadha": "Venus",
    "Uttara Ashadha": "Sun",
    "Shravana": "Moon",
    "Dhanishta": "Mars",
    "Shatabhisha": "Rahu",
    "Purva Bhadrapada": "Jupiter",
    "Uttara Bhadrapada": "Saturn",
    "Revati": "Mercury"
}


def get_sign_lord(sign_name: str) -> str:
    """Get the ruling planet of a zodiac sign."""
    return SIGN_LORDS.get(sign_name, "Unknown")


def get_nakshatra_lord(nakshatra_name: str) -> str:
    """Get the ruling planet of a nakshatra."""
    return NAKSHATRA_LORDS.get(nakshatra_name, "Unknown")


def get_atmakaraka(planets: List[PlanetInChart]) -> str:
    """
    Get the Atmakaraka planet (planet with highest degree).
    
    Args:
        planets: List of planets in the chart
        
    Returns:
        Name of the Atmakaraka planet
    """
    # Exclude Rahu and Ketu from Atmakaraka calculation
    valid_planets = [p for p in planets if p.name not in ["Rahu", "Ketu", "Ascendant"]]
    
    if not valid_planets:
        return "Unknown"
    
    # Find planet with highest degree in sign
    atmakaraka = max(valid_planets, key=lambda p: p.longitude_in_rashi)
    
    return atmakaraka.name


def build_ascendant_data(planet_data: Dict) -> AscendantData:
    """
    Build AscendantData object from planet dictionary.
    
    Args:
        planet_data: Dictionary containing planet/ascendant data
        
    Returns:
        AscendantData object
    """
    return AscendantData(
        sign=planet_data.get('sign_name', planet_data.get('sign', 'Unknown')),
        sign_num=planet_data.get('sign_index', planet_data.get('sign_num', 1)),
        longitude=planet_data.get('longitude', 0.0),
        degree_in_sign=planet_data.get('longitude_in_rashi', planet_data.get('degree_in_sign', 0.0)),
        nakshatra=planet_data.get('nakshatra', {}).get('name') if isinstance(planet_data.get('nakshatra'), dict) else planet_data.get('nakshatra', 'Unknown'),
        nakshatra_pada=planet_data.get('nakshatra', {}).get('pada', 1) if isinstance(planet_data.get('nakshatra'), dict) else planet_data.get('nakshatra_pada', 1),
        nakshatra_lord=get_nakshatra_lord(
            planet_data.get('nakshatra', {}).get('name') if isinstance(planet_data.get('nakshatra'), dict) else planet_data.get('nakshatra', 'Unknown')
        ),
        house=planet_data.get('house', 1),
        _note=planet_data.get('_note')
    )


def build_planet_data_primary(planet_data: Dict) -> PlanetDataPrimary:
    """
    Build PlanetDataPrimary object from planet dictionary.
    
    Args:
        planet_data: Dictionary containing planet data
        
    Returns:
        PlanetDataPrimary object
    """
    nakshatra_name = planet_data.get('nakshatra', {}).get('name') if isinstance(planet_data.get('nakshatra'), dict) else planet_data.get('nakshatra', 'Unknown')
    
    return PlanetDataPrimary(
        sign=planet_data.get('sign_name', planet_data.get('sign', 'Unknown')),
        sign_num=planet_data.get('sign_index', planet_data.get('sign_num', 1)),
        longitude=planet_data.get('longitude', 0.0),
        degree_in_sign=planet_data.get('longitude_in_rashi', planet_data.get('degree_in_sign', 0.0)),
        nakshatra=nakshatra_name,
        nakshatra_pada=planet_data.get('nakshatra', {}).get('pada', 1) if isinstance(planet_data.get('nakshatra'), dict) else planet_data.get('nakshatra_pada', 1),
        nakshatra_lord=get_nakshatra_lord(nakshatra_name),
        house=planet_data.get('house', 1),
        retrograde=planet_data.get('is_retrograde', False),
        dignity=planet_data.get('dignity'),
        speed=planet_data.get('speed')
    )


def build_primary_block(d1_chart: Chart) -> Primary:
    """
    Build Primary block from D1 chart data.
    
    This extracts the canonical natal data that AI should use
    for all personality/identity questions.
    
    Args:
        d1_chart: D1 Lagna chart object
        
    Returns:
        Primary block with natal identity data
    """
    # Find Ascendant, Sun, Moon from D1 chart
    ascendant_planet = next((p for p in d1_chart.planets if p.name == "Ascendant"), None)
    sun_planet = next((p for p in d1_chart.planets if p.name == "Sun"), None)
    moon_planet = next((p for p in d1_chart.planets if p.name == "Moon"), None)
    
    if not ascendant_planet or not sun_planet or not moon_planet:
        raise ValueError("D1 chart missing required planets (Ascendant, Sun, or Moon)")
    
    # Extract ascendant lord (ruler of the rising sign)
    ascendant_lord = get_sign_lord(ascendant_planet.sign_name)
    
    # Find ascendant lord planet in chart to get its house
    ascendant_lord_planet = next((p for p in d1_chart.planets if p.name == ascendant_lord), None)
    ascendant_lord_house = ascendant_lord_planet.house if ascendant_lord_planet else 1
    
    # Calculate moon state (waxing if Moon longitude > Sun longitude)
    moon_state = "Waxing" if moon_planet.longitude > sun_planet.longitude else "Waning"
    
    # Get Atmakaraka (planet with highest degree)
    atmakaraka = get_atmakaraka(d1_chart.planets)
    
    # Build Primary object
    return Primary(
        natal_ascendant=AscendantData(
            sign=ascendant_planet.sign_name,
            sign_num=ascendant_planet.sign_index,
            longitude=ascendant_planet.longitude,
            degree_in_sign=ascendant_planet.longitude_in_rashi,
            nakshatra=ascendant_planet.nakshatra.name,
            nakshatra_pada=ascendant_planet.nakshatra.pada,
            nakshatra_lord=get_nakshatra_lord(ascendant_planet.nakshatra.name),
            house=1,
            _note="This is the NATAL rising sign for personality/identity readings"
        ),
        natal_moon=PlanetDataPrimary(
            sign=moon_planet.sign_name,
            sign_num=moon_planet.sign_index,
            longitude=moon_planet.longitude,
            degree_in_sign=moon_planet.longitude_in_rashi,
            nakshatra=moon_planet.nakshatra.name,
            nakshatra_pada=moon_planet.nakshatra.pada,
            nakshatra_lord=get_nakshatra_lord(moon_planet.nakshatra.name),
            house=moon_planet.house,
            retrograde=moon_planet.is_retrograde,
            dignity=moon_planet.dignity
        ),
        natal_sun=PlanetDataPrimary(
            sign=sun_planet.sign_name,
            sign_num=sun_planet.sign_index,
            longitude=sun_planet.longitude,
            degree_in_sign=sun_planet.longitude_in_rashi,
            nakshatra=sun_planet.nakshatra.name,
            nakshatra_pada=sun_planet.nakshatra.pada,
            nakshatra_lord=get_nakshatra_lord(sun_planet.nakshatra.name),
            house=sun_planet.house,
            retrograde=sun_planet.is_retrograde,
            dignity=sun_planet.dignity
        ),
        chart_strength_summary=ChartStrengthSummary(
            ascendant_lord=ascendant_lord,
            ascendant_lord_placement=f"{ascendant_lord_house}th house",
            moon_state=moon_state,
            atmakaraka=atmakaraka
        )
    )


def enhance_chart_with_metadata(chart: Chart, chart_type: str) -> Chart:
    """
    Add metadata fields to a chart object.
    
    Args:
        chart: Chart object to enhance
        chart_type: Type of chart (e.g., 'D1', 'D9', 'D10')
        
    Returns:
        Enhanced chart with metadata fields
    """
    metadata = get_chart_metadata(chart_type)
    
    if metadata:
        chart.role = metadata.get('role')
        chart.priority = metadata.get('priority')
        chart.use_for = metadata.get('use_for')
        chart._ai_guidance = metadata.get('_ai_guidance')
        chart._warning = metadata.get('_warning')
    
    return chart


def separate_ascendant_from_planets(chart: Chart) -> Chart:
    """
    Separate Ascendant from planets array into ascendant_data field.
    
    Args:
        chart: Chart object with Ascendant in planets array
        
    Returns:
        Chart with Ascendant separated
    """
    # Find Ascendant in planets list
    ascendant_planet = next((p for p in chart.planets if p.name == "Ascendant"), None)
    
    if ascendant_planet:
        # Build ascendant_data
        chart.ascendant_data = AscendantData(
            sign=ascendant_planet.sign_name,
            sign_num=ascendant_planet.sign_index,
            longitude=ascendant_planet.longitude,
            degree_in_sign=ascendant_planet.longitude_in_rashi,
            nakshatra=ascendant_planet.nakshatra.name,
            nakshatra_pada=ascendant_planet.nakshatra.pada,
            nakshatra_lord=get_nakshatra_lord(ascendant_planet.nakshatra.name),
            _note=f"Reference point for {chart.type} chart"
        )
        
        # Remove Ascendant from planets list
        chart.planets = [p for p in chart.planets if p.name != "Ascendant"]
    
    return chart
