"""
Swiss Ephemeris Wrapper with Historical Timezone Support

This module wraps the Swiss Ephemeris library (pyswisseph) and provides
accurate historical timezone handling using pytz.

Key Features:
- Automatic historical timezone offset detection
- Handles timezone changes (e.g., Sri Lanka UTC+6:00 period 1996-2006)
- Julian day number calculations with timezone awareness
- Swiss Ephemeris path configuration
"""

import swisseph as swe
import pytz
from datetime import datetime, timezone, timedelta
from typing import Optional
import logging
from pathlib import Path
import re
from src.config.settings import settings

logger = logging.getLogger(__name__)


class EphemerisEngine:
    """Swiss Ephemeris wrapper with timezone intelligence."""
    
    def __init__(self, ephemeris_path: Optional[str] = None):
        """
        Initialize ephemeris engine.
        
        Args:
            ephemeris_path: Path to Swiss Ephemeris data files
        """
        # Fallback to configured path if none provided
        if not ephemeris_path:
            ephemeris_path = settings.ephemeris_path

        swe.set_ephe_path(ephemeris_path)
        logger.info(f"Ephemeris path set to: {ephemeris_path}")
        
        # Verify ephemeris files exist
        if ephemeris_path and Path(ephemeris_path).exists():
            logger.info("Ephemeris files verified")
        else:
            logger.warning("Ephemeris path not found or not set")
    
    def _parse_utc_offset(self, timezone_str: str) -> Optional[timezone]:
        """
        Parse UTC offset format (e.g., 'UTC+5', 'UTC+5:30', 'UTC-8') to timezone object.
        
        Args:
            timezone_str: UTC offset string
            
        Returns:
            timezone object or None if not a UTC offset format
        """
        # Match patterns like: UTC+5, UTC+5:30, UTC-8, UTC-8:00
        pattern = r'^UTC([+-])(\d{1,2})(?::(\d{2}))?$'
        match = re.match(pattern, timezone_str, re.IGNORECASE)
        
        if match:
            sign = match.group(1)
            hours = int(match.group(2))
            minutes = int(match.group(3)) if match.group(3) else 0
            
            total_minutes = hours * 60 + minutes
            if sign == '-':
                total_minutes = -total_minutes
            
            logger.info(f"Parsed UTC offset: {timezone_str} -> {total_minutes} minutes")
            return timezone(timedelta(minutes=total_minutes))
        
        return None
    
    def datetime_to_julian(
        self,
        dt: datetime,
        timezone_str: str,
        use_local_time: bool = True
    ) -> float:
        """
        Convert datetime to Julian day number with timezone support.

        Delegates to TimeTransformer (single point of timezone handling).
        Uses zoneinfo (IANA database) for DST, half-hour offsets, and
        historical timezone changes.

        Args:
            dt: Naive datetime object (without timezone info)
            timezone_str: IANA timezone name (e.g., 'Asia/Colombo')
            use_local_time: If True, treat dt as local time in given timezone

        Returns:
            Julian day number (float)
        """
        from src.core.time_transformer import time_transformer

        if not use_local_time:
            # dt is already UTC — convert directly
            return time_transformer.utc_to_julian_day(dt)

        return time_transformer.from_datetime(dt, timezone_str)
    
    def get_historical_offset(self, dt: datetime, timezone_str: str) -> float:
        """
        Get the historical UTC offset for a specific datetime and timezone.
        
        Useful for logging and debugging timezone issues.
        
        Args:
            dt: Naive datetime
            timezone_str: IANA timezone name
        
        Returns:
            UTC offset in hours (e.g., 5.5 for UTC+5:30, 6.0 for UTC+6:00)
        """
        try:
            tz = pytz.timezone(timezone_str)
            dt_local = tz.localize(dt)
            offset = dt_local.utcoffset()
            offset_hours = offset.total_seconds() / 3600
            return offset_hours
        except Exception as e:
            logger.error(f"Error getting historical offset: {e}")
            return 0.0
    
    def set_ayanamsa(self, ayanamsa_type: str = "LAHIRI"):
        """
        Set the ayanamsa (precession correction) type.
        
        Args:
            ayanamsa_type: One of LAHIRI, RAMAN, KRISHNAMURTI, YUKTESHWAR
        """
        ayanamsa_map = {
            "LAHIRI": swe.SIDM_LAHIRI,
            "RAMAN": swe.SIDM_RAMAN,
            "KRISHNAMURTI": swe.SIDM_KRISHNAMURTI,
            "YUKTESHWAR": swe.SIDM_YUKTESHWAR,
        }
        
        ayanamsa_id = ayanamsa_map.get(ayanamsa_type.upper(), swe.SIDM_LAHIRI)
        swe.set_sid_mode(ayanamsa_id)
        logger.info(f"Ayanamsa set to: {ayanamsa_type}")
    
    def get_planet_position(
        self,
        julian_day: float,
        planet: int,
        flags: int = swe.FLG_SWIEPH | swe.FLG_SIDEREAL
    ) -> tuple:
        """
        Get planetary position for given Julian day.
        
        Args:
            julian_day: Julian day number
            planet: Planet ID (swe.SUN, swe.MOON, etc.)
            flags: Calculation flags
        
        Returns:
            Tuple of (longitude, latitude, distance, speed_long, speed_lat, speed_dist)
        """
        try:
            result = swe.calc_ut(julian_day, planet, flags)
            return result[0]  # Returns tuple of 6 values
        except Exception as e:
            logger.error(f"Error calculating planet position: {e}")
            raise
    
    def close(self):
        """Clean up Swiss Ephemeris resources."""
        swe.close()
        logger.info("Ephemeris engine closed")


# Global instance (can be configured via settings)
_ephemeris_engine: Optional[EphemerisEngine] = None


def get_ephemeris_engine(ephemeris_path: Optional[str] = None) -> EphemerisEngine:
    """
    Get or create global ephemeris engine instance.
    
    Args:
        ephemeris_path: Path to ephemeris files (only used on first call)
    
    Returns:
        EphemerisEngine instance
    """
    global _ephemeris_engine
    
    if _ephemeris_engine is None:
        _ephemeris_engine = EphemerisEngine(ephemeris_path)
    
    return _ephemeris_engine
