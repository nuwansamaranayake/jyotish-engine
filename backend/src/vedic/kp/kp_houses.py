"""
KP House Calculator - Placidus House System

KP Astrology traditionally uses the Placidus house system for precise predictions.
This module wraps Swiss Ephemeris to calculate Placidus house cusps and converts
them from tropical to sidereal zodiac.
"""

import swisseph as swe
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from functools import lru_cache

from .kp_calculator import KPSubLordCalculator, KPSubLordInfo
from .kp_config import get_star_lord, get_nakshatra_info, NakshatraInfo


@dataclass
class KPHouseInfo:
    """
    Complete KP house information including cusp, sub-lord, and significators.
    
    Attributes:
        house_number: House number (1-12)
        cusp_longitude: Cusp longitude in sidereal zodiac (0-360)
        sign: Sign number (0-11)
        degree_in_sign: Degree within sign (0-30)
        star_lord: Star lord (nakshatra lord) of the cusp
        sub_lord: Sub-lord of the cusp (most important in KP)
        sub_sub_lord: Sub-sub-lord for finer analysis
        nakshatra: Nakshatra information for the cusp
        kp_number: KP cusp sub number
    """
    house_number: int
    cusp_longitude: float
    sign: int
    degree_in_sign: float
    star_lord: str
    sub_lord: str
    sub_sub_lord: str
    nakshatra: NakshatraInfo
    kp_number: int


class KPHouseCalculator:
    """
    Calculator for KP Placidus houses with sub-lord analysis.
    
    This calculator:
    1. Computes Placidus house cusps using Swiss Ephemeris
    2. Converts tropical cusps to sidereal
    3. Determines sub-lord for each cusp (critical for KP predictions)
    4. Provides house significator information
    """
    
    @staticmethod
    def calculate_kp_houses(
        julian_day: float,
        latitude: float,
        longitude: float,
        ayanamsa_type: str = "KRISHNAMURTI"
    ) -> Dict[int, KPHouseInfo]:
        """
        Calculate KP Placidus houses with sub-lord analysis.
        
        Args:
            julian_day: Julian day number
            latitude: Geographic latitude
            longitude: Geographic longitude
            ayanamsa_type: Ayanamsa to use (KRISHNAMURTI for KP, LAHIRI for Vedic)
            
        Returns:
            Dictionary mapping house number (1-12) to KPHouseInfo
        """
        # Set ayanamsa for sidereal calculations
        ayanamsa_map = {
            'LAHIRI': swe.SIDM_LAHIRI,
            'RAMAN': swe.SIDM_RAMAN,
            'KRISHNAMURTI': swe.SIDM_KRISHNAMURTI,
            'YUKTESHWAR': swe.SIDM_YUKTESHWAR,
        }
        ayanamsa_id = ayanamsa_map.get(ayanamsa_type.upper(), swe.SIDM_KRISHNAMURTI)
        swe.set_sid_mode(ayanamsa_id)
        
        # Calculate Placidus houses with sidereal flag
        # house_code = b'P' for Placidus
        houses_data = swe.houses_ex(
            julian_day,
            latitude,
            longitude,
            b'P',  # Placidus system
            swe.FLG_SIDEREAL
        )
        
        # Extract house cusps (12 houses)
        # houses_data[0] is a tuple of 12 cusps: (cusp1, cusp2, ..., cusp12)
        # Note: Swiss Ephemeris returns exactly 12 values, no leading zero
        cusps = list(houses_data[0])
        
        # Extract ascendant and MC
        ascendant = houses_data[1][0]
        mc = houses_data[1][1]
        
        # Build KP house information for each cusp
        kp_houses = {}
        
        for i, cusp_long in enumerate(cusps, start=1):
            # Get complete sub-lord information for this cusp
            sub_lord_info = KPSubLordCalculator.get_sub_lord(cusp_long)
            
            kp_houses[i] = KPHouseInfo(
                house_number=i,
                cusp_longitude=cusp_long,
                sign=sub_lord_info.sign,
                degree_in_sign=sub_lord_info.degree_in_sign,
                star_lord=sub_lord_info.star_lord,
                sub_lord=sub_lord_info.sub_lord,
                sub_sub_lord=sub_lord_info.sub_sub_lord,
                nakshatra=sub_lord_info.nakshatra,
                kp_number=sub_lord_info.kp_number
            )
        
        return kp_houses
    
    @staticmethod
    def get_cusp_sub_lords(
        julian_day: float,
        latitude: float,
        longitude: float,
        ayanamsa_type: str = "KRISHNAMURTI"
    ) -> Dict[int, str]:
        """
        Get only the sub-lords for each house cusp.
        
        This is a convenience method for quick sub-lord lookup,
        which is the most critical piece of information in KP.
        
        Args:
            julian_day: Julian day number
            latitude: Geographic latitude
            longitude: Geographic longitude
            ayanamsa_type: Ayanamsa to use
            
        Returns:
            Dictionary mapping house number to sub-lord name
        """
        kp_houses = KPHouseCalculator.calculate_kp_houses(
            julian_day, latitude, longitude, ayanamsa_type
        )
        
        return {
            house_num: house_info.sub_lord
            for house_num, house_info in kp_houses.items()
        }
    
    @staticmethod
    def get_ascendant_info(
        julian_day: float,
        latitude: float,
        longitude: float,
        ayanamsa_type: str = "KRISHNAMURTI"
    ) -> Tuple[float, KPSubLordInfo]:
        """
        Get ascendant longitude and its KP sub-lord information.
        
        Args:
            julian_day: Julian day number
            latitude: Geographic latitude
            longitude: Geographic longitude
            ayanamsa_type: Ayanamsa to use
            
        Returns:
            Tuple of (ascendant_longitude, KPSubLordInfo)
        """
        # Set ayanamsa
        ayanamsa_map = {
            'LAHIRI': swe.SIDM_LAHIRI,
            'RAMAN': swe.SIDM_RAMAN,
            'KRISHNAMURTI': swe.SIDM_KRISHNAMURTI,
            'YUKTESHWAR': swe.SIDM_YUKTESHWAR,
        }
        ayanamsa_id = ayanamsa_map.get(ayanamsa_type.upper(), swe.SIDM_KRISHNAMURTI)
        swe.set_sid_mode(ayanamsa_id)
        
        # Calculate houses to get ascendant
        houses_data = swe.houses_ex(
            julian_day,
            latitude,
            longitude,
            b'P',
            swe.FLG_SIDEREAL
        )
        
        ascendant = houses_data[1][0]
        
        # Get sub-lord info for ascendant
        asc_info = KPSubLordCalculator.get_sub_lord(ascendant)
        
        return ascendant, asc_info
    
    @staticmethod
    def compare_house_systems(
        julian_day: float,
        latitude: float,
        longitude: float,
        ayanamsa_type: str = "KRISHNAMURTI"
    ) -> Dict[str, Dict]:
        """
        Compare Placidus (KP) and Whole Sign (Vedic) house systems.
        
        Useful for understanding differences between KP and traditional Vedic.
        
        Args:
            julian_day: Julian day number
            latitude: Geographic latitude
            longitude: Geographic longitude
            ayanamsa_type: Ayanamsa to use
            
        Returns:
            Dictionary with 'placidus' and 'whole_sign' house data
        """
        # Set ayanamsa
        ayanamsa_map = {
            'LAHIRI': swe.SIDM_LAHIRI,
            'RAMAN': swe.SIDM_RAMAN,
            'KRISHNAMURTI': swe.SIDM_KRISHNAMURTI,
            'YUKTESHWAR': swe.SIDM_YUKTESHWAR,
        }
        ayanamsa_id = ayanamsa_map.get(ayanamsa_type.upper(), swe.SIDM_KRISHNAMURTI)
        swe.set_sid_mode(ayanamsa_id)
        
        # Calculate Placidus houses
        placidus_data = swe.houses_ex(
            julian_day, latitude, longitude, b'P', swe.FLG_SIDEREAL
        )
        placidus_cusps = list(placidus_data[0])  # All 12 cusps
        
        # Calculate Whole Sign houses
        whole_sign_data = swe.houses_ex(
            julian_day, latitude, longitude, b'W', swe.FLG_SIDEREAL
        )
        whole_sign_cusps = list(whole_sign_data[0])  # All 12 cusps
        ascendant = whole_sign_data[1][0]
        
        # For Whole Sign, adjust to sign boundaries
        asc_sign = int(ascendant / 30)
        whole_sign_cusps = [(asc_sign + i) % 12 * 30.0 for i in range(12)]
        
        return {
            'placidus': {
                'cusps': placidus_cusps,
                'ascendant': placidus_data[1][0],
                'mc': placidus_data[1][1]
            },
            'whole_sign': {
                'cusps': whole_sign_cusps,
                'ascendant': ascendant,
                'mc': whole_sign_data[1][1]
            }
        }
    
    @staticmethod
    def get_house_span(
        house_number: int,
        kp_houses: Dict[int, KPHouseInfo]
    ) -> Tuple[float, float]:
        """
        Get the start and end longitude for a given house in Placidus system.
        
        Args:
            house_number: House number (1-12)
            kp_houses: Dictionary of KP house information
            
        Returns:
            Tuple of (start_longitude, end_longitude)
        """
        if house_number < 1 or house_number > 12:
            raise ValueError("House number must be between 1 and 12")
        
        if house_number not in kp_houses:
            raise ValueError(f"House {house_number} not found in kp_houses dictionary")
        
        start = kp_houses[house_number].cusp_longitude
        
        # End is the cusp of next house (wrap around from 12 to 1)
        next_house = 1 if house_number == 12 else house_number + 1
        
        if next_house not in kp_houses:
            raise ValueError(f"Next house {next_house} not found in kp_houses dictionary")
        
        end = kp_houses[next_house].cusp_longitude
        
        # Handle wraparound at 360/0 degrees
        if end < start:
            end += 360.0
        
        return start, end
    
    @staticmethod
    def find_planet_house(
        planet_longitude: float,
        kp_houses: Dict[int, KPHouseInfo]
    ) -> int:
        """
        Determine which Placidus house a planet occupies.
        
        Args:
            planet_longitude: Longitude of the planet (0-360)
            kp_houses: Dictionary of KP house information
            
        Returns:
            House number (1-12)
        """
        # Normalize planet longitude
        planet_longitude = planet_longitude % 360.0
        
        for house_num in range(1, 13):
            start, end = KPHouseCalculator.get_house_span(house_num, kp_houses)
            
            # Check if planet is in this house
            if start <= planet_longitude < end:
                return house_num
            
            # Handle wraparound case
            if end > 360 and (planet_longitude >= start or planet_longitude < (end % 360)):
                return house_num
        
        # Fallback (shouldn't reach here)
        return 1


# Convenience functions
def calculate_kp_houses(
    julian_day: float,
    latitude: float,
    longitude: float,
    ayanamsa_type: str = "KRISHNAMURTI"
) -> Dict[int, KPHouseInfo]:
    """Convenience wrapper for KPHouseCalculator.calculate_kp_houses()"""
    return KPHouseCalculator.calculate_kp_houses(
        julian_day, latitude, longitude, ayanamsa_type
    )


def get_cusp_sub_lords(
    julian_day: float,
    latitude: float,
    longitude: float,
    ayanamsa_type: str = "KRISHNAMURTI"
) -> Dict[int, str]:
    """Convenience wrapper for KPHouseCalculator.get_cusp_sub_lords()"""
    return KPHouseCalculator.get_cusp_sub_lords(
        julian_day, latitude, longitude, ayanamsa_type
    )
