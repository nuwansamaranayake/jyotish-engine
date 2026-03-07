"""
KP Sub-Lord Calculator

High-performance calculator for determining KP sub-lords, star lords,
and sub-sub-lords for any given planetary position.
"""

from dataclasses import dataclass
from typing import Optional
from functools import lru_cache

from .kp_config import (
    KP_SUB_LORD_TABLE,
    KP_STAR_LORDS,
    SIGN_DEGREES,
    NAKSHATRA_SPAN,
    VIMSHOTTARI_TOTAL_YEARS,
    get_star_lord,
    get_nakshatra_info,
    get_kp_division_info,
    NakshatraInfo,
    SubLordDivision,
)


@dataclass
class KPSubLordInfo:
    """
    Complete KP sub-lord information for a planetary position.
    
    Attributes:
        longitude: Absolute longitude (0-360 degrees)
        sign: Sign number (0-11)
        degree_in_sign: Degree within sign (0-30)
        nakshatra: Nakshatra information
        star_lord: Star lord (nakshatra lord)
        sub_lord: Sub-lord of the position
        sub_sub_lord: Sub-sub-lord (further division)
        star_lord_balance: Remaining years/months/days of star lord dasha
        kp_number: KP cusp sub number (1-249 for each sign)
    """
    longitude: float
    sign: int
    degree_in_sign: float
    nakshatra: NakshatraInfo
    star_lord: str
    sub_lord: str
    sub_sub_lord: str
    star_lord_balance: dict  # {'years': int, 'months': int, 'days': int}
    kp_number: int


class KPSubLordCalculator:
    """
    Calculator for KP system sub-lords and related information.
    
    This class provides efficient O(1) lookup of sub-lord information
    for any planetary position using precomputed tables.
    """
    
    @staticmethod
    @lru_cache(maxsize=10000)
    def get_sub_lord(longitude: float) -> KPSubLordInfo:
        """
        Get complete KP sub-lord information for a given longitude.
        
        Args:
            longitude: Absolute longitude in degrees (0-360)
            
        Returns:
            KPSubLordInfo object with all KP position details
        """
        # Normalize longitude
        longitude = longitude % 360.0
        
        # Calculate sign and degree within sign
        sign = int(longitude / SIGN_DEGREES)
        degree_in_sign = longitude % SIGN_DEGREES
        
        # Get nakshatra information
        nakshatra = get_nakshatra_info(longitude)
        
        # Get star lord (nakshatra lord)
        star_lord = get_star_lord(longitude)
        
        # Get sub-lord division info
        division_info = get_kp_division_info(sign, degree_in_sign)
        
        if division_info is None:
            # Fallback for edge cases
            sub_lord = star_lord
            sub_sub_lord = star_lord
            kp_number = 1
        else:
            sub_lord = division_info.sub_lord
            
            # Calculate sub-sub-lord (further subdivide the sub-lord period)
            sub_sub_lord = KPSubLordCalculator._calculate_sub_sub_lord(
                division_info, degree_in_sign
            )
            
            # Calculate KP cusp sub number (1-249 for each sign)
            kp_number = KPSubLordCalculator._calculate_kp_number(sign, degree_in_sign)
        
        # Calculate star lord balance (remaining dasha period)
        star_lord_balance = KPSubLordCalculator._calculate_star_lord_balance(
            longitude, nakshatra
        )
        
        return KPSubLordInfo(
            longitude=longitude,
            sign=sign,
            degree_in_sign=degree_in_sign,
            nakshatra=nakshatra,
            star_lord=star_lord,
            sub_lord=sub_lord,
            sub_sub_lord=sub_sub_lord,
            star_lord_balance=star_lord_balance,
            kp_number=kp_number
        )
    
    @staticmethod
    def _calculate_sub_sub_lord(
        division_info: SubLordDivision,
        degree_in_sign: float
    ) -> str:
        """
        Calculate the sub-sub-lord by further dividing the sub-lord period.
        
        The sub-lord period is again divided into 9 parts proportional
        to the Vimshottari sequence.
        
        Args:
            division_info: The sub-lord division information
            degree_in_sign: Position within sign
            
        Returns:
            Name of the sub-sub-lord planet
        """
        # Position within this sub-lord division
        position_in_division = degree_in_sign - division_info.start_degree
        division_span = division_info.end_degree - division_info.start_degree
        
        # Proportional position (0-1)
        if division_span == 0:
            prop_position = 0
        else:
            prop_position = position_in_division / division_span
        
        # Determine which sub-sub-lord based on proportional position
        cumulative_proportion = 0.0
        
        for planet_name, planet_years in KP_STAR_LORDS:
            planet_proportion = planet_years / VIMSHOTTARI_TOTAL_YEARS
            cumulative_proportion += planet_proportion
            
            if prop_position <= cumulative_proportion:
                return planet_name
        
        # Fallback to last planet
        return KP_STAR_LORDS[-1][0]
    
    @staticmethod
    def _calculate_kp_number(sign: int, degree_in_sign: float) -> int:
        """
        Calculate the KP cusp sub number (1-249 for each sign).
        
        Args:
            sign: Sign number (0-11)
            degree_in_sign: Degree within sign (0-30)
            
        Returns:
            KP cusp sub number (1-249)
        """
        divisions = KP_SUB_LORD_TABLE[sign]
        
        for i, division in enumerate(divisions):
            if division.start_degree <= degree_in_sign < division.end_degree:
                return i + 1
        
        # Edge case: exactly at 30 degrees
        if degree_in_sign == SIGN_DEGREES:
            return len(divisions)
        
        return 1
    
    @staticmethod
    def _calculate_star_lord_balance(
        longitude: float,
        nakshatra: NakshatraInfo
    ) -> dict:
        """
        Calculate remaining balance of star lord (nakshatra lord) dasha.
        
        This indicates how much of the nakshatra's dasha period remains
        from the given position.
        
        Args:
            longitude: Absolute longitude
            nakshatra: Nakshatra information
            
        Returns:
            Dictionary with years, months, and days remaining
        """
        # Find total years for this nakshatra lord
        star_lord_years = 0
        for planet_name, years in KP_STAR_LORDS:
            if planet_name == nakshatra.lord:
                star_lord_years = years
                break
        
        # Position within nakshatra (0-13.333 degrees)
        position_in_nak = longitude % NAKSHATRA_SPAN
        
        # Proportion traveled in nakshatra
        proportion_traveled = position_in_nak / NAKSHATRA_SPAN
        
        # Proportion remaining
        proportion_remaining = 1.0 - proportion_traveled
        
        # Calculate remaining years
        total_days_remaining = proportion_remaining * star_lord_years * 365.25
        
        years = int(total_days_remaining / 365.25)
        remaining_days = total_days_remaining - (years * 365.25)
        months = int(remaining_days / 30.44)  # Average month length
        days = int(remaining_days - (months * 30.44))
        
        return {
            'years': years,
            'months': months,
            'days': days,
            'total_days': total_days_remaining
        }
    
    @staticmethod
    def get_sub_lord_for_cusp(cusp_longitude: float) -> str:
        """
        Get the sub-lord for a house cusp.
        
        This is a convenience method specifically for house cusps,
        which are critical in KP system for predictions.
        
        Args:
            cusp_longitude: Cusp longitude in degrees
            
        Returns:
            Name of the sub-lord planet
        """
        info = KPSubLordCalculator.get_sub_lord(cusp_longitude)
        return info.sub_lord
    
    @staticmethod
    def get_ruling_planets(longitude: float) -> dict:
        """
        Get all ruling planets for a position (KP ruling planet theory).
        
        In KP, predictions are made based on the combined influence of:
        - Star lord (nakshatra lord)
        - Sub lord
        - Sub-sub lord
        
        Args:
            longitude: Longitude in degrees
            
        Returns:
            Dictionary with star_lord, sub_lord, and sub_sub_lord
        """
        info = KPSubLordCalculator.get_sub_lord(longitude)
        
        return {
            'star_lord': info.star_lord,
            'sub_lord': info.sub_lord,
            'sub_sub_lord': info.sub_sub_lord,
            'nakshatra': info.nakshatra.name,
            'pada': info.nakshatra.pada
        }
    
    @staticmethod
    def is_promise_fulfilled(
        planet_longitude: float,
        house_cusp_longitude: float
    ) -> dict:
        """
        Check if a planet promises the significations of a house.
        
        In KP, a planet promises results if its sub-lord is connected
        to the house in question.
        
        Args:
            planet_longitude: Longitude of the planet
            house_cusp_longitude: Longitude of the house cusp
            
        Returns:
            Dictionary with promise analysis
        """
        planet_info = KPSubLordCalculator.get_sub_lord(planet_longitude)
        cusp_info = KPSubLordCalculator.get_sub_lord(house_cusp_longitude)
        
        # In KP, if planet's sub-lord matches cusp's star lord or sub-lord,
        # there's a connection
        connection = (
            planet_info.sub_lord == cusp_info.star_lord or
            planet_info.sub_lord == cusp_info.sub_lord or
            planet_info.star_lord == cusp_info.sub_lord
        )
        
        return {
            'promise_exists': connection,
            'planet_sub_lord': planet_info.sub_lord,
            'planet_star_lord': planet_info.star_lord,
            'cusp_sub_lord': cusp_info.sub_lord,
            'cusp_star_lord': cusp_info.star_lord,
            'reasoning': (
                f"Planet's sub-lord ({planet_info.sub_lord}) "
                f"{'is connected to' if connection else 'is not connected to'} "
                f"house cusp's rulers (star: {cusp_info.star_lord}, "
                f"sub: {cusp_info.sub_lord})"
            )
        }


# Convenience functions for direct access
def calculate_sub_lord(longitude: float) -> KPSubLordInfo:
    """Convenience wrapper for KPSubLordCalculator.get_sub_lord()"""
    return KPSubLordCalculator.get_sub_lord(longitude)


def get_ruling_planets(longitude: float) -> dict:
    """Convenience wrapper for KPSubLordCalculator.get_ruling_planets()"""
    return KPSubLordCalculator.get_ruling_planets(longitude)
