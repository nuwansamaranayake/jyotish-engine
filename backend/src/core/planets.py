"""
Planetary Calculations Module

This module handles calculations for planetary positions using Swiss Ephemeris.
Includes all 9 Vedic planets (Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu, Ketu).
"""

import swisseph as swe
from datetime import datetime
from typing import Dict, Tuple
import logging

logger = logging.getLogger(__name__)

# Swiss Ephemeris planet IDs
PLANET_IDS = {
    'Sun': swe.SUN,
    'Moon': swe.MOON,
    'Mars': swe.MARS,
    'Mercury': swe.MERCURY,
    'Jupiter': swe.JUPITER,
    'Venus': swe.VENUS,
    'Saturn': swe.SATURN,
    'Rahu': swe.TRUE_NODE,  # True North Node
    'Ketu': -1,  # Will be calculated as opposite of Rahu
}

# Vedic Rashi (Sign) names
RASHI_NAMES = [
    'Aries', 'Taurus', 'Gemini', 'Cancer', 
    'Leo', 'Virgo', 'Libra', 'Scorpio',
    'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
]

# Rashi lords
RASHI_LORDS = [
    'Mars', 'Venus', 'Mercury', 'Moon',
    'Sun', 'Mercury', 'Venus', 'Mars',
    'Jupiter', 'Saturn', 'Saturn', 'Jupiter'
]

# Nakshatra names
NAKSHATRA_NAMES = [
    'Ashwini', 'Bharani', 'Krittika', 'Rohini', 'Mrigashira', 'Ardra',
    'Punarvasu', 'Pushya', 'Ashlesha', 'Magha', 'Purva Phalguni', 'Uttara Phalguni',
    'Hasta', 'Chitra', 'Swati', 'Vishakha', 'Anuradha', 'Jyeshtha',
    'Mula', 'Purva Ashadha', 'Uttara Ashadha', 'Shravana', 'Dhanishta', 'Shatabhisha',
    'Purva Bhadrapada', 'Uttara Bhadrapada', 'Revati'
]

# Nakshatra lords (ruling planets)
NAKSHATRA_LORDS = [
    'Ketu', 'Venus', 'Sun', 'Moon', 'Mars', 'Rahu',
    'Jupiter', 'Saturn', 'Mercury', 'Ketu', 'Venus', 'Sun',
    'Moon', 'Mars', 'Rahu', 'Jupiter', 'Saturn', 'Mercury',
    'Ketu', 'Venus', 'Sun', 'Moon', 'Mars', 'Rahu',
    'Jupiter', 'Saturn', 'Mercury'
]


class PlanetCalculator:
    """
    Handles planetary position calculations using Swiss Ephemeris.
    """
    
    def __init__(self, ephemeris_path: str = None):
        """
        Initialize the planet calculator.
        
        Args:
            ephemeris_path: Path to Swiss Ephemeris data files (optional)
        """
        if ephemeris_path:
            swe.set_ephe_path(ephemeris_path)
        
        logger.info("PlanetCalculator initialized")
    
    def calculate_planet_position(
        self, 
        planet_name: str, 
        julian_day: float,
        ayanamsa_type: str = 'LAHIRI',
        flags: int = swe.FLG_SIDEREAL | swe.FLG_SPEED
    ) -> Dict:
        """
        Calculate the position of a planet.
        
        Args:
            planet_name: Name of the planet
            julian_day: Julian day number
            ayanamsa_type: Ayanamsa system to use
            flags: Swiss Ephemeris calculation flags
            
        Returns:
            Dictionary with planet position data
        """
        try:
            # Set ayanamsa
            ayanamsa_id = self._get_ayanamsa_id(ayanamsa_type)
            swe.set_sid_mode(ayanamsa_id)
            
            planet_id = PLANET_IDS.get(planet_name)
            
            if planet_name == 'Ketu':
                # Ketu is 180° opposite to Rahu
                rahu_data = swe.calc_ut(julian_day, PLANET_IDS['Rahu'], flags)
                longitude = (rahu_data[0][0] + 180) % 360
                latitude = -rahu_data[0][1]  # Opposite latitude
                speed = -rahu_data[0][3]  # Opposite speed
            else:
                planet_data = swe.calc_ut(julian_day, planet_id, flags)
                longitude = planet_data[0][0]
                latitude = planet_data[0][1]
                speed = planet_data[0][3]
            
            # Calculate rashi (sign) information
            rashi_info = self._calculate_rashi_info(longitude)
            
            # Calculate nakshatra information
            nakshatra_info = self._calculate_nakshatra_info(longitude)
            
            # Determine if retrograde (speed < 0, but Rahu/Ketu are always retrograde)
            is_retrograde = speed < 0
            
            # Calculate dignity (exaltation, debilitation, etc.)
            dignity = self._calculate_dignity(planet_name, longitude)
            
            # Check if combusted (only for planets near Sun)
            is_combusted = False
            if planet_name not in ['Sun', 'Rahu', 'Ketu']:
                is_combusted = self._is_combusted(planet_name, longitude, julian_day, flags)
            
            result = {
                'planet': planet_name,
                'longitude': longitude,  # Keep absolute for calculations
                'longitude_in_rashi': rashi_info['degrees_in_rashi'],  # 0-30° in rashi
                'latitude': latitude,
                'speed': speed,
                'is_retrograde': is_retrograde,
                'rashi': rashi_info,
                'nakshatra': nakshatra_info,
                'dignity': dignity,
                'is_combusted': is_combusted
            }
            
            logger.debug(f"Calculated position for {planet_name}: {longitude:.4f}°")
            return result
            
        except Exception as e:
            logger.error(f"Error calculating position for {planet_name}: {e}")
            raise
    
    def calculate_all_planets(
        self, 
        julian_day: float,
        ayanamsa_type: str = 'LAHIRI'
    ) -> Dict[str, Dict]:
        """
        Calculate positions for all Vedic planets.
        
        Args:
            julian_day: Julian day number
            ayanamsa_type: Ayanamsa system to use
            
        Returns:
            Dictionary mapping planet names to position data
        """
        planets = {}
        
        for planet_name in PLANET_IDS.keys():
            try:
                planets[planet_name] = self.calculate_planet_position(
                    planet_name, julian_day, ayanamsa_type
                )
            except Exception as e:
                logger.error(f"Failed to calculate {planet_name}: {e}")
                # Continue with other planets even if one fails
                
        return planets
    
    def _calculate_rashi_info(self, longitude: float) -> Dict:
        """Calculate rashi (sign) information from longitude."""
        rashi_number = int(longitude / 30)
        degrees_in_rashi = longitude % 30
        
        # Ensure rashi_number is within bounds
        rashi_number = min(rashi_number, 11)  # 0-11 for 12 rashis
        
        return {
            'rashi_number': rashi_number + 1,  # 1-indexed
            'rashi_name': RASHI_NAMES[rashi_number],
            'rashi_lord': RASHI_LORDS[rashi_number],
            'degrees_in_rashi': degrees_in_rashi
        }
    
    def _calculate_nakshatra_info(self, longitude: float) -> Dict:
        """Calculate nakshatra information from longitude."""
        # Each nakshatra is 13°20' (13.333...)
        nakshatra_span = 360 / 27
        nakshatra_number = int(longitude / nakshatra_span)
        degrees_in_nakshatra = longitude % nakshatra_span
        
        # Ensure nakshatra_number is within bounds
        nakshatra_number = min(nakshatra_number, 26)  # 0-26 for 27 nakshatras
        
        # Each nakshatra has 4 padas (quarters)
        pada = int(degrees_in_nakshatra / (nakshatra_span / 4)) + 1
        pada = min(pada, 4)  # Ensure pada is 1-4
        
        return {
            'number': nakshatra_number + 1,  # 1-indexed
            'name': NAKSHATRA_NAMES[nakshatra_number],
            'lord': NAKSHATRA_LORDS[nakshatra_number],
            'pada': pada,
            'degrees_in_nakshatra': degrees_in_nakshatra
        }
    
    def _calculate_dignity(self, planet_name: str, longitude: float) -> str:
        """
        Calculate planetary dignity (exaltation, debilitation, etc.).
        """
        # Exaltation and debilitation points
        exaltations = {
            'Sun': (10, 'Aries'),       # 10° Aries
            'Moon': (33, 'Taurus'),     # 3° Taurus
            'Mars': (298, 'Capricorn'), # 28° Capricorn
            'Mercury': (165, 'Virgo'),  # 15° Virgo
            'Jupiter': (95, 'Cancer'),  # 5° Cancer
            'Venus': (357, 'Pisces'),   # 27° Pisces
            'Saturn': (200, 'Libra'),   # 20° Libra
        }
        
        debilitations = {
            'Sun': (190, 'Libra'),      # 10° Libra
            'Moon': (213, 'Scorpio'),   # 3° Scorpio
            'Mars': (118, 'Cancer'),    # 28° Cancer
            'Mercury': (345, 'Pisces'), # 15° Pisces
            'Jupiter': (275, 'Capricorn'), # 5° Capricorn
            'Venus': (177, 'Virgo'),    # 27° Virgo
            'Saturn': (20, 'Aries'),    # 20° Aries
        }
        
        rashi_number = int(longitude / 30)
        
        # Check exaltation (within 5° orb)
        if planet_name in exaltations:
            exalt_degree, exalt_sign = exaltations[planet_name]
            if abs(longitude - exalt_degree) < 5:
                return 'Exalted'
        
        # Check debilitation (within 5° orb)
        if planet_name in debilitations:
            debil_degree, debil_sign = debilitations[planet_name]
            if abs(longitude - debil_degree) < 5:
                return 'Debilitated'
        
        # Check own sign
        rashi_lord = RASHI_LORDS[rashi_number]
        if planet_name == rashi_lord:
            return 'Own Sign'
        
        # Check moolatrikona (own sign with special dignity)
        moolatrikonas = {
            'Sun': (4, 'Leo'),
            'Moon': (3, 'Cancer'),
            'Mars': (0, 'Aries'),
            'Mercury': (5, 'Virgo'),
            'Jupiter': (8, 'Sagittarius'),
            'Venus': (6, 'Libra'),
            'Saturn': (10, 'Aquarius'),
        }
        
        if planet_name in moolatrikonas:
            mt_rashi_num, mt_sign = moolatrikonas[planet_name]
            if rashi_number == mt_rashi_num:
                return 'Moolatrikona'
        
        return 'Natural'
    
    def _is_combusted(
        self, 
        planet_name: str, 
        planet_longitude: float,
        julian_day: float,
        flags: int
    ) -> bool:
        """
        Check if a planet is combusted (too close to the Sun).
        """
        # Combustion orbs in degrees
        combustion_orbs = {
            'Moon': 12,
            'Mars': 17,
            'Mercury': 14,
            'Jupiter': 11,
            'Venus': 10,
            'Saturn': 15,
        }
        
        if planet_name not in combustion_orbs:
            return False
        
        # Get Sun's position
        sun_data = swe.calc_ut(julian_day, swe.SUN, flags)
        sun_longitude = sun_data[0][0]
        
        # Calculate angular distance
        distance = abs(planet_longitude - sun_longitude)
        if distance > 180:
            distance = 360 - distance
        
        return distance < combustion_orbs[planet_name]
    
    def _get_ayanamsa_id(self, ayanamsa_type: str) -> int:
        """Convert ayanamsa type string to Swiss Ephemeris constant."""
        ayanamsa_map = {
            'LAHIRI': swe.SIDM_LAHIRI,
            'RAMAN': swe.SIDM_RAMAN,
            'KRISHNAMURTI': swe.SIDM_KRISHNAMURTI,
            'YUKTESHWAR': swe.SIDM_YUKTESHWAR,
        }
        return ayanamsa_map.get(ayanamsa_type.upper(), swe.SIDM_LAHIRI)
    
    def calculate_positions(self, birth_datetime, latitude, longitude, timezone_name, ayanamsa="lahiri"):
        """Calculate positions method for comprehensive service compatibility."""
        # Convert datetime to Julian day via TimeTransformer
        from src.core.time_transformer import time_transformer
        julian_day = time_transformer.from_datetime(birth_datetime, timezone_name)
        
        # Calculate all planet positions
        positions = self.calculate_all_planets(julian_day, ayanamsa.upper())
        
        # Convert to format expected by service
        formatted_positions = {}
        for planet_name, planet_data in positions.items():
            formatted_positions[planet_name] = {
                'longitude': planet_data['longitude'],
                'longitude_in_rashi': planet_data['longitude_in_rashi'],
                'rashi': planet_data['rashi'],
                'nakshatra': planet_data['nakshatra'],
                'house': int(planet_data['longitude'] / 30) + 1,  # Simple house calculation
                'is_retrograde': planet_data['is_retrograde'],
                'dignity': planet_data['dignity']
            }
        
        return formatted_positions
    
    def __del__(self):
        """Cleanup Swiss Ephemeris resources."""
        swe.close()
