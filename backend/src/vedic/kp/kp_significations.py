"""
KP Significator Engine - The 7-Rule System

Implements the KP system's powerful significator logic for determining
which planets signify which houses. This is the foundation of KP predictions.

The 7-Rule Hierarchy (in order of strength):
1. Planets occupying the star of occupants of a house
2. Planets occupying the star of house lord
3. Planets occupying the house
4. Planet aspecting the house cusp (optional, less commonly used in KP)
5. Planets in the star of occupants of the sign where house cusp falls
6. Planets in the star of lord of the sign where house cusp falls
7. House lord itself
"""

from typing import Dict, List, Set, Tuple
from dataclasses import dataclass
from collections import defaultdict

from .kp_calculator import KPSubLordCalculator, KPSubLordInfo
from .kp_houses import KPHouseInfo, KPHouseCalculator
from .kp_config import get_star_lord


# Standard Vedic sign lordship
SIGN_LORDS = {
    0: 'Mars',      # Aries
    1: 'Venus',     # Taurus
    2: 'Mercury',   # Gemini
    3: 'Moon',      # Cancer
    4: 'Sun',       # Leo
    5: 'Mercury',   # Virgo
    6: 'Venus',     # Libra
    7: 'Mars',      # Scorpio
    8: 'Jupiter',   # Sagittarius
    9: 'Saturn',    # Capricorn
    10: 'Saturn',   # Aquarius
    11: 'Jupiter',  # Pisces
}


@dataclass
class KPSignificatorInfo:
    """
    Complete significator information for a house.
    
    Attributes:
        house_number: House number (1-12)
        cusp_sub_lord: Sub-lord of the house cusp (primary significator)
        rule1_planets: Planets in star of occupants
        rule2_planets: Planets in star of house lord
        rule3_planets: Planets occupying the house
        rule4_planets: Planets aspecting the house (optional)
        rule5_planets: Planets in star of sign occupants
        rule6_planets: Planets in star of sign lord
        rule7_planets: House lord itself
        all_significators: Combined set of all significators (ordered by strength)
        strong_significators: Most powerful significators (rules 1-3)
    """
    house_number: int
    cusp_sub_lord: str
    rule1_planets: List[str]
    rule2_planets: List[str]
    rule3_planets: List[str]
    rule4_planets: List[str]
    rule5_planets: List[str]
    rule6_planets: List[str]
    rule7_planets: List[str]
    all_significators: List[str]
    strong_significators: List[str]


class KPSignificatorEngine:
    """
    Engine for calculating KP house significators using the 7-rule system.
    """
    
    @staticmethod
    def calculate_house_significators(
        house_number: int,
        kp_houses: Dict[int, KPHouseInfo],
        planet_positions: Dict[str, float],
        include_aspects: bool = False
    ) -> KPSignificatorInfo:
        """
        Calculate all significators for a given house.
        
        Args:
            house_number: House number (1-12)
            kp_houses: Dictionary of KP house information
            planet_positions: Dictionary mapping planet names to longitudes
            include_aspects: Whether to include aspecting planets (Rule 4)
            
        Returns:
            KPSignificatorInfo with complete significator analysis
        """
        house_info = kp_houses[house_number]
        
        # Get cusp sub-lord (most important in KP)
        cusp_sub_lord = house_info.sub_lord
        
        # Calculate which planets are in which houses
        planets_in_houses = KPSignificatorEngine._assign_planets_to_houses(
            planet_positions, kp_houses
        )
        
        # Get house lord (sign lord of house cusp)
        house_lord = SIGN_LORDS[house_info.sign]
        
        # Apply the 7 rules
        
        # Rule 3: Planets occupying the house
        rule3_planets = planets_in_houses.get(house_number, [])
        
        # Rule 7: House lord itself
        rule7_planets = [house_lord]
        
        # Rule 1: Planets in star of occupants
        rule1_planets = []
        for occupant in rule3_planets:
            if occupant in planet_positions:
                star_lord = get_star_lord(planet_positions[occupant])
                # Find planets in this star lord's star
                for planet, longitude in planet_positions.items():
                    planet_star = get_star_lord(longitude)
                    if planet_star == occupant:
                        rule1_planets.append(planet)
        rule1_planets = list(set(rule1_planets))  # Remove duplicates
        
        # Rule 2: Planets in star of house lord
        rule2_planets = []
        for planet, longitude in planet_positions.items():
            planet_star = get_star_lord(longitude)
            if planet_star == house_lord:
                rule2_planets.append(planet)
        
        # Rule 5: Get planets in the sign where cusp falls
        cusp_sign = house_info.sign
        planets_in_cusp_sign = []
        for planet, longitude in planet_positions.items():
            planet_sign = int(longitude / 30) % 12
            if planet_sign == cusp_sign:
                planets_in_cusp_sign.append(planet)
        
        # Rule 5: Planets in star of sign occupants
        rule5_planets = []
        for occupant in planets_in_cusp_sign:
            if occupant in planet_positions:
                for planet, longitude in planet_positions.items():
                    planet_star = get_star_lord(longitude)
                    if planet_star == occupant:
                        rule5_planets.append(planet)
        rule5_planets = list(set(rule5_planets))
        
        # Rule 6: Get sign lord of the sign where cusp falls
        cusp_sign_lord = SIGN_LORDS[cusp_sign]
        
        # Rule 6: Planets in star of sign lord
        rule6_planets = []
        for planet, longitude in planet_positions.items():
            planet_star = get_star_lord(longitude)
            if planet_star == cusp_sign_lord:
                rule6_planets.append(planet)
        
        # Rule 4: Aspecting planets (optional, less commonly used)
        rule4_planets = []
        if include_aspects:
            rule4_planets = KPSignificatorEngine._get_aspecting_planets(
                house_info.cusp_longitude, planet_positions
            )
        
        # Combine all significators (ordered by strength)
        all_significators = []
        for planets in [rule1_planets, rule2_planets, rule3_planets,
                        rule4_planets, rule5_planets, rule6_planets, rule7_planets]:
            for planet in planets:
                if planet not in all_significators:
                    all_significators.append(planet)
        
        # Strong significators (rules 1-3)
        strong_significators = []
        for planets in [rule1_planets, rule2_planets, rule3_planets]:
            for planet in planets:
                if planet not in strong_significators:
                    strong_significators.append(planet)
        
        return KPSignificatorInfo(
            house_number=house_number,
            cusp_sub_lord=cusp_sub_lord,
            rule1_planets=rule1_planets,
            rule2_planets=rule2_planets,
            rule3_planets=rule3_planets,
            rule4_planets=rule4_planets,
            rule5_planets=rule5_planets,
            rule6_planets=rule6_planets,
            rule7_planets=rule7_planets,
            all_significators=all_significators,
            strong_significators=strong_significators
        )
    
    @staticmethod
    def calculate_all_house_significators(
        kp_houses: Dict[int, KPHouseInfo],
        planet_positions: Dict[str, float],
        include_aspects: bool = False
    ) -> Dict[int, KPSignificatorInfo]:
        """
        Calculate significators for all 12 houses.
        
        Args:
            kp_houses: Dictionary of KP house information
            planet_positions: Dictionary mapping planet names to longitudes
            include_aspects: Whether to include aspecting planets
            
        Returns:
            Dictionary mapping house number to KPSignificatorInfo
        """
        all_significators = {}
        
        for house_num in range(1, 13):
            all_significators[house_num] = (
                KPSignificatorEngine.calculate_house_significators(
                    house_num, kp_houses, planet_positions, include_aspects
                )
            )
        
        return all_significators
    
    @staticmethod
    def get_planet_significations(
        planet_name: str,
        all_house_significators: Dict[int, KPSignificatorInfo]
    ) -> List[int]:
        """
        Get all houses that a planet signifies.
        
        Args:
            planet_name: Name of the planet
            all_house_significators: Significators for all houses
            
        Returns:
            List of house numbers that the planet signifies
        """
        signified_houses = []
        
        for house_num, sig_info in all_house_significators.items():
            if planet_name in sig_info.all_significators:
                signified_houses.append(house_num)
        
        return signified_houses
    
    @staticmethod
    def get_strong_planet_significations(
        planet_name: str,
        all_house_significators: Dict[int, KPSignificatorInfo]
    ) -> List[int]:
        """
        Get houses that a planet signifies strongly (rules 1-3).
        
        Args:
            planet_name: Name of the planet
            all_house_significators: Significators for all houses
            
        Returns:
            List of house numbers with strong signification
        """
        signified_houses = []
        
        for house_num, sig_info in all_house_significators.items():
            if planet_name in sig_info.strong_significators:
                signified_houses.append(house_num)
        
        return signified_houses
    
    @staticmethod
    def analyze_event_promise(
        event_houses: List[int],
        all_house_significators: Dict[int, KPSignificatorInfo],
        dasha_planet: str
    ) -> Dict:
        """
        Analyze if a dasha planet promises a specific event.
        
        In KP, an event occurs when the dasha/bhukti/antara planets
        are significators of the houses related to that event.
        
        Args:
            event_houses: List of house numbers related to the event
                         (e.g., [2, 11] for wealth, [7, 11] for marriage)
            all_house_significators: Significators for all houses
            dasha_planet: Name of the dasha/bhukti planet
            
        Returns:
            Dictionary with promise analysis
        """
        signified_houses = KPSignificatorEngine.get_planet_significations(
            dasha_planet, all_house_significators
        )
        
        strong_signified = KPSignificatorEngine.get_strong_planet_significations(
            dasha_planet, all_house_significators
        )
        
        # Check if planet signifies all required event houses
        signifies_all = all(h in signified_houses for h in event_houses)
        signifies_all_strongly = all(h in strong_signified for h in event_houses)
        
        # Count how many event houses are signified
        signified_count = sum(1 for h in event_houses if h in signified_houses)
        strong_count = sum(1 for h in event_houses if h in strong_signified)
        
        return {
            'planet': dasha_planet,
            'event_houses': event_houses,
            'signified_houses': signified_houses,
            'strong_signified_houses': strong_signified,
            'promises_event': signifies_all,
            'promises_strongly': signifies_all_strongly,
            'signification_percentage': (signified_count / len(event_houses)) * 100,
            'strong_signification_percentage': (strong_count / len(event_houses)) * 100,
            'reasoning': KPSignificatorEngine._generate_promise_reasoning(
                dasha_planet, event_houses, signified_houses, strong_signified
            )
        }
    
    @staticmethod
    def _assign_planets_to_houses(
        planet_positions: Dict[str, float],
        kp_houses: Dict[int, KPHouseInfo]
    ) -> Dict[int, List[str]]:
        """
        Assign planets to houses based on Placidus system.
        
        Args:
            planet_positions: Dictionary of planet longitudes
            kp_houses: KP house information
            
        Returns:
            Dictionary mapping house number to list of planets
        """
        planets_in_houses = defaultdict(list)
        
        for planet_name, longitude in planet_positions.items():
            house_num = KPHouseCalculator.find_planet_house(longitude, kp_houses)
            planets_in_houses[house_num].append(planet_name)
        
        return dict(planets_in_houses)
    
    @staticmethod
    def _get_aspecting_planets(
        cusp_longitude: float,
        planet_positions: Dict[str, float]
    ) -> List[str]:
        """
        Get planets aspecting a house cusp (Rule 4 - optional).
        
        Uses Vedic aspects:
        - All planets aspect 7th house/sign
        - Jupiter aspects 5th, 7th, 9th
        - Saturn aspects 3rd, 7th, 10th
        - Mars aspects 4th, 7th, 8th
        
        Args:
            cusp_longitude: House cusp longitude
            planet_positions: Dictionary of planet longitudes
            
        Returns:
            List of aspecting planet names
        """
        aspecting_planets = []
        cusp_sign = int(cusp_longitude / 30) % 12
        
        for planet_name, planet_long in planet_positions.items():
            planet_sign = int(planet_long / 30) % 12
            
            # Calculate sign difference
            sign_diff = (cusp_sign - planet_sign) % 12
            
            # Check for aspects
            aspects = False
            
            # All planets aspect 7th
            if sign_diff == 6:
                aspects = True
            
            # Jupiter's special aspects
            elif planet_name == 'Jupiter' and sign_diff in [4, 6, 8]:
                aspects = True
            
            # Saturn's special aspects
            elif planet_name == 'Saturn' and sign_diff in [2, 6, 9]:
                aspects = True
            
            # Mars's special aspects
            elif planet_name == 'Mars' and sign_diff in [3, 6, 7]:
                aspects = True
            
            if aspects:
                aspecting_planets.append(planet_name)
        
        return aspecting_planets
    
    @staticmethod
    def _generate_promise_reasoning(
        planet: str,
        event_houses: List[int],
        signified: List[int],
        strong_signified: List[int]
    ) -> str:
        """Generate human-readable reasoning for event promise."""
        signified_event = [h for h in event_houses if h in signified]
        strong_event = [h for h in event_houses if h in strong_signified]
        
        if len(strong_event) == len(event_houses):
            return (f"{planet} strongly signifies all event houses "
                   f"{event_houses}, promising excellent results.")
        elif len(signified_event) == len(event_houses):
            return (f"{planet} signifies all event houses {event_houses}, "
                   f"promising positive results.")
        elif len(signified_event) > 0:
            return (f"{planet} partially signifies event houses "
                   f"(signifies {signified_event} out of {event_houses}), "
                   f"indicating mixed or limited results.")
        else:
            return (f"{planet} does not signify any of the required houses "
                   f"{event_houses}, unlikely to deliver event.")


# Convenience functions
def calculate_house_significators(
    house_number: int,
    kp_houses: Dict[int, KPHouseInfo],
    planet_positions: Dict[str, float],
    include_aspects: bool = False
) -> KPSignificatorInfo:
    """Convenience wrapper for calculating house significators"""
    return KPSignificatorEngine.calculate_house_significators(
        house_number, kp_houses, planet_positions, include_aspects
    )


def calculate_all_house_significators(
    kp_houses: Dict[int, KPHouseInfo],
    planet_positions: Dict[str, float],
    include_aspects: bool = False
) -> Dict[int, KPSignificatorInfo]:
    """Convenience wrapper for calculating all house significators"""
    return KPSignificatorEngine.calculate_all_house_significators(
        kp_houses, planet_positions, include_aspects
    )
