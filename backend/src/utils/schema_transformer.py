"""
Schema transformation utilities for comprehensive chart API.
Handles backward compatibility and new field transformations.
"""

from typing import Dict, Any
from datetime import datetime, date
import re

# Sign name to index mapping (1-12)
SIGN_TO_INDEX = {
    "Aries": 1, "Taurus": 2, "Gemini": 3, "Cancer": 4,
    "Leo": 5, "Virgo": 6, "Libra": 7, "Scorpio": 8,
    "Sagittarius": 9, "Capricorn": 10, "Aquarius": 11, "Pisces": 12
}

# Nakshatra name to number mapping (1-27)
NAKSHATRA_TO_NUMBER = {
    "Ashwini": 1, "Bharani": 2, "Krittika": 3, "Rohini": 4,
    "Mrigashira": 5, "Ardra": 6, "Punarvasu": 7, "Pushya": 8,
    "Ashlesha": 9, "Magha": 10, "Purva Phalguni": 11, "Uttara Phalguni": 12,
    "Hasta": 13, "Chitra": 14, "Swati": 15, "Vishakha": 16,
    "Anuradha": 17, "Jyeshtha": 18, "Mula": 19, "Purva Ashadha": 20,
    "Uttara Ashadha": 21, "Shravana": 22, "Dhanishta": 23, "Shatabhisha": 24,
    "Purva Bhadrapada": 25, "Uttara Bhadrapada": 26, "Revati": 27
}


def get_sign_index(sign_name: str) -> int:
    """
    Convert sign name to index (1-12).
    
    Args:
        sign_name: Zodiac sign name (e.g., "Aries", "Leo")
        
    Returns:
        Sign index from 1 (Aries) to 12 (Pisces)
    """
    return SIGN_TO_INDEX.get(sign_name, 1)


def get_nakshatra_number(nakshatra_name: str) -> int:
    """
    Convert nakshatra name to number (1-27).
    
    Args:
        nakshatra_name: Nakshatra name (e.g., "Ashwini", "Bharani")
        
    Returns:
        Nakshatra number from 1 to 27
    """
    return NAKSHATRA_TO_NUMBER.get(nakshatra_name, 1)


def transform_planet_data(planet_data: dict, nakshatra_name: str = None, pada: int = None) -> dict:
    """
    Transform planet data to match new specification.
    
    Adds new fields while preserving deprecated ones for backward compatibility:
    - name (new primary field)
    - sign_name (new field)
    - sign_index (new field, 1-12)
    - nakshatra as structured object
    
    Args:
        planet_data: Dictionary containing planet information
        nakshatra_name: Nakshatra name string (if provided separately)
        pada: Pada value (if provided separately)
        
    Returns:
        Transformed dictionary with both new and deprecated fields
    """
    # Extract sign name from various possible sources
    sign_name = planet_data.get('sign', planet_data.get('rashi', {}).get('rashi_name', 'Aries'))
    if isinstance(sign_name, dict):
        sign_name = sign_name.get('rashi_name', 'Aries')
    
    # Extract nakshatra information
    nakshatra_info = planet_data.get('nakshatra', {})
    if isinstance(nakshatra_info, str):
        # If nakshatra is just a string, create proper structure
        nak_name = nakshatra_info
        nak_number = get_nakshatra_number(nak_name)
        nak_pada = planet_data.get('pada', pada or 1)
    elif isinstance(nakshatra_info, dict):
        # If nakshatra is already a dict
        nak_name = nakshatra_info.get('name', nakshatra_name or 'Ashwini')
        nak_number = nakshatra_info.get('number', get_nakshatra_number(nak_name))
        nak_pada = nakshatra_info.get('pada', planet_data.get('pada', pada or 1))
    else:
        # Fallback
        nak_name = nakshatra_name or 'Ashwini'
        nak_number = get_nakshatra_number(nak_name)
        nak_pada = pada or 1
    
    planet_name = planet_data.get('planet', planet_data.get('name', 'Unknown'))
    
    return {
        # New standard fields
        "name": planet_name,
        
        # Backward compatibility
        "planet": planet_name,
        
        "longitude": planet_data.get('longitude', 0.0),
        "longitude_in_rashi": planet_data.get('longitude_in_rashi', planet_data.get('longitude', 0.0) % 30),
        
        # Deprecated but keep
        "sign": sign_name,
        
        # New fields
        "sign_name": sign_name,
        "sign_index": get_sign_index(sign_name),
        
        "house": planet_data.get('house', 1),
        
        # Restructured nakshatra
        "nakshatra": {
            "number": nak_number,
            "name": nak_name,
            "pada": nak_pada
        },
        
        "is_retrograde": planet_data.get('is_retrograde', False),
        "dignity": planet_data.get('dignity', 'Natural')
    }


def normalize_dasha_dates(dasha_data: dict) -> dict:
    """
    Ensure all dasha dates are ISO 8601 format (YYYY-MM-DD).
    
    Recursively processes nested structures to normalize all date fields.
    
    Args:
        dasha_data: Dictionary containing dasha information
        
    Returns:
        Dictionary with normalized dates
    """
    if not isinstance(dasha_data, dict):
        return dasha_data
    
    result = {}
    for key, value in dasha_data.items():
        if key in ['start_date', 'end_date', 'as_of_date']:
            result[key] = to_iso_date(value)
        elif isinstance(value, dict):
            result[key] = normalize_dasha_dates(value)
        elif isinstance(value, list):
            result[key] = [normalize_dasha_dates(item) if isinstance(item, dict) else item for item in value]
        else:
            result[key] = value
    
    return result


def to_iso_date(date_value: Any) -> str:
    """
    Convert any date format to ISO 8601 YYYY-MM-DD.
    
    Args:
        date_value: Date in various formats (datetime, date, string)
        
    Returns:
        Date string in ISO 8601 format (YYYY-MM-DD)
    """
    if isinstance(date_value, datetime):
        return date_value.strftime('%Y-%m-%d')
    elif isinstance(date_value, date):
        return date_value.isoformat()
    elif isinstance(date_value, str):
        # Already ISO format (YYYY-MM-DD)
        if re.match(r'^\d{4}-\d{2}-\d{2}$', date_value):
            return date_value
        # ISO format with time (YYYY-MM-DDTHH:MM:SS...)
        if re.match(r'^\d{4}-\d{2}-\d{2}T', date_value):
            return date_value[:10]  # Take just the date part
        # Try parsing and converting
        try:
            dt = datetime.fromisoformat(date_value.replace('Z', '+00:00'))
            return dt.strftime('%Y-%m-%d')
        except:
            return date_value
    return str(date_value)


def add_backward_compatibility_fields(chart_data: dict) -> dict:
    """
    Add deprecated fields for backward compatibility.
    
    This ensures old clients can still parse the output:
    - Adds 'd1_rashi' alias for 'd1_lagna'
    - Ensures all planet objects have both 'name' and 'planet' fields
    - Ensures both 'sign' and 'sign_name' are present
    
    Args:
        chart_data: Complete chart data dictionary
        
    Returns:
        Chart data with backward compatibility fields added
    """
    # Add 'd1_rashi' alias for 'd1_lagna'
    if 'charts' in chart_data:
        if 'd1_lagna' in chart_data['charts'] and 'd1_rashi' not in chart_data['charts']:
            chart_data['charts']['d1_rashi'] = chart_data['charts']['d1_lagna']
    
    # Ensure all planet objects have both 'name' and 'planet' fields
    for chart_key, chart in chart_data.get('charts', {}).items():
        if isinstance(chart, dict) and 'planets' in chart:
            for planet in chart['planets']:
                if isinstance(planet, dict):
                    # Ensure both name and planet exist
                    if 'name' in planet and 'planet' not in planet:
                        planet['planet'] = planet['name']
                    elif 'planet' in planet and 'name' not in planet:
                        planet['name'] = planet['planet']
                    
                    # Ensure both sign and sign_name exist
                    if 'sign_name' in planet and 'sign' not in planet:
                        planet['sign'] = planet['sign_name']
                    elif 'sign' in planet and 'sign_name' not in planet:
                        planet['sign_name'] = planet['sign']
    
    return chart_data


def get_divisional_chart_map() -> dict:
    """
    Get mapping of chart codes to divisional chart names.
    
    Returns:
        Dictionary mapping chart codes (D1, D3, etc.) to field names
    """
    return {
        "D1": "d1_lagna",
        "D3": "d3_drekkana",
        "D6": "d6_shashtamsa",
        "D7": "d7_saptamsa",
        "D9": "d9_navamsa",
        "D10": "d10_dasamsa",
        "D12": "d12_dwadasamsa",
        "D16": "d16_shodasamsa",
        "D20": "d20_vimshamsa",
        "D24": "d24_chaturvimshamsa",
        "D27": "d27_nakshatramsa",
        "D30": "d30_trimsamsa",
        "D60": "d60_shashtiamsa"
    }


def get_divisional_chart_descriptions() -> dict:
    """
    Get descriptions for each divisional chart.
    
    Returns:
        Dictionary mapping chart codes to their descriptions
    """
    return {
        "D1": "Main birth chart - overall life themes, personality, health",
        "D3": "Siblings, courage, short journeys, early efforts",
        "D6": "Health, enemies, diseases, service, obstacles",
        "D7": "Children, creativity, progeny, grandchildren",
        "D9": "Marriage, spouse, spirituality, dharma, fortune",
        "D10": "Career, profession, status, authority, fame",
        "D12": "Parents, ancestry, past life karma",
        "D16": "Vehicles, conveyances, comforts, luxuries",
        "D20": "Spiritual development, religious pursuits, worship",
        "D24": "Education, learning, knowledge acquisition",
        "D27": "Strengths, weaknesses, hidden traits",
        "D30": "Hidden suffering, diseases, enemies, debts, legal issues",
        "D60": "Master chart, past life karma, overall destiny"
    }


# Default list of all 12 verified divisional charts
DEFAULT_CHARTS = ["D1", "D3", "D6", "D7", "D9", "D10", "D12", "D16", "D20", "D24", "D27", "D30", "D60"]
