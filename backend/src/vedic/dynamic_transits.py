"""
Dynamic Transit Calculator for Vedic Astrology

Provides on-demand, flexible transit calculations with:
- Arbitrary date ranges
- Selective planet/house filtering
- Multiple granularity levels (daily, weekly, monthly)
- AI-optimized output formats
- Caching support
"""

from typing import Dict, List, Any, Optional, Set, Tuple
from datetime import datetime, timedelta
from enum import Enum
import logging
import swisseph as swe
from collections import defaultdict

logger = logging.getLogger(__name__)


class Granularity(str, Enum):
    """Transit calculation granularity levels."""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    HOURLY = "hourly"


class AspectType(str, Enum):
    """Vedic aspect types."""
    CONJUNCTION = "conjunction"  # 0°
    SEXTILE = "sextile"  # 60°
    SQUARE = "square"  # 90°
    TRINE = "trine"  # 120°
    OPPOSITION = "opposition"  # 180°
    SEVENTH_HOUSE = "7th_house"  # Full 7th aspect (Vedic)
    FIFTH_HOUSE = "5th_house"  # 5th aspect (Mars, Jupiter, Saturn)
    NINTH_HOUSE = "9th_house"  # 9th aspect (Mars, Jupiter, Saturn)
    FOURTH_HOUSE = "4th_house"  # 4th aspect (Mars, Saturn)
    EIGHTH_HOUSE = "8th_house"  # 8th aspect (Mars, Saturn)
    TENTH_HOUSE = "10th_house"  # 10th aspect (Jupiter, Saturn)


class DynamicTransitCalculator:
    """
    Advanced transit calculator with flexible query capabilities.
    
    Supports:
    - Date range queries
    - Planet/house filtering
    - Multiple ayanamsa systems
    - Variable granularity
    - Aspect detection
    - Sign ingress tracking
    """
    
    # Planet identifiers
    PLANETS = {
        'Sun': swe.SUN,
        'Moon': swe.MOON,
        'Mars': swe.MARS,
        'Mercury': swe.MERCURY,
        'Jupiter': swe.JUPITER,
        'Venus': swe.VENUS,
        'Saturn': swe.SATURN,
        'Rahu': swe.MEAN_NODE,  # North Node
        'Ketu': swe.MEAN_NODE   # South Node (180° from Rahu)
    }
    
    # Ayanamsa systems
    AYANAMSA_SYSTEMS = {
        'Lahiri': swe.SIDM_LAHIRI,
        'Raman': swe.SIDM_RAMAN,
        'Krishnamurti': swe.SIDM_KRISHNAMURTI,
        'Yukteshwar': swe.SIDM_YUKTESHWAR,
        'True_Chitrapaksha': swe.SIDM_TRUE_CITRA,
        'True_Pushya': swe.SIDM_TRUE_PUSHYA
    }
    
    # Zodiac signs
    SIGNS = [
        'Aries', 'Taurus', 'Gemini', 'Cancer',
        'Leo', 'Virgo', 'Libra', 'Scorpio',
        'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
    ]
    
    # Nakshatras
    NAKSHATRAS = [
        'Ashwini', 'Bharani', 'Krittika', 'Rohini', 'Mrigashira', 'Ardra',
        'Punarvasu', 'Pushya', 'Ashlesha', 'Magha', 'Purva Phalguni',
        'Uttara Phalguni', 'Hasta', 'Chitra', 'Swati', 'Vishakha',
        'Anuradha', 'Jyeshtha', 'Mula', 'Purva Ashadha', 'Uttara Ashadha',
        'Shravana', 'Dhanishta', 'Shatabhisha', 'Purva Bhadrapada',
        'Uttara Bhadrapada', 'Revati'
    ]
    
    # Vedic aspects configuration
    VEDIC_ASPECTS = {
        'Sun': [7],  # 7th house aspect
        'Moon': [7],
        'Mars': [4, 7, 8],  # Special aspects
        'Mercury': [7],
        'Jupiter': [5, 7, 9],  # Special aspects
        'Venus': [7],
        'Saturn': [3, 7, 10],  # Special aspects
        'Rahu': [5, 7, 9],
        'Ketu': [5, 7, 9]
    }
    
    # Aspect orbs (in degrees)
    ASPECT_ORBS = {
        'conjunction': 8,
        'opposition': 8,
        'trine': 6,
        'square': 6,
        'sextile': 4,
        'vedic_aspect': 5  # For 3rd, 4th, 5th, 8th, 9th, 10th house aspects
    }
    
    def __init__(self, ephemeris_path: str = None, ayanamsa: str = 'Lahiri'):
        """
        Initialize dynamic transit calculator.
        
        Args:
            ephemeris_path: Path to Swiss Ephemeris files
            ayanamsa: Ayanamsa system to use
        """
        if ephemeris_path:
            swe.set_ephe_path(ephemeris_path)
        
        # Set ayanamsa
        self.ayanamsa = ayanamsa
        ayanamsa_id = self.AYANAMSA_SYSTEMS.get(ayanamsa, swe.SIDM_LAHIRI)
        swe.set_sid_mode(ayanamsa_id)
        
        logger.info(f"DynamicTransitCalculator initialized with ayanamsa: {ayanamsa}")
    
    def calculate_transits(
        self,
        from_date: datetime,
        to_date: datetime,
        natal_positions: Dict[str, float],
        natal_houses: List[float],
        planets: Optional[List[str]] = None,
        houses: Optional[List[int]] = None,
        granularity: Granularity = Granularity.DAILY,
        include_aspects: bool = True,
        include_nakshatras: bool = False,
        aspect_orb_multiplier: float = 1.0
    ) -> Dict[str, Any]:
        """
        Calculate transits for a date range with flexible filtering.
        
        Args:
            from_date: Start date
            to_date: End date
            natal_positions: Natal planetary longitudes (degrees)
            natal_houses: Natal house cusps (12 values)
            planets: List of planets to track (None = all)
            houses: List of houses to focus on (None = all)
            granularity: Calculation frequency
            include_aspects: Whether to calculate aspects
            include_nakshatras: Whether to include nakshatra info
            aspect_orb_multiplier: Multiplier for aspect orbs (default 1.0)
            
        Returns:
            Dictionary with transit data, aspects, and interpretations
        """
        if planets is None:
            planets = list(self.PLANETS.keys())
        
        if houses is None:
            houses = list(range(1, 13))
        
        # Validate inputs
        if from_date >= to_date:
            raise ValueError("from_date must be before to_date")
        
        if not natal_positions or not natal_houses:
            raise ValueError("Natal positions and houses are required")
        
        # Calculate step size based on granularity
        step_days = self._get_step_days(granularity)
        
        # Calculate transits
        transit_data = []
        current_date = from_date
        
        while current_date <= to_date:
            try:
                daily_transit = self._calculate_single_transit(
                    current_date,
                    natal_positions,
                    natal_houses,
                    planets,
                    houses,
                    include_aspects,
                    include_nakshatras,
                    aspect_orb_multiplier
                )
                transit_data.append(daily_transit)
                
            except Exception as e:
                logger.warning(f"Failed to calculate transit for {current_date}: {e}")
            
            current_date += timedelta(days=step_days)
        
        # Detect sign changes and major events
        events = self._detect_events(transit_data, planets)
        
        # Generate summary
        summary = self._generate_summary(transit_data, events)
        
        return {
            'metadata': {
                'from_date': from_date.strftime('%Y-%m-%d'),
                'to_date': to_date.strftime('%Y-%m-%d'),
                'ayanamsa': self.ayanamsa,
                'granularity': granularity.value,
                'planets_tracked': planets,
                'houses_focused': houses
            },
            'transits': transit_data,
            'events': events,
            'summary': summary
        }
    
    def _calculate_single_transit(
        self,
        date: datetime,
        natal_positions: Dict[str, float],
        natal_houses: List[float],
        planets: List[str],
        houses: List[int],
        include_aspects: bool,
        include_nakshatras: bool,
        aspect_orb_multiplier: float
    ) -> Dict[str, Any]:
        """Calculate transit for a single date."""
        julian_day = swe.julday(date.year, date.month, date.day,
                               date.hour + date.minute / 60.0)
        
        transit_positions = {}
        transit_info = []
        
        for planet_name in planets:
            planet_id = self.PLANETS[planet_name]
            
            try:
                # Calculate position
                if planet_name == 'Ketu':
                    # Ketu is 180° from Rahu
                    rahu_result = swe.calc_ut(julian_day, swe.MEAN_NODE, swe.FLG_SIDEREAL)
                    longitude = (rahu_result[0][0] + 180) % 360
                    speed = -rahu_result[0][3]
                else:
                    result = swe.calc_ut(julian_day, planet_id, swe.FLG_SIDEREAL)
                    longitude = result[0][0]
                    speed = result[0][3]
                
                transit_positions[planet_name] = longitude
                
                # Determine sign and house
                sign_index = int(longitude / 30)
                sign_name = self.SIGNS[sign_index]
                degrees_in_sign = longitude % 30
                
                # Find house
                house_number = self._find_house(longitude, natal_houses)
                
                # Skip if house not in focus list
                if house_number not in houses:
                    continue
                
                # Build transit info
                info = {
                    'date': date.strftime('%Y-%m-%d'),
                    'planet': planet_name,
                    'longitude': round(longitude, 4),
                    'sign': sign_name,
                    'sign_index': sign_index + 1,
                    'degrees_in_sign': round(degrees_in_sign, 4),
                    'house': house_number,
                    'is_retrograde': speed < 0,
                    'speed': round(speed, 6)
                }
                
                # Add nakshatra if requested
                if include_nakshatras:
                    nakshatra_index = int(longitude / (360/27))
                    pada = int((longitude % (360/27)) / (360/27/4)) + 1
                    info['nakshatra'] = {
                        'name': self.NAKSHATRAS[nakshatra_index],
                        'number': nakshatra_index + 1,
                        'pada': pada
                    }
                
                transit_info.append(info)
                
            except Exception as e:
                logger.error(f"Failed to calculate {planet_name} position: {e}")
        
        result = {
            'date': date.strftime('%Y-%m-%d'),
            'planets': transit_info
        }
        
        # Calculate aspects if requested
        if include_aspects:
            aspects = self._calculate_aspects(
                transit_positions,
                natal_positions,
                aspect_orb_multiplier
            )
            result['aspects'] = aspects
        
        return result
    
    def _calculate_aspects(
        self,
        transit_positions: Dict[str, float],
        natal_positions: Dict[str, float],
        orb_multiplier: float
    ) -> List[Dict[str, Any]]:
        """Calculate aspects between transiting and natal planets."""
        aspects = []
        
        for transit_planet, transit_lon in transit_positions.items():
            for natal_planet, natal_lon in natal_positions.items():
                # Calculate angular distance
                diff = abs(transit_lon - natal_lon)
                if diff > 180:
                    diff = 360 - diff
                
                # Check for aspects
                aspect_found = None
                orb = None
                
                # Conjunction (0°)
                if diff <= self.ASPECT_ORBS['conjunction'] * orb_multiplier:
                    aspect_found = AspectType.CONJUNCTION
                    orb = diff
                
                # Opposition (180°)
                elif abs(diff - 180) <= self.ASPECT_ORBS['opposition'] * orb_multiplier:
                    aspect_found = AspectType.OPPOSITION
                    orb = abs(diff - 180)
                
                # Trine (120°)
                elif abs(diff - 120) <= self.ASPECT_ORBS['trine'] * orb_multiplier:
                    aspect_found = AspectType.TRINE
                    orb = abs(diff - 120)
                
                # Square (90°)
                elif abs(diff - 90) <= self.ASPECT_ORBS['square'] * orb_multiplier:
                    aspect_found = AspectType.SQUARE
                    orb = abs(diff - 90)
                
                # Sextile (60°)
                elif abs(diff - 60) <= self.ASPECT_ORBS['sextile'] * orb_multiplier:
                    aspect_found = AspectType.SEXTILE
                    orb = abs(diff - 60)
                
                if aspect_found:
                    aspects.append({
                        'transiting_planet': transit_planet,
                        'natal_planet': natal_planet,
                        'aspect_type': aspect_found.value,
                        'orb': round(orb, 2),
                        'is_applying': True,  # Would need previous position to determine
                        'strength': self._rate_aspect_strength(orb, aspect_found)
                    })
        
        return aspects
    
    def _find_house(self, longitude: float, house_cusps: List[float]) -> int:
        """Determine which house a longitude falls in."""
        for i in range(12):
            cusp = house_cusps[i]
            next_cusp = house_cusps[(i + 1) % 12]
            
            # Handle wrap-around at 360°
            if next_cusp < cusp:
                if longitude >= cusp or longitude < next_cusp:
                    return i + 1
            else:
                if cusp <= longitude < next_cusp:
                    return i + 1
        
        return 1  # Default to 1st house
    
    def _get_step_days(self, granularity: Granularity) -> float:
        """Get step size in days based on granularity."""
        steps = {
            Granularity.HOURLY: 1/24,
            Granularity.DAILY: 1,
            Granularity.WEEKLY: 7,
            Granularity.MONTHLY: 30
        }
        return steps.get(granularity, 1)
    
    def _rate_aspect_strength(self, orb: float, aspect_type: AspectType) -> str:
        """Rate the strength of an aspect based on orb."""
        if orb <= 1:
            return 'very_strong'
        elif orb <= 3:
            return 'strong'
        elif orb <= 5:
            return 'moderate'
        else:
            return 'weak'
    
    def _detect_events(
        self,
        transit_data: List[Dict[str, Any]],
        planets: List[str]
    ) -> List[Dict[str, Any]]:
        """Detect significant events like sign changes."""
        events = []
        
        if len(transit_data) < 2:
            return events
        
        for i in range(1, len(transit_data)):
            prev_transits = {p['planet']: p for p in transit_data[i-1]['planets']}
            curr_transits = {p['planet']: p for p in transit_data[i]['planets']}
            
            for planet in planets:
                if planet in prev_transits and planet in curr_transits:
                    prev_sign = prev_transits[planet]['sign']
                    curr_sign = curr_transits[planet]['sign']
                    
                    if prev_sign != curr_sign:
                        events.append({
                            'date': transit_data[i]['date'],
                            'event_type': 'sign_change',
                            'planet': planet,
                            'from_sign': prev_sign,
                            'to_sign': curr_sign,
                            'significance': 'high' if planet in ['Saturn', 'Jupiter', 'Rahu', 'Ketu'] else 'medium'
                        })
        
        return events
    
    def _generate_summary(
        self,
        transit_data: List[Dict[str, Any]],
        events: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Generate summary statistics."""
        return {
            'total_snapshots': len(transit_data),
            'total_events': len(events),
            'sign_changes': len([e for e in events if e['event_type'] == 'sign_change']),
            'date_range': {
                'start': transit_data[0]['date'] if transit_data else None,
                'end': transit_data[-1]['date'] if transit_data else None
            }
        }
