"""
Special Lagnas Calculator Module

Calculates special lagnas (ascendant points) used in Vedic astrology:
- Bhava Lagna: Based on Moon and Sun positions
- Hora Lagna: Based on sunrise and elapsed time
- Ghati Lagna: Based on ghatis (24-minute periods) elapsed since sunrise
- Shree Lagna: Based on Moon's position
- Indu Lagna: Based on ascendant, Moon and specific divisional formula

These points provide additional insights into specific life areas:
- Bhava Lagna: Emotional responses, mental state
- Hora Lagna: Wealth and material resources
- Ghati Lagna: Strength and vitality timing
- Shree Lagna: Prosperity and fortune
- Indu Lagna: Wealth from father's side
"""

import swisseph as swe
import logging
from datetime import datetime, timedelta
from typing import Dict, Tuple
from .planets import RASHI_NAMES, RASHI_LORDS, NAKSHATRA_NAMES, NAKSHATRA_LORDS

logger = logging.getLogger(__name__)


class SpecialLagnaCalculator:
    """
    Calculator for special lagnas used in Vedic astrology.
    """
    
    def __init__(self):
        """Initialize the special lagna calculator."""
        logger.info("SpecialLagnaCalculator initialized")
    
    def calculate_all_special_lagnas(
        self,
        julian_day: float,
        latitude: float,
        longitude: float,
        ascendant: float,
        sun_longitude: float,
        moon_longitude: float,
        ayanamsa_type: str = 'LAHIRI'
    ) -> Dict:
        """
        Calculate all special lagnas.
        
        Args:
            julian_day: Julian day number
            latitude: Birth location latitude
            longitude: Birth location longitude
            ascendant: Ascendant longitude
            sun_longitude: Sun's sidereal longitude
            moon_longitude: Moon's sidereal longitude
            ayanamsa_type: Ayanamsa system
            
        Returns:
            Dictionary containing all special lagnas with their positions
        """
        try:
            # Calculate sunrise for the given location and date
            sunrise_jd = self._calculate_sunrise(julian_day, latitude, longitude)
            
            # Calculate Bhava Lagna
            bhava_lagna = self.calculate_bhava_lagna(sun_longitude, moon_longitude, ascendant)
            
            # Calculate Hora Lagna
            hora_lagna = self.calculate_hora_lagna(julian_day, sunrise_jd, ascendant)
            
            # Calculate Ghati Lagna
            ghati_lagna = self.calculate_ghati_lagna(julian_day, sunrise_jd, ascendant)
            
            # Calculate Shree Lagna
            shree_lagna = self.calculate_shree_lagna(moon_longitude, ascendant)
            
            # Calculate Indu Lagna
            indu_lagna = self.calculate_indu_lagna(ascendant, moon_longitude)
            
            result = {
                'bhava_lagna': self._format_lagna_data('Bhava Lagna', bhava_lagna),
                'hora_lagna': self._format_lagna_data('Hora Lagna', hora_lagna),
                'ghati_lagna': self._format_lagna_data('Ghati Lagna', ghati_lagna),
                'shree_lagna': self._format_lagna_data('Shree Lagna', shree_lagna),
                'indu_lagna': self._format_lagna_data('Indu Lagna', indu_lagna)
            }
            
            logger.info(f"Calculated all special lagnas")
            return result
            
        except Exception as e:
            logger.error(f"Error calculating special lagnas: {e}")
            raise
    
    def calculate_bhava_lagna(self, sun_longitude: float, moon_longitude: float, ascendant: float) -> float:
        """
        Calculate Bhava Lagna (Emotional/Mental Ascendant).
        
        Formula: Ascendant + (Moon - Sun)
        This represents the emotional and mental responses of the native.
        
        Args:
            sun_longitude: Sun's sidereal longitude
            moon_longitude: Moon's sidereal longitude
            ascendant: Ascendant longitude
            
        Returns:
            Bhava Lagna longitude (0-360)
        """
        # Calculate the difference between Moon and Sun
        moon_sun_diff = moon_longitude - sun_longitude
        
        # Normalize to 0-360 range
        if moon_sun_diff < 0:
            moon_sun_diff += 360
        
        # Add to ascendant
        bhava_lagna = (ascendant + moon_sun_diff) % 360
        
        logger.debug(f"Bhava Lagna: {bhava_lagna:.4f}° (Asc={ascendant:.2f}° + (Moon={moon_longitude:.2f}° - Sun={sun_longitude:.2f}°))")
        return bhava_lagna
    
    def calculate_hora_lagna(self, julian_day: float, sunrise_jd: float, ascendant: float) -> float:
        """
        Calculate Hora Lagna (Wealth Ascendant).
        
        Formula: Ascendant + (Hours elapsed since sunrise × 15°)
        Each hora (hour) moves the lagna by 15 degrees (one sign = 2 hours).
        
        Args:
            julian_day: Birth Julian day
            sunrise_jd: Sunrise Julian day
            ascendant: Ascendant longitude
            
        Returns:
            Hora Lagna longitude (0-360)
        """
        # Calculate hours elapsed since sunrise
        hours_elapsed = (julian_day - sunrise_jd) * 24
        
        # Each hora is 15 degrees (360° / 24 hours)
        hora_degrees = hours_elapsed * 15
        
        # Add to ascendant and normalize
        hora_lagna = (ascendant + hora_degrees) % 360
        
        logger.debug(f"Hora Lagna: {hora_lagna:.4f}° (Hours since sunrise: {hours_elapsed:.2f})")
        return hora_lagna
    
    def calculate_ghati_lagna(self, julian_day: float, sunrise_jd: float, ascendant: float) -> float:
        """
        Calculate Ghati Lagna (Strength/Vitality Ascendant).
        
        Formula: Ascendant + (Ghatis elapsed since sunrise × 6°)
        One ghati = 24 minutes, 60 ghatis = 1 day
        Each ghati moves the lagna by 6 degrees (360° / 60 ghatis).
        
        Args:
            julian_day: Birth Julian day
            sunrise_jd: Sunrise Julian day
            ascendant: Ascendant longitude
            
        Returns:
            Ghati Lagna longitude (0-360)
        """
        # Calculate time elapsed since sunrise in days
        days_elapsed = julian_day - sunrise_jd
        
        # Convert to ghatis (60 ghatis per day)
        ghatis_elapsed = days_elapsed * 60
        
        # Each ghati is 6 degrees (360° / 60 ghatis)
        ghati_degrees = ghatis_elapsed * 6
        
        # Add to ascendant and normalize
        ghati_lagna = (ascendant + ghati_degrees) % 360
        
        logger.debug(f"Ghati Lagna: {ghati_lagna:.4f}° (Ghatis since sunrise: {ghatis_elapsed:.2f})")
        return ghati_lagna
    
    def calculate_shree_lagna(self, moon_longitude: float, ascendant: float) -> float:
        """
        Calculate Shree Lagna (Prosperity/Fortune Ascendant).
        
        Formula: 
        - If Moon is in odd sign: Same as Moon's sign start
        - If Moon is in even sign: Count from Moon's sign
        
        Classical formula: When Moon is waxing, add Moon's degrees to Ascendant.
        Simplified: Ascendant + Moon's longitude - (Moon's sign × 30)
        
        Args:
            moon_longitude: Moon's sidereal longitude
            ascendant: Ascendant longitude
            
        Returns:
            Shree Lagna longitude (0-360)
        """
        # Get Moon's sign number (0-11)
        moon_sign = int(moon_longitude / 30)
        
        # Get Moon's degrees within sign
        moon_degrees_in_sign = moon_longitude % 30
        
        # Classical method: Add Moon's position in sign to Ascendant
        shree_lagna = (ascendant + moon_degrees_in_sign) % 360
        
        logger.debug(f"Shree Lagna: {shree_lagna:.4f}° (Based on Moon at {moon_longitude:.2f}°)")
        return shree_lagna
    
    def calculate_indu_lagna(self, ascendant: float, moon_longitude: float) -> float:
        """
        Calculate Indu Lagna (Wealth from Father Ascendant).
        
        This is a complex calculation based on:
        1. The 9th house lord from Lagna (father's house)
        2. The 9th house lord from Moon
        3. Navamsa positions
        
        Simplified formula used here:
        Indu = Ascendant + (9th house position) + Moon's navamsa lord position
        
        Classical formula involves D9 (Navamsa) of 9th lord from Lagna and Moon.
        
        Args:
            ascendant: Ascendant longitude
            moon_longitude: Moon's sidereal longitude
            
        Returns:
            Indu Lagna longitude (0-360)
        """
        # Get ascendant sign
        asc_sign = int(ascendant / 30)
        
        # 9th house from ascendant (count 8 signs forward)
        ninth_house_sign = (asc_sign + 8) % 12
        
        # 9th house cusp in degrees
        ninth_house_cusp = ninth_house_sign * 30
        
        # Get Moon's navamsa position
        # Each sign is divided into 9 navamsas of 3°20' each
        navamsa_number = int((moon_longitude % 30) / (30/9))
        
        # Moon's sign influences starting point
        moon_sign = int(moon_longitude / 30)
        is_odd_sign = (moon_sign % 2) == 0  # 0-indexed, so even index = odd sign
        
        # Calculate navamsa sign based on Moon's rashi
        if is_odd_sign:  # Movable signs start from same sign
            navamsa_sign = (moon_sign + navamsa_number) % 12
        else:  # Fixed/Dual signs have different starting points
            # For even signs, navamsa starts from 9th
            navamsa_sign = (moon_sign + 8 + navamsa_number) % 12
        
        # Indu Lagna formula
        indu_lagna = (ascendant + ninth_house_cusp + (navamsa_sign * 30)) % 360
        
        logger.debug(f"Indu Lagna: {indu_lagna:.4f}° (9th house: {ninth_house_cusp}°, Moon navamsa: {navamsa_sign})")
        return indu_lagna
    
    def _calculate_sunrise(self, julian_day: float, latitude: float, longitude: float) -> float:
        """
        Calculate sunrise Julian day for a given location and date.
        
        Args:
            julian_day: Julian day number for the date
            latitude: Latitude in degrees
            longitude: Longitude in degrees
            
        Returns:
            Julian day number of sunrise
        """
        try:
            # Use Swiss Ephemeris to calculate sunrise
            # Flag for sunrise calculation
            result = swe.rise_trans(
                julian_day - 1,  # Start from previous day
                swe.SUN,
                longitude,
                latitude,
                0,  # pressure (0 = standard)
                0,  # temperature (0 = standard)
                0,  # atmospheric refraction
                swe.CALC_RISE | swe.BIT_DISC_CENTER
            )
            
            sunrise_jd = result[1][0]  # Get the rise time
            
            logger.debug(f"Sunrise JD: {sunrise_jd}")
            return sunrise_jd
            
        except Exception as e:
            logger.warning(f"Could not calculate precise sunrise, using approximation: {e}")
            # Fallback: approximate sunrise at 6 AM local time
            return julian_day - (julian_day % 1) + 0.25  # Approximate 6 AM
    
    def _format_lagna_data(self, name: str, longitude: float) -> Dict:
        """
        Format lagna data with rashi and nakshatra information.
        
        Args:
            name: Name of the lagna
            longitude: Longitude in degrees (0-360)
            
        Returns:
            Dictionary with formatted lagna data
        """
        # Calculate rashi information
        rashi_number = int(longitude / 30)
        degrees_in_rashi = longitude % 30
        
        # Ensure rashi_number is within bounds
        rashi_number = min(rashi_number, 11)
        
        # Calculate nakshatra information
        nakshatra_span = 360 / 27
        nakshatra_number = int(longitude / nakshatra_span)
        degrees_in_nakshatra = longitude % nakshatra_span
        pada = int(degrees_in_nakshatra / (nakshatra_span / 4)) + 1
        
        # Ensure within bounds
        nakshatra_number = min(nakshatra_number, 26)
        pada = min(pada, 4)
        
        return {
            'name': name,
            'longitude': longitude,
            'longitude_in_rashi': degrees_in_rashi,
            'rashi': {
                'rashi_number': rashi_number + 1,
                'rashi_name': RASHI_NAMES[rashi_number],
                'rashi_lord': RASHI_LORDS[rashi_number],
                'degrees_in_rashi': degrees_in_rashi
            },
            'nakshatra': {
                'number': nakshatra_number + 1,
                'name': NAKSHATRA_NAMES[nakshatra_number],
                'lord': NAKSHATRA_LORDS[nakshatra_number],
                'pada': pada,
                'degrees_in_nakshatra': degrees_in_nakshatra
            }
        }
