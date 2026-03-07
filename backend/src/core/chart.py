"""
Birth Chart Model

This module defines the Chart class which integrates ephemeris, planets, and houses
to generate complete Vedic astrology birth charts.
"""

from datetime import datetime
from typing import Dict, Optional
import swisseph as swe
import logging
import uuid

from .ephemeris import EphemerisEngine
from .planets import PlanetCalculator, RASHI_NAMES, RASHI_LORDS
from .dashas import VimshottariDasha
from .divisional_charts import DivisionalChartCalculator
from .special_lagnas import SpecialLagnaCalculator
from .upagrahas import UpagrahCalculator

logger = logging.getLogger(__name__)


class Chart:
    """
    Represents a complete Vedic astrology birth chart.
    
    Includes planetary positions, houses, ascendant, and related calculations.
    """
    
    def __init__(
        self,
        birth_datetime: datetime,
        latitude: float,
        longitude: float,
        timezone: str,
        location_name: str = "",
        ayanamsa_type: str = "LAHIRI",
        house_system: str = "W",  # W = Whole Sign houses (Vedic default)
        name: str = ""
    ):
        """
        Initialize a birth chart.
        
        Args:
            birth_datetime: Birth datetime in UTC
            latitude: Birth location latitude
            longitude: Birth location longitude
            timezone: IANA timezone identifier
            location_name: Name of birth location
            ayanamsa_type: Ayanamsa system (LAHIRI, RAMAN, etc.)
            house_system: House system (W=Whole Sign, E=Equal, P=Placidus)
            name: Person's name
        """
        self.chart_id = str(uuid.uuid4())
        self.name = name
        self.birth_datetime = birth_datetime
        self.latitude = latitude
        self.longitude = longitude
        self.timezone = timezone
        self.location_name = location_name
        self.ayanamsa_type = ayanamsa_type.upper()
        self.house_system = house_system.upper()
        
        # Calculators
        self.ephemeris_calc = EphemerisEngine()
        self.planet_calc = PlanetCalculator()
        self.dasha_calc = None  # Will be initialized after Moon position is calculated
        self.divisional_calc = DivisionalChartCalculator()
        self.special_lagna_calc = SpecialLagnaCalculator()
        self.upagraha_calc = UpagrahCalculator()
        
        # Chart data (will be calculated)
        self.julian_day: Optional[float] = None
        self.ascendant: Optional[float] = None
        self.mc: Optional[float] = None  # Midheaven
        self.planetary_positions: Dict = {}
        self.houses: Dict = {}
        self.special_lagnas: Dict = {}  # Special lagnas (Bhava, Hora, Ghati, etc.)
        self.upagrahas: Dict = {}  # Upagrahas (Maandi, Gulika)
        self.calculated_at: Optional[datetime] = None
        
        logger.info(f"Chart initialized for {name or 'unnamed'} at {location_name}")
    
    def calculate(self) -> Dict:
        """
        Perform all chart calculations.
        
        Returns:
            Complete chart data as dictionary
        """
        try:
            logger.info(f"Starting chart calculation for {self.chart_id}")
            
            # Step 1: Convert datetime to Julian Day
            self.julian_day = self.ephemeris_calc.datetime_to_julian(
                self.birth_datetime,
                self.timezone
            )
            
            # Step 2: Calculate Ascendant and Houses
            self._calculate_houses()
            
            # Step 3: Calculate Planetary Positions
            self.planetary_positions = self.planet_calc.calculate_all_planets(
                self.julian_day,
                self.ayanamsa_type
            )
            
            # Step 3a: Add Ascendant as a planetary position
            self._add_ascendant_to_planetary_positions()
            
            # Step 4: Determine planets in houses
            self._assign_planets_to_houses()
            
            # Step 5: Calculate special lagnas
            self._calculate_special_lagnas()
            
            # Step 6: Calculate upagrahas
            self._calculate_upagrahas()
            
            # Step 7: Initialize Dasha calculator with Moon position
            moon_position = self.planetary_positions.get('Moon')
            if moon_position:
                self.dasha_calc = VimshottariDasha(
                    moon_position['longitude'],
                    self.birth_datetime
                )
            
            # Mark calculation time
            self.calculated_at = datetime.utcnow()
            
            logger.info(f"Chart calculation completed for {self.chart_id}")
            
            return self.to_dict()
            
        except Exception as e:
            logger.error(f"Chart calculation failed: {e}")
            raise
    
    def _calculate_houses(self):
        """
        Calculate house cusps and ascendant using Swiss Ephemeris.
        """
        try:
            # Set ayanamsa for sidereal calculations
            ayanamsa_map = {
                'LAHIRI': swe.SIDM_LAHIRI,
                'RAMAN': swe.SIDM_RAMAN,
                'KRISHNAMURTI': swe.SIDM_KRISHNAMURTI,
                'YUKTESHWAR': swe.SIDM_YUKTESHWAR,
            }
            ayanamsa_id = ayanamsa_map.get(self.ayanamsa_type, swe.SIDM_LAHIRI)
            swe.set_sid_mode(ayanamsa_id)
            
            # House system codes for Swiss Ephemeris
            house_system_map = {
                'W': b'W',  # Whole Sign (Vedic default)
                'E': b'E',  # Equal houses
                'P': b'P',  # Placidus
                'K': b'K',  # Koch
                'C': b'C',  # Campanus
            }
            house_code = house_system_map.get(self.house_system, b'W')
            
            # Calculate houses using sidereal flag
            houses_data = swe.houses_ex(
                self.julian_day,
                self.latitude,
                self.longitude,
                house_code,
                swe.FLG_SIDEREAL
            )

            # Validate result to avoid index errors
            # Swiss Ephemeris returns tuple of (12 house cusps, 8 additional points)
            if (
                not houses_data
                or len(houses_data) < 2
                or len(houses_data[0]) < 12
                or len(houses_data[1]) < 2
            ):
                raise ValueError("House calculation failed: incomplete ephemeris data (check ephemeris path/files)")
            
            # Extract house cusps (12 houses)
            cusps = list(houses_data[0])  # All 12 house cusps
            
            # Extract ascendant and MC
            self.ascendant = houses_data[1][0]  # ASC
            self.mc = houses_data[1][1]  # MC (Midheaven)
            
            # For Whole Sign houses, adjust cusps to sign boundaries
            if self.house_system == 'W':
                asc_sign = int(self.ascendant / 30)
                cusps = [(asc_sign + i) % 12 * 30.0 for i in range(12)]
            
            # Store house data
            self.houses = {
                'cusps': cusps,
                'system': self.house_system,
                'ascendant': self.ascendant,
                'mc': self.mc,
                'house_lords': self._calculate_house_lords(cusps),
                'planets_in_houses': {}  # Will be filled after planet calculation
            }
            
            logger.debug(f"Ascendant: {self.ascendant:.4f}°")
            logger.debug(f"MC: {self.mc:.4f}°")
            
        except Exception as e:
            logger.error(f"House calculation failed: {e}")
            raise
    
    def _calculate_house_lords(self, cusps: list) -> Dict[int, str]:
        """
        Calculate the lord (ruling planet) of each house.
        
        Args:
            cusps: List of house cusp longitudes
            
        Returns:
            Dictionary mapping house number to lord name
        """
        house_lords = {}
        
        for i, cusp in enumerate(cusps, start=1):
            rashi_number = int(cusp / 30)
            lord = RASHI_LORDS[rashi_number]
            house_lords[i] = lord
        
        return house_lords
    
    def _add_ascendant_to_planetary_positions(self):
        """
        Add Ascendant as a planetary position for consistency.
        """
        if self.ascendant is not None:
            # Calculate rashi information for Ascendant
            rashi_number = int(self.ascendant / 30)
            degrees_in_rashi = self.ascendant % 30
            
            # Calculate nakshatra information for Ascendant
            nakshatra_span = 360 / 27
            nakshatra_number = int(self.ascendant / nakshatra_span)
            degrees_in_nakshatra = self.ascendant % nakshatra_span
            pada = int(degrees_in_nakshatra / (nakshatra_span / 4)) + 1
            
            from .planets import RASHI_NAMES, RASHI_LORDS, NAKSHATRA_NAMES, NAKSHATRA_LORDS
            
            ascendant_data = {
                'planet': 'Ascendant',
                'longitude': self.ascendant,  # Keep absolute for calculations
                'longitude_in_rashi': degrees_in_rashi,  # 0-30° in rashi
                'latitude': 0.0,  # Ascendant has no latitude
                'speed': 0.0,  # Ascendant has no speed
                'is_retrograde': False,
                'rashi': {
                    'rashi_number': rashi_number + 1,  # 1-indexed
                    'rashi_name': RASHI_NAMES[rashi_number],
                    'rashi_lord': RASHI_LORDS[rashi_number],
                    'degrees_in_rashi': degrees_in_rashi
                },
                'nakshatra': {
                    'number': nakshatra_number + 1,  # 1-indexed
                    'name': NAKSHATRA_NAMES[nakshatra_number],
                    'lord': NAKSHATRA_LORDS[nakshatra_number],
                    'pada': pada,
                    'degrees_in_nakshatra': degrees_in_nakshatra
                },
                'dignity': 'Natural',  # Ascendant has no dignity
                'is_combusted': False  # Ascendant cannot be combusted
            }
            
            # Add to planetary positions
            self.planetary_positions['Ascendant'] = ascendant_data
            
            logger.debug(f"Added Ascendant at {degrees_in_rashi:.4f}° {RASHI_NAMES[rashi_number]}")

    def _assign_planets_to_houses(self):
        """
        Determine which house each planet occupies.
        """
        planets_in_houses = {i: [] for i in range(1, 13)}
        
        cusps = self.houses['cusps']
        
        for planet_name, planet_data in self.planetary_positions.items():
            planet_longitude = planet_data['longitude']
            
            # Find which house the planet is in
            if self.house_system == 'W':
                # Whole Sign: based on sign number relative to ascendant sign
                planet_sign = int(planet_longitude / 30)
                asc_sign = int(self.ascendant / 30)
                house_number = ((planet_sign - asc_sign) % 12) + 1
            else:
                # Other systems: find the house by cusp boundaries
                house_number = self._find_house_by_cusps(planet_longitude, cusps)
            
            # Add house number to planet data
            planet_data['house'] = house_number
            
            planets_in_houses[house_number].append(planet_name)
        
        self.houses['planets_in_houses'] = planets_in_houses
    
    def _calculate_special_lagnas(self):
        """
        Calculate special lagnas (Bhava, Hora, Ghati, Shree, Indu).
        """
        try:
            sun_pos = self.planetary_positions.get('Sun')
            moon_pos = self.planetary_positions.get('Moon')
            
            if not sun_pos or not moon_pos:
                logger.warning("Cannot calculate special lagnas without Sun and Moon positions")
                return
            
            self.special_lagnas = self.special_lagna_calc.calculate_all_special_lagnas(
                julian_day=self.julian_day,
                latitude=self.latitude,
                longitude=self.longitude,
                ascendant=self.ascendant,
                sun_longitude=sun_pos['longitude'],
                moon_longitude=moon_pos['longitude'],
                ayanamsa_type=self.ayanamsa_type
            )
            
            logger.info(f"Calculated {len(self.special_lagnas)} special lagnas")
            
        except Exception as e:
            logger.error(f"Failed to calculate special lagnas: {e}")
            self.special_lagnas = {}
    
    def _calculate_upagrahas(self):
        """
        Calculate upagrahas (Maandi, Gulika).
        """
        try:
            self.upagrahas = self.upagraha_calc.calculate_all_upagrahas(
                julian_day=self.julian_day,
                latitude=self.latitude,
                longitude=self.longitude,
                ascendant=self.ascendant,
                birth_datetime=self.birth_datetime
            )
            
            logger.info(f"Calculated {len(self.upagrahas)} upagrahas")
            
        except Exception as e:
            logger.error(f"Failed to calculate upagrahas: {e}")
            self.upagrahas = {}
    
    def _find_house_by_cusps(self, longitude: float, cusps: list) -> int:
        """
        Find which house a longitude falls into based on cusps.
        
        Args:
            longitude: Planet's longitude
            cusps: List of house cusps
            
        Returns:
            House number (1-12)
        """
        for i in range(12):
            next_i = (i + 1) % 12
            cusp1 = cusps[i]
            cusp2 = cusps[next_i]
            
            # Handle wrap-around at 360°
            if cusp1 <= cusp2:
                if cusp1 <= longitude < cusp2:
                    return i + 1
            else:  # Wraps around 0°
                if longitude >= cusp1 or longitude < cusp2:
                    return i + 1
        
        return 1  # Default to first house if not found
    
    def to_dict(self) -> Dict:
        """
        Convert chart to dictionary format for JSON serialization.
        
        Returns:
            Chart data as dictionary
        """
        return {
            'chart_id': self.chart_id,
            'birth_data': {
                'name': self.name,
                'birth_datetime': self.birth_datetime.isoformat(),
                'latitude': self.latitude,
                'longitude': self.longitude,
                'timezone': self.timezone,
                'location_name': self.location_name,
                'ayanamsa_type': self.ayanamsa_type,
                'house_system': self.house_system,
            },
            'planetary_positions': self.planetary_positions,
            'houses': self.houses,
            'ascendant': self.ascendant,
            'mc': self.mc,
            'special_lagnas': self.special_lagnas,
            'upagrahas': self.upagrahas,
            'calculated_at': self.calculated_at.isoformat() if self.calculated_at else None,
        }
    
    def get_ascendant_info(self) -> Dict:
        """
        Get detailed information about the ascendant.
        
        Returns:
            Dictionary with ascendant details
        """
        if self.ascendant is None:
            return {}
        
        rashi_number = int(self.ascendant / 30)
        degrees_in_rashi = self.ascendant % 30
        
        # Calculate nakshatra
        nakshatra_span = 360 / 27
        nakshatra_number = int(self.ascendant / nakshatra_span)
        
        return {
            'longitude': self.ascendant,
            'rashi_number': rashi_number + 1,
            'rashi_name': RASHI_NAMES[rashi_number],
            'rashi_lord': RASHI_LORDS[rashi_number],
            'degrees_in_rashi': degrees_in_rashi,
            'nakshatra_number': nakshatra_number + 1,
        }
    
    def get_planet_by_name(self, planet_name: str) -> Optional[Dict]:
        """
        Get position data for a specific planet.
        
        Args:
            planet_name: Name of the planet
            
        Returns:
            Planet data dictionary or None if not found
        """
        return self.planetary_positions.get(planet_name)
    
    def get_planets_in_house(self, house_number: int) -> list:
        """
        Get all planets in a specific house.
        
        Args:
            house_number: House number (1-12)
            
        Returns:
            List of planet names
        """
        return self.houses.get('planets_in_houses', {}).get(house_number, [])
    
    def __repr__(self):
        return f"<Chart {self.chart_id}: {self.name or 'unnamed'} - {self.location_name}>"
