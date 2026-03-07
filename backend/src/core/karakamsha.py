"""
Karakamsha Chart Calculator Module

Karakamsha is a special chart derived from the Navamsa (D9) chart.
It's used extensively in Jaimini astrology for understanding:
- Soul's purpose and karmic patterns
- True nature and inner self
- Spiritual evolution
- Life path and destiny

Calculation:
1. Find the Atmakaraka (planet with highest degree in D1 Rashi chart)
2. Find the Navamsa (D9) sign position of the Atmakaraka
3. Use that Navamsa sign as the ascendant for the Karakamsha chart
4. Place all planets in their D9 positions relative to this new ascendant

The Karakamsha chart shows the soul's journey and deeper motivations.
"""

import logging
from typing import Dict, List, Tuple
from .divisional_charts import DivisionalChartCalculator
from .planets import RASHI_NAMES, RASHI_LORDS

logger = logging.getLogger(__name__)


class KarakamshaCalculator:
    """
    Calculator for Karakamsha chart (Atmakaraka-based D9 chart).
    """
    
    # Karaka (significator) names in order of precedence
    KARAKA_NAMES = [
        'Atmakaraka',      # Soul significator (highest degree)
        'Amatyakaraka',    # Minister/career significator (2nd highest)
        'Bhratrikaraka',   # Siblings significator (3rd)
        'Matrikaraka',     # Mother significator (4th)
        'Putrakaraka',     # Children significator (5th)
        'Gnatikaraka',     # Enemies/obstacles significator (6th)
        'Darakaraka',      # Spouse significator (7th/lowest)
    ]
    
    def __init__(self):
        """Initialize the Karakamsha calculator."""
        self.divisional_calc = DivisionalChartCalculator()
        logger.info("KarakamshaCalculator initialized")
    
    def calculate_karakamsha_chart(
        self,
        planetary_positions: Dict,
        d9_positions: Dict = None
    ) -> Dict:
        """
        Calculate the Karakamsha chart.
        
        Args:
            planetary_positions: Planetary positions from D1 (Rashi) chart
            d9_positions: Pre-calculated D9 positions (optional, will calculate if not provided)
            
        Returns:
            Dictionary containing Karakamsha chart data
        """
        try:
            # Step 1: Find Atmakaraka (planet with highest degree in D1)
            atmakaraka_info = self.find_atmakaraka(planetary_positions)
            atmakaraka_planet = atmakaraka_info['planet']
            atmakaraka_longitude = atmakaraka_info['longitude']
            
            logger.info(f"Atmakaraka: {atmakaraka_planet} at {atmakaraka_longitude:.4f}°")
            
            # Step 2: Calculate D9 positions if not provided
            if d9_positions is None:
                d9_chart_data = self.divisional_calc.calculate_divisional_chart(
                    planetary_positions,
                    9,  # Navamsa
                    'D9'
                )
                d9_positions = d9_chart_data['planetary_positions']
            
            # Step 3: Get Atmakaraka's D9 position - this becomes Karakamsha Lagna
            atmakaraka_d9 = d9_positions.get(atmakaraka_planet)
            if not atmakaraka_d9:
                raise ValueError(f"Could not find {atmakaraka_planet} in D9 positions")
            
            karakamsha_lagna_sign = atmakaraka_d9['divisional_rashi_number']
            karakamsha_lagna_name = atmakaraka_d9['divisional_rashi_name']
            karakamsha_lagna_longitude = (karakamsha_lagna_sign - 1) * 30  # Start of the sign
            
            logger.info(
                f"Karakamsha Lagna: {karakamsha_lagna_name} "
                f"(Atmakaraka {atmakaraka_planet}'s D9 sign)"
            )
            
            # Step 4: Calculate all Charakarakas (Jaimini karakas)
            charakarakas = self.calculate_charakarakas(planetary_positions)
            
            # Step 5: Reposition all planets relative to Karakamsha Lagna
            karakamsha_positions = self._calculate_karakamsha_positions(
                d9_positions,
                karakamsha_lagna_sign
            )
            
            return {
                'chart_name': 'Karakamsha',
                'full_name': 'Karakamsha Chart',
                'description': "Soul's purpose chart based on Atmakaraka's D9 position",
                'division': 'Special',
                'karakamsha_lagna': {
                    'sign_number': karakamsha_lagna_sign,
                    'sign_name': karakamsha_lagna_name,
                    'longitude': karakamsha_lagna_longitude,
                },
                'atmakaraka': atmakaraka_info,
                'charakarakas': charakarakas,
                'planetary_positions': karakamsha_positions,
            }
            
        except Exception as e:
            logger.error(f"Error calculating Karakamsha chart: {e}")
            raise
    
    def find_atmakaraka(self, planetary_positions: Dict) -> Dict:
        """
        Find the Atmakaraka (planet with highest degree in sign).

        In Vedic astrology, the planet with the highest degree within its
        sign represents the soul's deepest desires and karmic purpose.

        Classical Jaimini: Only Sun through Saturn (7 planets).
        Rahu/Ketu are excluded — they are shadow planets (chhaaya graha)
        and are always retrograde, making degree comparison unreliable.
        Retrograde status does NOT reverse the degree for AK calculation.

        Args:
            planetary_positions: Dictionary of planetary positions

        Returns:
            Dictionary with Atmakaraka information
        """
        # Classical Jaimini: 7 planets only — exclude Rahu, Ketu, Ascendant
        planets_to_check = [
            'Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'
        ]

        max_degree = -1
        atmakaraka_planet = None
        atmakaraka_data = None

        for planet_name in planets_to_check:
            if planet_name not in planetary_positions:
                continue

            planet_data = planetary_positions[planet_name]
            longitude = planet_data['longitude']

            # Get degree within sign (0-30)
            # Use raw degree — retrograde does NOT reverse for AK calculation
            degree_in_sign = longitude % 30

            if degree_in_sign > max_degree:
                max_degree = degree_in_sign
                atmakaraka_planet = planet_name
                atmakaraka_data = planet_data
        
        if atmakaraka_planet is None:
            raise ValueError("Could not determine Atmakaraka")
        
        return {
            'planet': atmakaraka_planet,
            'longitude': atmakaraka_data['longitude'],
            'degree_in_sign': max_degree,
            'rashi': atmakaraka_data['rashi']['rashi_name'],
            'nakshatra': atmakaraka_data['nakshatra']['name'],
        }
    
    def calculate_charakarakas(self, planetary_positions: Dict) -> Dict:
        """
        Calculate all Charakarakas (Jaimini significators) based on degrees.
        
        Charakarakas are ordered by degree within sign:
        1. Atmakaraka (highest degree) - Self/Soul
        2. Amatyakaraka (2nd highest) - Career/Minister
        3. Bhratrikaraka (3rd) - Siblings/Courage
        4. Matrikaraka (4th) - Mother/Property
        5. Putrakaraka (5th) - Children/Creativity
        6. Gnatikaraka (6th) - Enemies/Obstacles
        7. Darakaraka (lowest degree) - Spouse/Partners
        
        Args:
            planetary_positions: Dictionary of planetary positions
            
        Returns:
            Dictionary mapping karaka names to planet names
        """
        planets_to_check = [
            'Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'
        ]
        
        # Calculate degrees for each planet
        # Use raw degree in sign — retrograde does NOT reverse degree
        # for Jaimini charakaraka determination (classical method)
        planet_degrees = []

        for planet_name in planets_to_check:
            if planet_name not in planetary_positions:
                continue

            planet_data = planetary_positions[planet_name]
            longitude = planet_data['longitude']
            degree_in_sign = longitude % 30

            planet_degrees.append((planet_name, degree_in_sign, longitude))
        
        # Sort by degree (descending)
        planet_degrees.sort(key=lambda x: x[1], reverse=True)
        
        # Assign karaka roles
        charakarakas = {}
        
        for i, (planet_name, degree, longitude) in enumerate(planet_degrees):
            if i < len(self.KARAKA_NAMES):
                karaka_name = self.KARAKA_NAMES[i]
                charakarakas[karaka_name] = {
                    'planet': planet_name,
                    'degree_in_sign': degree,
                    'longitude': longitude
                }
        
        karaka_summary = ', '.join([f"{k}={v.get('planet', 'N/A')}" for k, v in charakarakas.items()])
        logger.info(f"Charakarakas: {karaka_summary}")
        
        return charakarakas
    
    def _calculate_karakamsha_positions(
        self,
        d9_positions: Dict,
        karakamsha_lagna_sign: int
    ) -> Dict:
        """
        Reposition all planets relative to Karakamsha Lagna.
        
        Args:
            d9_positions: D9 positions of all planets
            karakamsha_lagna_sign: Karakamsha Lagna sign number (1-12)
            
        Returns:
            Dictionary of planets in Karakamsha chart
        """
        karakamsha_positions = {}
        
        for planet_name, d9_data in d9_positions.items():
            # Get planet's D9 sign
            planet_d9_sign = d9_data['divisional_rashi_number']
            
            # Calculate house from Karakamsha Lagna
            # House = (Planet's D9 sign - Karakamsha Lagna sign + 1)
            house_from_karakamsha = ((planet_d9_sign - karakamsha_lagna_sign) % 12) + 1
            
            karakamsha_positions[planet_name] = {
                'planet': planet_name,
                'original_d1_longitude': d9_data.get('original_longitude', 0),
                'original_d1_rashi': d9_data.get('original_rashi', 'Unknown'),
                'd9_longitude': d9_data['divisional_longitude'],
                'd9_rashi_number': planet_d9_sign,
                'd9_rashi_name': d9_data['divisional_rashi_name'],
                'd9_degrees_in_rashi': d9_data['degrees_in_rashi'],
                'house_from_karakamsha': house_from_karakamsha,
                'is_retrograde': d9_data.get('is_retrograde', False),
            }
        
        return karakamsha_positions
    
    def interpret_karakamsha(self, karakamsha_chart: Dict) -> List[str]:
        """
        Generate basic interpretations of the Karakamsha chart.
        
        Args:
            karakamsha_chart: Calculated Karakamsha chart data
            
        Returns:
            List of interpretation strings
        """
        interpretations = []
        
        atmakaraka = karakamsha_chart['atmakaraka']['planet']
        karakamsha_sign = karakamsha_chart['karakamsha_lagna']['sign_name']
        
        interpretations.append(
            f"Atmakaraka {atmakaraka} in {karakamsha_sign} (D9) shows the soul's "
            f"deepest motivations and karmic purpose."
        )
        
        # Add more sophisticated interpretations based on:
        # - Planets in Karakamsha lagna
        # - Aspects to Karakamsha lagna
        # - Position of other Karakas
        # - Yogas in Karakamsha
        
        return interpretations
