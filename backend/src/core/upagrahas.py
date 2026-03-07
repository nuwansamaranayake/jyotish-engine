"""
Upagrahas (Shadow Planets) Calculator Module

Calculates upagrahas (sub-planets/shadow points) used in Vedic astrology:
- Maandi (also called Mandi): Son of Saturn, represents obstacles and limitations
- Gulika (also called Gulik): Another son of Saturn, represents poison/disease

These are sensitive points calculated based on:
- Day of the week (Vara)
- Sunrise time
- Diurnal arc (time between sunrise and sunset)

Each weekday has a specific ruling period during the day when these upagrahas are active.
They are malefic in nature and their position shows areas of difficulty or caution.
"""

import swisseph as swe
import logging
from datetime import datetime
from typing import Dict
from .planets import RASHI_NAMES, RASHI_LORDS, NAKSHATRA_NAMES, NAKSHATRA_LORDS

logger = logging.getLogger(__name__)


class UpagrahCalculator:
    """
    Calculator for upagrahas (shadow planets) in Vedic astrology.
    """
    
    # Maandi/Gulika ruling periods for each weekday
    # Each weekday is divided into 8 parts, and Maandi rules a specific part
    # Format: {weekday: (maandi_part, gulika_part)} where parts are 0-7
    UPAGRAHA_PERIODS = {
        0: (7, 6),  # Monday: Maandi in 8th part, Gulika in 7th part
        1: (6, 5),  # Tuesday: Maandi in 7th part, Gulika in 6th part
        2: (5, 4),  # Wednesday: Maandi in 6th part, Gulika in 5th part
        3: (4, 3),  # Thursday: Maandi in 5th part, Gulika in 4th part
        4: (3, 2),  # Friday: Maandi in 4th part, Gulika in 3rd part
        5: (2, 1),  # Saturday: Maandi in 3rd part, Gulika in 2nd part
        6: (1, 0),  # Sunday: Maandi in 2nd part, Gulika in 1st part
    }
    
    def __init__(self):
        """Initialize the upagraha calculator."""
        logger.info("UpagrahCalculator initialized")
    
    def calculate_all_upagrahas(
        self,
        julian_day: float,
        latitude: float,
        longitude: float,
        ascendant: float,
        birth_datetime: datetime
    ) -> Dict:
        """
        Calculate all upagrahas (Maandi and Gulika).
        
        Args:
            julian_day: Julian day number
            latitude: Birth location latitude
            longitude: Birth location longitude
            ascendant: Ascendant longitude
            birth_datetime: Birth datetime object
            
        Returns:
            Dictionary containing Maandi and Gulika positions
        """
        try:
            # Get weekday (0=Monday, 6=Sunday)
            weekday = birth_datetime.weekday()
            
            # Calculate sunrise and sunset
            sunrise_jd = self._calculate_sunrise(julian_day, latitude, longitude)
            sunset_jd = self._calculate_sunset(julian_day, latitude, longitude)
            
            # Calculate Maandi
            maandi_longitude = self.calculate_maandi(
                julian_day, sunrise_jd, sunset_jd, ascendant, weekday
            )
            
            # Calculate Gulika
            gulika_longitude = self.calculate_gulika(
                julian_day, sunrise_jd, sunset_jd, ascendant, weekday
            )
            
            result = {
                'maandi': self._format_upagraha_data('Maandi', maandi_longitude),
                'gulika': self._format_upagraha_data('Gulika', gulika_longitude)
            }
            
            logger.info(f"Calculated upagrahas for {birth_datetime.strftime('%A')}")
            return result
            
        except Exception as e:
            logger.error(f"Error calculating upagrahas: {e}")
            raise
    
    def calculate_maandi(
        self,
        julian_day: float,
        sunrise_jd: float,
        sunset_jd: float,
        ascendant: float,
        weekday: int
    ) -> float:
        """
        Calculate Maandi (Mandi) position.
        
        Formula:
        1. Calculate day duration (sunset - sunrise)
        2. Divide day into 8 equal parts
        3. Find the ruling period for the weekday
        4. Calculate degrees elapsed from sunrise to that period
        5. Add to ascendant
        
        Args:
            julian_day: Birth Julian day
            sunrise_jd: Sunrise Julian day
            sunset_jd: Sunset Julian day
            ascendant: Ascendant longitude
            weekday: Weekday (0=Monday, 6=Sunday)
            
        Returns:
            Maandi longitude (0-360)
        """
        # Get Maandi period for this weekday
        maandi_period, _ = self.UPAGRAHA_PERIODS[weekday]
        
        # Calculate day duration in Julian days
        day_duration = sunset_jd - sunrise_jd
        
        # Divide day into 8 parts
        part_duration = day_duration / 8.0
        
        # Calculate time elapsed from sunrise to start of Maandi period
        time_to_maandi_start = part_duration * maandi_period
        
        # Calculate degrees (360° per day)
        degrees_elapsed = time_to_maandi_start * 360
        
        # Maandi position = Ascendant + degrees elapsed
        maandi_longitude = (ascendant + degrees_elapsed) % 360
        
        logger.debug(
            f"Maandi: {maandi_longitude:.4f}° "
            f"(Weekday: {weekday}, Period: {maandi_period}/8, "
            f"Day duration: {day_duration*24:.2f}h)"
        )
        return maandi_longitude
    
    def calculate_gulika(
        self,
        julian_day: float,
        sunrise_jd: float,
        sunset_jd: float,
        ascendant: float,
        weekday: int
    ) -> float:
        """
        Calculate Gulika (Gulik) position.
        
        Similar to Maandi but uses a different ruling period for each weekday.
        Gulika typically appears one period before Maandi.
        
        Args:
            julian_day: Birth Julian day
            sunrise_jd: Sunrise Julian day
            sunset_jd: Sunset Julian day
            ascendant: Ascendant longitude
            weekday: Weekday (0=Monday, 6=Sunday)
            
        Returns:
            Gulika longitude (0-360)
        """
        # Get Gulika period for this weekday
        _, gulika_period = self.UPAGRAHA_PERIODS[weekday]
        
        # Calculate day duration in Julian days
        day_duration = sunset_jd - sunrise_jd
        
        # Divide day into 8 parts
        part_duration = day_duration / 8.0
        
        # Calculate time elapsed from sunrise to start of Gulika period
        time_to_gulika_start = part_duration * gulika_period
        
        # Calculate degrees (360° per day)
        degrees_elapsed = time_to_gulika_start * 360
        
        # Gulika position = Ascendant + degrees elapsed
        gulika_longitude = (ascendant + degrees_elapsed) % 360
        
        logger.debug(
            f"Gulika: {gulika_longitude:.4f}° "
            f"(Weekday: {weekday}, Period: {gulika_period}/8, "
            f"Day duration: {day_duration*24:.2f}h)"
        )
        return gulika_longitude
    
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
            
            sunrise_jd = result[1][0]
            logger.debug(f"Sunrise JD: {sunrise_jd}")
            return sunrise_jd
            
        except Exception as e:
            logger.warning(f"Could not calculate precise sunrise: {e}")
            # Fallback: approximate sunrise at 6 AM local time
            return julian_day - (julian_day % 1) + 0.25
    
    def _calculate_sunset(self, julian_day: float, latitude: float, longitude: float) -> float:
        """
        Calculate sunset Julian day for a given location and date.
        
        Args:
            julian_day: Julian day number for the date
            latitude: Latitude in degrees
            longitude: Longitude in degrees
            
        Returns:
            Julian day number of sunset
        """
        try:
            result = swe.rise_trans(
                julian_day - 1,  # Start from previous day
                swe.SUN,
                longitude,
                latitude,
                0,  # pressure (0 = standard)
                0,  # temperature (0 = standard)
                0,  # atmospheric refraction
                swe.CALC_SET | swe.BIT_DISC_CENTER
            )
            
            sunset_jd = result[1][0]
            logger.debug(f"Sunset JD: {sunset_jd}")
            return sunset_jd
            
        except Exception as e:
            logger.warning(f"Could not calculate precise sunset: {e}")
            # Fallback: approximate sunset at 6 PM local time
            return julian_day - (julian_day % 1) + 0.75
    
    def _format_upagraha_data(self, name: str, longitude: float) -> Dict:
        """
        Format upagraha data with rashi and nakshatra information.
        
        Args:
            name: Name of the upagraha
            longitude: Longitude in degrees (0-360)
            
        Returns:
            Dictionary with formatted upagraha data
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
