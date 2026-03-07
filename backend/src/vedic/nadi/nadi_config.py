"""
Nadi Configuration - Amsha Division Tables

Contains the Nadi astrology amsha (subdivision) tables:
- 150-fold division (Shasti-amsha based)
- 249-fold division (KP-style but with different interpretation)

Each division represents a specific karmic theme or pattern.
"""

from functools import lru_cache
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass


# Total degrees in zodiac
ZODIAC_DEGREES = 360.0

# 150-fold division: 360° / 150 = 2.4° per amsha
AMSHA_150_SIZE = ZODIAC_DEGREES / 150.0

# 249-fold division: Similar to KP sub-lord divisions
# 12 signs × ~20.75 divisions per sign = 249 total
AMSHA_249_SIZE = ZODIAC_DEGREES / 249.0


@dataclass
class AmshaInfo:
    """Information about a Nadi amsha."""
    number: int  # Amsha number (1-150 or 1-249)
    start_degree: float  # Starting longitude
    end_degree: float  # Ending longitude
    theme_key: str  # Key to lookup karmic theme
    description: str  # Brief description


def _build_150_amsha_table() -> Dict[int, AmshaInfo]:
    """
    Build the 150-fold amsha division table.
    
    Nadi uses 150 divisions of the zodiac, each representing
    a specific karmic theme or pattern. Each amsha is 2.4° wide.
    
    Returns:
        Dict mapping amsha number (1-150) to AmshaInfo
    """
    table = {}
    
    for i in range(150):
        amsha_num = i + 1
        start_deg = i * AMSHA_150_SIZE
        end_deg = (i + 1) * AMSHA_150_SIZE
        
        # Theme key will be mapped to actual themes in nadi_themes.py
        theme_key = f"THEME_{amsha_num:03d}"
        
        # Brief description based on position
        if amsha_num <= 30:
            desc = "Foundation & Origins"
        elif amsha_num <= 60:
            desc = "Growth & Development"
        elif amsha_num <= 90:
            desc = "Maturity & Expression"
        elif amsha_num <= 120:
            desc = "Transformation & Change"
        else:
            desc = "Completion & Legacy"
        
        table[amsha_num] = AmshaInfo(
            number=amsha_num,
            start_degree=start_deg,
            end_degree=end_deg,
            theme_key=theme_key,
            description=desc
        )
    
    return table


def _build_249_amsha_table() -> Dict[int, AmshaInfo]:
    """
    Build the 249-fold amsha division table.
    
    This is an alternative, finer division system that provides
    more precise karmic analysis. Each amsha is ~1.446° wide.
    
    Returns:
        Dict mapping amsha number (1-249) to AmshaInfo
    """
    table = {}
    
    for i in range(249):
        amsha_num = i + 1
        start_deg = i * AMSHA_249_SIZE
        end_deg = (i + 1) * AMSHA_249_SIZE
        
        # Map 249 amshas to 150 themes (with repeats)
        # This creates a more granular analysis while using same themes
        theme_num = ((i % 150) + 1)
        theme_key = f"THEME_{theme_num:03d}"
        
        # Sign-based description
        sign_num = int(start_deg / 30)
        sign_names = [
            "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
            "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
        ]
        desc = f"Subtle patterns in {sign_names[sign_num]}"
        
        table[amsha_num] = AmshaInfo(
            number=amsha_num,
            start_degree=start_deg,
            end_degree=end_deg,
            theme_key=theme_key,
            description=desc
        )
    
    return table


# Build tables at module load time
NADI_150_DIVISION_TABLE = _build_150_amsha_table()
NADI_249_DIVISION_TABLE = _build_249_amsha_table()


# Placeholder for themes (will be populated in nadi_themes.py)
NADI_THEMES = {}


@lru_cache(maxsize=10000)
def get_amsha_150(longitude: float) -> AmshaInfo:
    """
    Get the 150-fold amsha for a given longitude.
    
    Args:
        longitude: Longitude in degrees (0-360)
        
    Returns:
        AmshaInfo for the 150-fold division
    """
    # Normalize longitude
    longitude = longitude % 360.0
    
    # Calculate amsha number (1-150)
    amsha_num = int(longitude / AMSHA_150_SIZE) + 1
    
    # Handle edge case at 360°
    if amsha_num > 150:
        amsha_num = 150
    
    return NADI_150_DIVISION_TABLE[amsha_num]


@lru_cache(maxsize=10000)
def get_amsha_249(longitude: float) -> AmshaInfo:
    """
    Get the 249-fold amsha for a given longitude.
    
    Args:
        longitude: Longitude in degrees (0-360)
        
    Returns:
        AmshaInfo for the 249-fold division
    """
    # Normalize longitude
    longitude = longitude % 360.0
    
    # Calculate amsha number (1-249)
    amsha_num = int(longitude / AMSHA_249_SIZE) + 1
    
    # Handle edge case at 360°
    if amsha_num > 249:
        amsha_num = 249
    
    return NADI_249_DIVISION_TABLE[amsha_num]


def get_theme_for_amsha(amsha_number: int) -> Optional[Dict]:
    """
    Get the karmic theme for an amsha number.
    
    Args:
        amsha_number: Amsha number (1-150)
        
    Returns:
        Theme dictionary or None if not found
    """
    theme_key = f"THEME_{amsha_number:03d}"
    return NADI_THEMES.get(theme_key)


def get_amsha_at_position(longitude: float, division: int = 150) -> AmshaInfo:
    """
    Get amsha information at a specific position.
    
    Args:
        longitude: Longitude in degrees (0-360)
        division: Division system to use (150 or 249)
        
    Returns:
        AmshaInfo for the position
        
    Raises:
        ValueError: If division is not 150 or 249
    """
    if division == 150:
        return get_amsha_150(longitude)
    elif division == 249:
        return get_amsha_249(longitude)
    else:
        raise ValueError("Division must be 150 or 249")


def get_amsha_span(amsha_number: int, division: int = 150) -> Tuple[float, float]:
    """
    Get the longitude span for an amsha.
    
    Args:
        amsha_number: Amsha number
        division: Division system (150 or 249)
        
    Returns:
        Tuple of (start_degree, end_degree)
        
    Raises:
        ValueError: If amsha_number is out of range
    """
    if division == 150:
        if amsha_number < 1 or amsha_number > 150:
            raise ValueError("Amsha number must be 1-150")
        info = NADI_150_DIVISION_TABLE[amsha_number]
    elif division == 249:
        if amsha_number < 1 or amsha_number > 249:
            raise ValueError("Amsha number must be 1-249")
        info = NADI_249_DIVISION_TABLE[amsha_number]
    else:
        raise ValueError("Division must be 150 or 249")
    
    return (info.start_degree, info.end_degree)


def find_amshas_in_range(
    start_long: float,
    end_long: float,
    division: int = 150
) -> List[int]:
    """
    Find all amshas that fall within a longitude range.
    
    Useful for analyzing transits or dasha periods.
    
    Args:
        start_long: Start longitude
        end_long: End longitude
        division: Division system (150 or 249)
        
    Returns:
        List of amsha numbers in the range
    """
    # Normalize longitudes
    start_long = start_long % 360.0
    end_long = end_long % 360.0
    
    # Handle wraparound
    if end_long < start_long:
        end_long += 360.0
    
    amshas = []
    table = NADI_150_DIVISION_TABLE if division == 150 else NADI_249_DIVISION_TABLE
    max_amsha = 150 if division == 150 else 249
    
    for amsha_num in range(1, max_amsha + 1):
        info = table[amsha_num]
        amsha_start = info.start_degree
        amsha_end = info.end_degree
        
        # Check if amsha overlaps with range
        if (amsha_start <= end_long and amsha_end >= start_long):
            amshas.append(amsha_num)
    
    return amshas


def get_amsha_by_sign_and_offset(
    sign: int,
    offset: float,
    division: int = 150
) -> AmshaInfo:
    """
    Get amsha by sign number and offset within sign.
    
    Args:
        sign: Sign number (0-11)
        offset: Offset in degrees within sign (0-30)
        division: Division system (150 or 249)
        
    Returns:
        AmshaInfo for the position
        
    Raises:
        ValueError: If sign or offset is out of range
    """
    if sign < 0 or sign > 11:
        raise ValueError("Sign must be 0-11")
    if offset < 0 or offset >= 30:
        raise ValueError("Offset must be 0-30")
    
    longitude = (sign * 30) + offset
    
    if division == 150:
        return get_amsha_150(longitude)
    elif division == 249:
        return get_amsha_249(longitude)
    else:
        raise ValueError("Division must be 150 or 249")


# Validation function
def _validate_amsha_tables() -> bool:
    """
    Validate that amsha tables are correctly constructed.
    
    Checks:
    1. All amshas cover 0-360 degrees
    2. No gaps or overlaps
    3. Correct number of divisions
    
    Returns:
        True if valid, raises AssertionError if invalid
    """
    # Validate 150-fold table
    assert len(NADI_150_DIVISION_TABLE) == 150, "150-fold table must have 150 entries"
    assert NADI_150_DIVISION_TABLE[1].start_degree == 0.0, "First amsha must start at 0"
    assert abs(NADI_150_DIVISION_TABLE[150].end_degree - 360.0) < 0.0001, \
        "Last amsha must end at 360"
    
    # Check continuity
    for i in range(1, 150):
        assert abs(
            NADI_150_DIVISION_TABLE[i].end_degree - 
            NADI_150_DIVISION_TABLE[i+1].start_degree
        ) < 0.0001, f"Gap/overlap between amshas {i} and {i+1}"
    
    # Validate 249-fold table
    assert len(NADI_249_DIVISION_TABLE) == 249, "249-fold table must have 249 entries"
    assert NADI_249_DIVISION_TABLE[1].start_degree == 0.0, "First amsha must start at 0"
    assert abs(NADI_249_DIVISION_TABLE[249].end_degree - 360.0) < 0.0001, \
        "Last amsha must end at 360"
    
    # Check continuity
    for i in range(1, 249):
        assert abs(
            NADI_249_DIVISION_TABLE[i].end_degree - 
            NADI_249_DIVISION_TABLE[i+1].start_degree
        ) < 0.0001, f"Gap/overlap between amshas {i} and {i+1}"
    
    return True


# Run validation on module load
_validate_amsha_tables()
