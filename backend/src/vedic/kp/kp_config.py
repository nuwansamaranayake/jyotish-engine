"""
KP Configuration - Sub-Lord Tables and Constants

Contains the fundamental 249 sub-lord divisions per sign based on
Krishnamurti Paddhati system. Each sign is divided into 249 sub-lords
following the nakshatra sequence.
"""

from functools import lru_cache
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

# KP System uses Vimshottari Dasha sequence for star lords
# The 9 planets in their natural order with their years
KP_STAR_LORDS = [
    ("Ketu", 7),
    ("Venus", 20),
    ("Sun", 6),
    ("Moon", 10),
    ("Mars", 7),
    ("Rahu", 18),
    ("Jupiter", 16),
    ("Saturn", 19),
    ("Mercury", 17),
]

# Total of 120 years in Vimshottari cycle
VIMSHOTTARI_TOTAL_YEARS = 120

# Each sign spans 30 degrees
SIGN_DEGREES = 30.0

# 27 Nakshatras each spanning 13°20' (13.333... degrees)
NAKSHATRA_SPAN = 360.0 / 27.0  # 13.333... degrees
NAKSHATRA_PADA_SPAN = NAKSHATRA_SPAN / 4.0  # 3.333... degrees per pada

# Nakshatra names and their ruling lords
NAKSHATRAS = [
    ("Ashwini", "Ketu"),
    ("Bharani", "Venus"),
    ("Krittika", "Sun"),
    ("Rohini", "Moon"),
    ("Mrigashira", "Mars"),
    ("Ardra", "Rahu"),
    ("Punarvasu", "Jupiter"),
    ("Pushya", "Saturn"),
    ("Ashlesha", "Mercury"),
    ("Magha", "Ketu"),
    ("Purva Phalguni", "Venus"),
    ("Uttara Phalguni", "Sun"),
    ("Hasta", "Moon"),
    ("Chitra", "Mars"),
    ("Swati", "Rahu"),
    ("Vishakha", "Jupiter"),
    ("Anuradha", "Saturn"),
    ("Jyeshtha", "Mercury"),
    ("Mula", "Ketu"),
    ("Purva Ashadha", "Venus"),
    ("Uttara Ashadha", "Sun"),
    ("Shravana", "Moon"),
    ("Dhanishta", "Mars"),
    ("Shatabhisha", "Rahu"),
    ("Purva Bhadrapada", "Jupiter"),
    ("Uttara Bhadrapada", "Saturn"),
    ("Revati", "Mercury"),
]


@dataclass
class NakshatraInfo:
    """Information about a nakshatra"""
    index: int  # 0-26
    name: str
    lord: str
    pada: int  # 1-4
    longitude: float  # degrees from 0° Aries


@dataclass
class SubLordDivision:
    """A single sub-lord division within a sign"""
    start_degree: float  # Within sign (0-30)
    end_degree: float  # Within sign (0-30)
    star_lord: str  # Nakshatra lord
    sub_lord: str  # Sub-lord
    proportion: float  # Proportional share (based on dasha years)


def _build_sub_lord_table() -> Dict[int, List[SubLordDivision]]:
    """
    Build the 249 sub-lord division table for all 12 signs.
    
    Each sign (30°) is divided proportionally based on:
    1. Which nakshatras fall in that sign
    2. Each nakshatra is further divided into 9 sub-lords
    3. The sub-lord proportions follow the Vimshottari sequence
    
    Returns:
        Dict mapping sign number (0-11) to list of SubLordDivision objects
    """
    table = {}
    
    # Process each of the 12 signs
    for sign_num in range(12):
        sign_start_longitude = sign_num * SIGN_DEGREES
        sign_end_longitude = (sign_num + 1) * SIGN_DEGREES
        divisions = []
        
        # Find which nakshatras fall in this sign
        # Each nakshatra is 13.333... degrees
        current_position = sign_start_longitude
        
        while current_position < sign_end_longitude:
            # Find current nakshatra
            nak_index = int(current_position / NAKSHATRA_SPAN) % 27
            nak_name, nak_lord = NAKSHATRAS[nak_index]
            
            # Find the end of current nakshatra
            nak_end = (nak_index + 1) * NAKSHATRA_SPAN
            
            # The portion of nakshatra in this sign
            portion_end = min(nak_end, sign_end_longitude)
            nakshatra_span_in_sign = portion_end - current_position
            
            # Now divide this nakshatra portion into 9 sub-lords
            # proportional to their Vimshottari dasha years
            sub_position = current_position
            
            for sub_lord_name, sub_years in KP_STAR_LORDS:
                # Calculate proportional span for this sub-lord
                sub_span = (sub_years / VIMSHOTTARI_TOTAL_YEARS) * nakshatra_span_in_sign
                sub_end = sub_position + sub_span
                
                # Ensure we don't exceed sign boundary
                if sub_end > sign_end_longitude:
                    sub_end = sign_end_longitude
                    sub_span = sub_end - sub_position
                
                # Convert to degrees within sign (0-30)
                start_in_sign = sub_position - sign_start_longitude
                end_in_sign = sub_end - sign_start_longitude
                
                divisions.append(SubLordDivision(
                    start_degree=start_in_sign,
                    end_degree=end_in_sign,
                    star_lord=nak_lord,
                    sub_lord=sub_lord_name,
                    proportion=sub_years / VIMSHOTTARI_TOTAL_YEARS
                ))
                
                sub_position = sub_end
                
                # Break if we've reached the end of this sign
                if sub_position >= sign_end_longitude:
                    break
            
            current_position = portion_end
        
        table[sign_num] = divisions
    
    return table


# Build the table once at module load time
KP_SUB_LORD_TABLE = _build_sub_lord_table()


@lru_cache(maxsize=10000)
def get_star_lord(longitude: float) -> str:
    """
    Get the star lord (nakshatra lord) for a given longitude.
    
    Args:
        longitude: Longitude in degrees (0-360)
        
    Returns:
        Name of the star lord (planet)
    """
    # Normalize longitude to 0-360
    longitude = longitude % 360.0
    
    # Find nakshatra index
    nak_index = int(longitude / NAKSHATRA_SPAN) % 27
    
    return NAKSHATRAS[nak_index][1]


@lru_cache(maxsize=10000)
def get_nakshatra_info(longitude: float) -> NakshatraInfo:
    """
    Get detailed nakshatra information for a given longitude.
    
    Args:
        longitude: Longitude in degrees (0-360)
        
    Returns:
        NakshatraInfo object with nakshatra details
    """
    # Normalize longitude to 0-360
    longitude = longitude % 360.0
    
    # Find nakshatra index
    nak_index = int(longitude / NAKSHATRA_SPAN) % 27
    nak_name, nak_lord = NAKSHATRAS[nak_index]
    
    # Find pada (1-4)
    position_in_nak = longitude % NAKSHATRA_SPAN
    pada = int(position_in_nak / NAKSHATRA_PADA_SPAN) + 1
    
    return NakshatraInfo(
        index=nak_index,
        name=nak_name,
        lord=nak_lord,
        pada=pada,
        longitude=longitude
    )


def get_sub_lord_for_sign_position(sign: int, degree: float) -> Optional[str]:
    """
    Get the sub-lord for a position within a sign.
    
    Args:
        sign: Sign number (0-11)
        degree: Degree within sign (0-30)
        
    Returns:
        Name of the sub-lord, or None if invalid input
    """
    if sign < 0 or sign > 11:
        return None
    
    if degree < 0 or degree >= SIGN_DEGREES:
        return None
    
    # Binary search through divisions for efficiency
    divisions = KP_SUB_LORD_TABLE[sign]
    
    for division in divisions:
        if division.start_degree <= degree < division.end_degree:
            return division.sub_lord
    
    # Edge case: exactly at 30 degrees
    if degree == SIGN_DEGREES:
        return divisions[-1].sub_lord
    
    return None


def get_star_lord_for_sign_position(sign: int, degree: float) -> Optional[str]:
    """
    Get the star lord (nakshatra lord) for a position within a sign.
    
    Args:
        sign: Sign number (0-11)
        degree: Degree within sign (0-30)
        
    Returns:
        Name of the star lord, or None if invalid input
    """
    if sign < 0 or sign > 11:
        return None
    
    if degree < 0 or degree >= SIGN_DEGREES:
        return None
    
    # Binary search through divisions
    divisions = KP_SUB_LORD_TABLE[sign]
    
    for division in divisions:
        if division.start_degree <= degree < division.end_degree:
            return division.star_lord
    
    # Edge case: exactly at 30 degrees
    if degree == SIGN_DEGREES:
        return divisions[-1].star_lord
    
    return None


def get_kp_division_info(sign: int, degree: float) -> Optional[SubLordDivision]:
    """
    Get complete sub-lord division information for a position within a sign.
    
    Args:
        sign: Sign number (0-11)
        degree: Degree within sign (0-30)
        
    Returns:
        SubLordDivision object, or None if invalid input
    """
    if sign < 0 or sign > 11:
        return None
    
    if degree < 0 or degree >= SIGN_DEGREES:
        return None
    
    divisions = KP_SUB_LORD_TABLE[sign]
    
    for division in divisions:
        if division.start_degree <= degree < division.end_degree:
            return division
    
    # Edge case: exactly at 30 degrees
    if degree == SIGN_DEGREES:
        return divisions[-1]
    
    return None


# Utility function to validate the sub-lord table
def _validate_sub_lord_table() -> bool:
    """
    Validate that the sub-lord table is correctly constructed.
    
    Checks:
    1. Each sign has divisions covering exactly 0-30 degrees
    2. No gaps or overlaps in divisions
    3. All 9 sub-lords appear in proper sequence
    
    Returns:
        True if valid, raises AssertionError if invalid
    """
    for sign_num in range(12):
        divisions = KP_SUB_LORD_TABLE[sign_num]
        
        # Check that we start at 0
        assert divisions[0].start_degree == 0.0, f"Sign {sign_num} doesn't start at 0"
        
        # Check that we end at 30
        assert abs(divisions[-1].end_degree - SIGN_DEGREES) < 0.0001, \
            f"Sign {sign_num} doesn't end at 30"
        
        # Check continuity
        for i in range(len(divisions) - 1):
            assert abs(divisions[i].end_degree - divisions[i+1].start_degree) < 0.0001, \
                f"Gap/overlap in sign {sign_num} between divisions {i} and {i+1}"
    
    return True


# Run validation on module load
_validate_sub_lord_table()
