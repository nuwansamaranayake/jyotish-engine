"""
Upapada Lagna (UL) and A7 Arudha Calculator - Jaimini Marriage Indicators

Upapada Lagna (UL):
- The most important marriage indicator in Jaimini astrology
- Calculated from the 12th house (house of bed pleasures)
- Shows the reality of married life and the nature of spouse

A7 Arudha:
- Arudha of the 7th house (marriage house)
- Shows the perceived image of marriage in society
- Indicates how marriage is viewed by others

Methodology follows classical Jaimini texts with modern interpretations.

Author: Jyotish Engine Contributors
"""

import logging
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


# ==============================================================================
# CONSTANTS
# ==============================================================================

# Sign lordship (standard Vedic rulers)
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
    11: 'Jupiter'   # Pisces
}

SIGN_NAMES = [
    'Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
    'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
]

# Benefic and Malefic planets
BENEFICS = {'Jupiter', 'Venus', 'Mercury', 'Moon'}
MALEFICS = {'Mars', 'Saturn', 'Rahu', 'Ketu', 'Sun'}


# ==============================================================================
# DATA CLASSES
# ==============================================================================

class StrengthLevel(Enum):
    """Strength levels for UL/A7 analysis."""
    EXCELLENT = "Excellent"
    GOOD = "Good"
    MODERATE = "Moderate"
    WEAK = "Weak"
    CHALLENGED = "Challenged"


@dataclass
class PlanetPosition:
    """Planet position in a chart."""
    planet: str
    sign_number: int
    sign_name: str
    longitude: float
    house_from_lagna: int
    dignity: Optional[str] = None
    is_retrograde: bool = False


@dataclass
class UpapadaLagnaResult:
    """
    Complete Upapada Lagna calculation result.
    
    Upapada Lagna represents the marriage lagna - showing the reality
    of married life, spouse nature, and marriage stability.
    """
    # Basic Information
    sign_number: int
    sign_name: str
    longitude: float
    house_from_lagna: int
    
    # Lord Analysis
    lord: str
    lord_sign: str
    lord_house: int
    lord_dignity: str
    
    # Key Houses from UL
    second_from_ul: Dict[str, any]  # Spouse family and wealth
    eighth_from_ul: Dict[str, any]  # Marriage stability and longevity
    
    # Strength Analysis
    strength_score: float  # 0-100
    strength_level: StrengthLevel
    
    # Aspects
    benefic_aspects: List[str]
    malefic_aspects: List[str]
    
    # Interpretation
    interpretation: str
    recommendations: List[str]
    
    # Additional Analysis
    connection_to_7th: str
    ul_lord_position_quality: str


@dataclass
class A7ArudhaResult:
    """
    A7 Arudha calculation result.
    
    A7 represents the perceived image of marriage in society -
    how others view your marriage and partnership.
    """
    # Basic Information
    sign_number: int
    sign_name: str
    house_from_lagna: int
    
    # Lord Analysis
    lord: str
    lord_position: str
    
    # Strength Analysis
    strength_score: float  # 0-100
    strength_level: StrengthLevel
    
    # Connections
    connection_to_ul: str
    connection_to_7th: str
    houses_from_ul: int
    
    # Interpretation
    interpretation: str
    public_perception: str


# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================

def get_sign_lord(sign_number: int) -> str:
    """Get the ruling planet of a sign."""
    return SIGN_LORDS[sign_number % 12]


def get_sign_name(sign_number: int) -> str:
    """Get the name of a sign."""
    return SIGN_NAMES[sign_number % 12]


def calculate_house_from_lagna(sign_number: int, lagna_sign: int) -> int:
    """
    Calculate which house a sign falls in from Lagna.
    
    Args:
        sign_number: The sign to check (0-11)
        lagna_sign: The Lagna sign (0-11)
        
    Returns:
        House number (1-12)
    """
    return ((sign_number - lagna_sign) % 12) + 1


def normalize_sign(sign_number: int) -> int:
    """Normalize sign number to 0-11 range."""
    return sign_number % 12


# ==============================================================================
# MAIN CALCULATOR CLASS
# ==============================================================================

class UpapadaCalculator:
    """
    Calculator for Jaimini marriage indicators.
    
    Implements:
    - Upapada Lagna (UL) calculation
    - A7 Arudha calculation
    - Strength analysis
    - Aspect analysis
    
    Follows SOLID principles:
    - Single Responsibility: Only calculates Jaimini marriage points
    - Open/Closed: Extensible for additional Jaimini techniques
    - Liskov Substitution: Can be used through interface
    - Interface Segregation: Focused methods
    - Dependency Inversion: Depends on abstractions (chart data)
    """
    
    def __init__(self, chart_data: Dict):
        """
        Initialize calculator with chart data.
        
        Args:
            chart_data: Dictionary with planets, houses, lagna info
                Expected structure:
                {
                    'ascendant': {'sign_number': int, 'longitude': float},
                    'planets': {
                        'Sun': {'sign_number': int, 'longitude': float, ...},
                        ...
                    }
                }
        """
        self.chart_data = chart_data
        self.lagna_sign = chart_data['ascendant']['sign_number']
        self.planets = chart_data.get('planets', {})
        
        logger.debug(f"UpapadaCalculator initialized with Lagna in {get_sign_name(self.lagna_sign)}")
    
    def calculate_upapada_lagna(self) -> UpapadaLagnaResult:
        """
        Calculate Upapada Lagna (UL) - Marriage Lagna.
        
        Algorithm:
        1. Find 12th house sign from Lagna
        2. Find 12th lord and its position
        3. Count houses from 12th house to 12th lord
        4. Count same distance from 12th lord position
        5. Apply Jaimini exceptions for special cases
        6. Analyze strength and aspects
        
        Returns:
            Complete UpapadaLagnaResult with all analysis
        """
        logger.info("Calculating Upapada Lagna (UL)")
        
        # Step 1: Find 12th house sign from Lagna
        twelfth_house_sign = normalize_sign(self.lagna_sign + 11)  # 12th house is 11 positions ahead
        twelfth_house_name = get_sign_name(twelfth_house_sign)
        
        logger.debug(f"12th house is in {twelfth_house_name}")
        
        # Step 2: Find 12th lord and its position
        twelfth_lord = get_sign_lord(twelfth_house_sign)
        
        if twelfth_lord not in self.planets:
            raise ValueError(f"12th lord {twelfth_lord} not found in chart data")
        
        twelfth_lord_data = self.planets[twelfth_lord]
        twelfth_lord_sign = twelfth_lord_data['sign_number']
        twelfth_lord_house = calculate_house_from_lagna(twelfth_lord_sign, self.lagna_sign)
        
        logger.debug(f"12th lord {twelfth_lord} is in house {twelfth_lord_house} ({get_sign_name(twelfth_lord_sign)})")
        
        # Step 3: Count houses from 12th house to 12th lord
        # In Jaimini, we count from the house to where its lord sits
        distance = (twelfth_lord_house - 12) % 12
        if distance == 0:
            distance = 12  # Same house counts as 12
        
        logger.debug(f"Distance from 12th house to 12th lord: {distance} houses")
        
        # Step 4: Count same distance from 12th lord position
        ul_sign_preliminary = normalize_sign(twelfth_lord_sign + distance)
        
        # Step 5: Apply Jaimini exceptions
        ul_sign = self._apply_jaimini_exceptions(
            ul_sign_preliminary,
            distance,
            twelfth_house_sign,
            twelfth_lord_sign
        )
        
        ul_name = get_sign_name(ul_sign)
        ul_house = calculate_house_from_lagna(ul_sign, self.lagna_sign)
        
        logger.info(f"Upapada Lagna calculated: {ul_name} (House {ul_house})")
        
        # Calculate exact longitude (midpoint of sign for now)
        ul_longitude = (ul_sign * 30) + 15.0
        
        # Analyze UL
        return self._analyze_upapada(ul_sign, ul_longitude, ul_house)
    
    def _apply_jaimini_exceptions(
        self,
        preliminary_ul: int,
        distance: int,
        twelfth_house: int,
        twelfth_lord_position: int
    ) -> int:
        """
        Apply Jaimini exceptions for special cases.
        
        Exceptions:
        1. If 12th lord is in 12th house (distance 0 or 12): Take 10th from there
        2. If 12th lord is in 7th from 12th (opposition, distance 6): Take 10th from there
        
        Args:
            preliminary_ul: Initial UL calculation
            distance: Distance from 12th house to 12th lord
            twelfth_house: Sign number of 12th house
            twelfth_lord_position: Sign where 12th lord is placed
            
        Returns:
            Final UL sign after applying exceptions
        """
        # Exception 1: 12th lord in 12th house
        if distance == 0 or distance == 12:
            logger.debug("Exception: 12th lord in 12th house - taking 10th from there")
            final_ul = normalize_sign(preliminary_ul + 9)  # 10th house is 9 positions ahead
            return final_ul
        
        # Exception 2: 12th lord in 7th from 12th (opposition)
        if distance == 6 or distance == 7:
            logger.debug("Exception: 12th lord in 7th from 12th - taking 10th from there")
            final_ul = normalize_sign(preliminary_ul + 9)
            return final_ul
        
        return preliminary_ul
    
    def _analyze_upapada(
        self,
        ul_sign: int,
        ul_longitude: float,
        ul_house: int
    ) -> UpapadaLagnaResult:
        """
        Comprehensive analysis of Upapada Lagna.
        
        Analyzes:
        - UL lord placement and dignity
        - 2nd from UL (spouse family/wealth)
        - 8th from UL (stability/longevity)
        - Benefic and malefic aspects
        - Overall strength score
        """
        # Analyze UL lord
        ul_lord = get_sign_lord(ul_sign)
        ul_lord_data = self.planets[ul_lord]
        ul_lord_sign = ul_lord_data['sign_number']
        ul_lord_house = calculate_house_from_lagna(ul_lord_sign, self.lagna_sign)
        ul_lord_dignity = ul_lord_data.get('dignity', 'Neutral')
        
        # Analyze 2nd from UL (spouse family, wealth)
        second_from_ul = normalize_sign(ul_sign + 1)
        second_planets = self._get_planets_in_sign(second_from_ul)
        
        second_analysis = {
            'sign': get_sign_name(second_from_ul),
            'planets': [p['planet'] for p in second_planets],
            'lord': get_sign_lord(second_from_ul),
            'interpretation': self._interpret_2nd_from_ul(second_planets, second_from_ul)
        }
        
        # Analyze 8th from UL (stability, longevity)
        eighth_from_ul = normalize_sign(ul_sign + 7)
        eighth_planets = self._get_planets_in_sign(eighth_from_ul)
        
        eighth_analysis = {
            'sign': get_sign_name(eighth_from_ul),
            'planets': [p['planet'] for p in eighth_planets],
            'lord': get_sign_lord(eighth_from_ul),
            'interpretation': self._interpret_8th_from_ul(eighth_planets, eighth_from_ul)
        }
        
        # Check aspects to UL
        benefic_aspects, malefic_aspects = self._analyze_aspects_to_point(ul_longitude)
        
        # Calculate strength score
        strength_score = self._calculate_ul_strength(
            ul_lord_dignity,
            ul_lord_house,
            second_planets,
            eighth_planets,
            benefic_aspects,
            malefic_aspects
        )
        
        # Determine strength level
        strength_level = self._get_strength_level(strength_score)
        
        # Generate interpretation
        interpretation = self._generate_ul_interpretation(
            ul_sign,
            ul_lord,
            ul_lord_dignity,
            strength_score,
            benefic_aspects,
            malefic_aspects
        )
        
        # Generate recommendations
        recommendations = self._generate_recommendations(strength_score, malefic_aspects)
        
        # Analyze connection to 7th house
        seventh_house_sign = normalize_sign(self.lagna_sign + 6)
        connection_to_7th = self._analyze_sign_relationship(ul_sign, seventh_house_sign)
        
        # UL lord position quality
        ul_lord_quality = self._assess_planet_position(ul_lord_house, ul_lord_dignity)
        
        return UpapadaLagnaResult(
            sign_number=ul_sign,
            sign_name=get_sign_name(ul_sign),
            longitude=ul_longitude,
            house_from_lagna=ul_house,
            lord=ul_lord,
            lord_sign=get_sign_name(ul_lord_sign),
            lord_house=ul_lord_house,
            lord_dignity=ul_lord_dignity,
            second_from_ul=second_analysis,
            eighth_from_ul=eighth_analysis,
            strength_score=strength_score,
            strength_level=strength_level,
            benefic_aspects=benefic_aspects,
            malefic_aspects=malefic_aspects,
            interpretation=interpretation,
            recommendations=recommendations,
            connection_to_7th=connection_to_7th,
            ul_lord_position_quality=ul_lord_quality
        )
    
    def calculate_a7_arudha(self, upapada_result: Optional[UpapadaLagnaResult] = None) -> A7ArudhaResult:
        """
        Calculate A7 Arudha - Perceived marriage image.
        
        Similar algorithm to UL but uses 7th house instead of 12th.
        
        Args:
            upapada_result: Optional pre-calculated UL result for connection analysis
            
        Returns:
            Complete A7ArudhaResult
        """
        logger.info("Calculating A7 Arudha")
        
        # Step 1: Find 7th house sign
        seventh_house_sign = normalize_sign(self.lagna_sign + 6)
        seventh_house_name = get_sign_name(seventh_house_sign)
        
        # Step 2: Find 7th lord and its position
        seventh_lord = get_sign_lord(seventh_house_sign)
        seventh_lord_data = self.planets[seventh_lord]
        seventh_lord_sign = seventh_lord_data['sign_number']
        seventh_lord_house = calculate_house_from_lagna(seventh_lord_sign, self.lagna_sign)
        
        # Step 3: Count distance
        distance = (seventh_lord_house - 7) % 12
        if distance == 0:
            distance = 12
        
        # Step 4: Count same distance from 7th lord
        a7_sign_preliminary = normalize_sign(seventh_lord_sign + distance)
        
        # Step 5: Apply exceptions
        if distance == 0 or distance == 12 or distance == 6 or distance == 7:
            a7_sign = normalize_sign(a7_sign_preliminary + 9)
        else:
            a7_sign = a7_sign_preliminary
        
        a7_name = get_sign_name(a7_sign)
        a7_house = calculate_house_from_lagna(a7_sign, self.lagna_sign)
        
        logger.info(f"A7 Arudha calculated: {a7_name} (House {a7_house})")
        
        # Analyze A7
        a7_lord = get_sign_lord(a7_sign)
        a7_lord_data = self.planets[a7_lord]
        a7_lord_position = f"{get_sign_name(a7_lord_data['sign_number'])} - House {calculate_house_from_lagna(a7_lord_data['sign_number'], self.lagna_sign)}"
        
        # Calculate strength
        strength_score = self._calculate_a7_strength(a7_sign, a7_lord, a7_lord_data)
        strength_level = self._get_strength_level(strength_score)
        
        # Analyze connections
        connection_to_7th = f"{abs(a7_house - 7)} houses from 7th"
        
        if upapada_result:
            houses_from_ul = abs(a7_house - upapada_result.house_from_lagna)
            connection_to_ul = self._analyze_a7_ul_connection(houses_from_ul)
        else:
            houses_from_ul = 0
            connection_to_ul = "UL not calculated"
        
        # Generate interpretation
        interpretation = self._generate_a7_interpretation(a7_sign, a7_lord, strength_score)
        public_perception = self._generate_public_perception(a7_sign, strength_score)
        
        return A7ArudhaResult(
            sign_number=a7_sign,
            sign_name=a7_name,
            house_from_lagna=a7_house,
            lord=a7_lord,
            lord_position=a7_lord_position,
            strength_score=strength_score,
            strength_level=strength_level,
            connection_to_ul=connection_to_ul,
            connection_to_7th=connection_to_7th,
            houses_from_ul=houses_from_ul,
            interpretation=interpretation,
            public_perception=public_perception
        )
    
    # Helper methods for analysis
    
    def _get_planets_in_sign(self, sign_number: int) -> List[Dict]:
        """Get all planets in a specific sign."""
        planets_in_sign = []
        for planet_name, planet_data in self.planets.items():
            if planet_data['sign_number'] == sign_number:
                planets_in_sign.append({
                    'planet': planet_name,
                    'data': planet_data
                })
        return planets_in_sign
    
    def _analyze_aspects_to_point(self, longitude: float) -> Tuple[List[str], List[str]]:
        """
        Analyze which planets aspect a specific point.
        
        Simple implementation using standard aspects:
        - All planets aspect 7th house (opposition)
        - Mars aspects 4th and 8th
        - Jupiter aspects 5th and 9th
        - Saturn aspects 3rd and 10th
        """
        benefic_aspects = []
        malefic_aspects = []
        
        point_sign = int(longitude / 30)
        
        for planet_name, planet_data in self.planets.items():
            planet_sign = planet_data['sign_number']
            
            # Check 7th aspect (opposition)
            if normalize_sign(planet_sign + 6) == point_sign:
                if planet_name in BENEFICS:
                    benefic_aspects.append(planet_name)
                elif planet_name in MALEFICS:
                    malefic_aspects.append(planet_name)
            
            # Special aspects
            if planet_name == 'Jupiter':
                if normalize_sign(planet_sign + 4) == point_sign or normalize_sign(planet_sign + 8) == point_sign:
                    benefic_aspects.append(f"{planet_name} (special)")
            elif planet_name == 'Mars':
                if normalize_sign(planet_sign + 3) == point_sign or normalize_sign(planet_sign + 7) == point_sign:
                    malefic_aspects.append(f"{planet_name} (special)")
        
        return benefic_aspects, malefic_aspects
    
    def _calculate_ul_strength(
        self,
        ul_lord_dignity: str,
        ul_lord_house: int,
        second_planets: List,
        eighth_planets: List,
        benefic_aspects: List,
        malefic_aspects: List
    ) -> float:
        """Calculate UL strength score (0-100)."""
        score = 50.0  # Base score
        
        # UL lord dignity (+/- 15 points)
        if ul_lord_dignity == 'Exalted':
            score += 15
        elif ul_lord_dignity == 'Own':
            score += 10
        elif ul_lord_dignity == 'Friend':
            score += 5
        elif ul_lord_dignity == 'Debilitated':
            score -= 15
        elif ul_lord_dignity == 'Enemy':
            score -= 10
        
        # UL lord in Kendra (+10)
        if ul_lord_house in [1, 4, 7, 10]:
            score += 10
        
        # Benefic planets in 2nd from UL (+5 each, max +15)
        benefic_count_2nd = sum(1 for p in second_planets if p['planet'] in BENEFICS)
        score += min(benefic_count_2nd * 5, 15)
        
        # Malefic planets in 8th from UL (-5 each, max -15)
        malefic_count_8th = sum(1 for p in eighth_planets if p['planet'] in MALEFICS)
        score -= min(malefic_count_8th * 5, 15)
        
        # Benefic aspects (+3 each, max +12)
        score += min(len(benefic_aspects) * 3, 12)
        
        # Malefic aspects (-3 each, max -12)
        score -= min(len(malefic_aspects) * 3, 12)
        
        # Clamp to 0-100
        return max(0.0, min(100.0, score))
    
    def _calculate_a7_strength(self, a7_sign: int, a7_lord: str, a7_lord_data: Dict) -> float:
        """Calculate A7 strength score (0-100)."""
        score = 50.0
        
        # A7 lord dignity
        dignity = a7_lord_data.get('dignity', 'Neutral')
        if dignity == 'Exalted':
            score += 15
        elif dignity == 'Own':
            score += 10
        elif dignity == 'Debilitated':
            score -= 15
        
        # A7 lord house position
        a7_lord_house = calculate_house_from_lagna(a7_lord_data['sign_number'], self.lagna_sign)
        if a7_lord_house in [1, 4, 7, 10]:
            score += 10
        
        return max(0.0, min(100.0, score))
    
    def _get_strength_level(self, score: float) -> StrengthLevel:
        """Convert numeric score to strength level."""
        if score >= 75:
            return StrengthLevel.EXCELLENT
        elif score >= 60:
            return StrengthLevel.GOOD
        elif score >= 40:
            return StrengthLevel.MODERATE
        elif score >= 25:
            return StrengthLevel.WEAK
        else:
            return StrengthLevel.CHALLENGED
    
    def _interpret_2nd_from_ul(self, planets: List, sign: int) -> str:
        """Interpret 2nd from UL (spouse family/wealth)."""
        if not planets:
            return "Neutral - No planets indicate standard family background"
        
        benefics = [p for p in planets if p['planet'] in BENEFICS]
        malefics = [p for p in planets if p['planet'] in MALEFICS]
        
        if len(benefics) > len(malefics):
            return f"Favorable - {', '.join([p['planet'] for p in benefics])} indicate wealth and supportive family"
        elif len(malefics) > len(benefics):
            return f"Challenging - {', '.join([p['planet'] for p in malefics])} may indicate family issues"
        else:
            return "Mixed influences on spouse family and wealth"
    
    def _interpret_8th_from_ul(self, planets: List, sign: int) -> str:
        """Interpret 8th from UL (marriage stability)."""
        if not planets:
            return "Stable - No planets indicate smooth marriage longevity"
        
        malefics = [p for p in planets if p['planet'] in MALEFICS]
        
        if malefics:
            return f"Requires attention - {', '.join([p['planet'] for p in malefics])} indicate need for care in marriage"
        else:
            return "Generally favorable for marriage longevity"
    
    def _generate_ul_interpretation(
        self,
        ul_sign: int,
        ul_lord: str,
        ul_lord_dignity: str,
        strength_score: float,
        benefic_aspects: List,
        malefic_aspects: List
    ) -> str:
        """Generate comprehensive UL interpretation."""
        interpretation = f"Upapada Lagna in {get_sign_name(ul_sign)} indicates the marriage lagna. "
        
        if strength_score >= 70:
            interpretation += "Very strong UL suggests harmonious married life with good prospects. "
        elif strength_score >= 50:
            interpretation += "Moderately strong UL indicates positive married life with some adjustments. "
        else:
            interpretation += "Challenged UL suggests careful partner selection and conscious effort in marriage. "
        
        interpretation += f"UL lord {ul_lord} ({ul_lord_dignity}) shows the quality of marriage partnership. "
        
        if benefic_aspects:
            interpretation += f"Benefic aspects from {', '.join(benefic_aspects)} provide protection and harmony. "
        
        if malefic_aspects:
            interpretation += f"Malefic aspects from {', '.join(malefic_aspects)} require awareness and mitigation strategies. "
        
        return interpretation
    
    def _generate_recommendations(self, strength_score: float, malefic_aspects: List) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []
        
        if strength_score < 40:
            recommendations.append("Consider compatibility analysis before marriage")
            recommendations.append("Pre-marital counseling recommended")
        
        if malefic_aspects:
            recommendations.append("Perform remedial measures for malefic influences")
            recommendations.append("Choose auspicious muhurta for marriage")
        
        if strength_score >= 70:
            recommendations.append("Excellent marriage prospects - proceed with confidence")
        
        recommendations.append("Analyze Darakaraka and D9 chart for complete picture")
        
        return recommendations
    
    def _analyze_sign_relationship(self, sign1: int, sign2: int) -> str:
        """Analyze relationship between two signs."""
        distance = (sign1 - sign2) % 12 + 1
        
        relationships = {
            1: "Same sign - very strong connection",
            2: "2nd house - wealth and resource connection",
            5: "Trine (5th) - harmonious relationship",
            7: "Opposition (7th) - balancing dynamic",
            9: "Trine (9th) - fortunate connection",
            10: "10th house - career/status connection"
        }
        
        return relationships.get(distance, f"{distance} houses apart")
    
    def _assess_planet_position(self, house: int, dignity: str) -> str:
        """Assess quality of planet position."""
        kendras = [1, 4, 7, 10]
        trikonas = [1, 5, 9]
        
        quality = []
        
        if house in kendras:
            quality.append("Kendra (strong)")
        if house in trikonas:
            quality.append("Trikona (auspicious)")
        
        if dignity in ['Exalted', 'Own']:
            quality.append(f"{dignity} (excellent)")
        elif dignity == 'Debilitated':
            quality.append("Debilitated (challenged)")
        
        return ", ".join(quality) if quality else "Neutral position"
    
    def _analyze_a7_ul_connection(self, houses_apart: int) -> str:
        """Analyze connection between A7 and UL."""
        if houses_apart == 0:
            return "Same house - perception matches reality"
        elif houses_apart <= 2:
            return "Close connection - perception aligns with reality"
        elif houses_apart in [6, 7]:
            return "Opposition - public view differs from private reality"
        else:
            return f"{houses_apart} houses apart - moderate difference in perception"
    
    def _generate_a7_interpretation(self, a7_sign: int, a7_lord: str, strength_score: float) -> str:
        """Generate A7 interpretation."""
        interpretation = f"A7 Arudha in {get_sign_name(a7_sign)} shows how marriage is perceived publicly. "
        
        if strength_score >= 70:
            interpretation += "Strong A7 indicates favorable public image of marriage. "
        elif strength_score >= 50:
            interpretation += "Moderate A7 suggests balanced public perception. "
        else:
            interpretation += "Challenged A7 may indicate public scrutiny or unconventional marriage image. "
        
        interpretation += f"A7 lord {a7_lord} influences how others view the partnership."
        
        return interpretation
    
    def _generate_public_perception(self, a7_sign: int, strength_score: float) -> str:
        """Generate public perception analysis."""
        if strength_score >= 70:
            return "Marriage viewed favorably by society - respected partnership"
        elif strength_score >= 50:
            return "Marriage seen as normal and acceptable by society"
        else:
            return "Marriage may face social challenges or unconventional perceptions"
    
    # ==============================================================================
    # GENERIC ARUDHA PADA CALCULATION (ALL 12 HOUSES)
    # ==============================================================================
    
    def calculate_arudha_pada(self, house_number: int) -> Dict[str, Any]:
        """
        Calculate Arudha Pada for any house (1-12) using Jaimini formula.
        
        Algorithm:
        1. Find lord of house H
        2. Count distance from H to where lord is placed
        3. Count same distance from lord's position → Arudha Pada
        4. Exception: If Arudha = same house OR 7th from it → Add 10 houses
        
        Args:
            house_number: House to calculate Arudha for (1-12)
            
        Returns:
            Dict with Arudha Pada details
        """
        logger.debug(f"Calculating Arudha Pada for house {house_number}")
        
        # Step 1: Find the house sign and its lord
        house_sign = normalize_sign(self.lagna_sign + house_number - 1)
        house_lord = get_sign_lord(house_sign)
        
        logger.debug(f"House {house_number} is {get_sign_name(house_sign)}, lord is {house_lord}")
        
        # Step 2: Find where the house lord is positioned
        if house_lord not in self.planets:
            raise ValueError(f"House lord {house_lord} not found in chart data")
        
        house_lord_data = self.planets[house_lord]
        house_lord_sign = house_lord_data['sign_number']
        house_lord_house = calculate_house_from_lagna(house_lord_sign, self.lagna_sign)
        
        logger.debug(f"{house_lord} is in house {house_lord_house}")
        
        # Step 3: Calculate distance from house to its lord
        distance = (house_lord_house - house_number) % 12
        if distance == 0:
            distance = 12  # Same house counts as 12
        
        logger.debug(f"Distance from house {house_number} to its lord: {distance}")
        
        # Step 4: Count same distance from lord's position
        arudha_sign_preliminary = normalize_sign(house_lord_sign + distance)
        
        # Step 5: Apply Jaimini exceptions
        seventh_from_house = (house_number + 6) % 12
        if seventh_from_house == 0:
            seventh_from_house = 12
        
        arudha_house_preliminary = calculate_house_from_lagna(arudha_sign_preliminary, self.lagna_sign)
        
        # Exception: If Arudha falls in same house OR 7th from it
        if arudha_house_preliminary == house_number or arudha_house_preliminary == seventh_from_house:
            logger.debug(f"Exception triggered: Arudha in {arudha_house_preliminary}, adding 10 houses")
            arudha_sign = normalize_sign(arudha_sign_preliminary + 9)  # Add 10 houses (9 positions ahead)
        else:
            arudha_sign = arudha_sign_preliminary
        
        arudha_house = calculate_house_from_lagna(arudha_sign, self.lagna_sign)
        arudha_name = get_sign_name(arudha_sign)
        arudha_lord = get_sign_lord(arudha_sign)
        
        logger.info(f"Arudha Pada for house {house_number}: {arudha_name} (House {arudha_house})")
        
        # Get planets in Arudha
        planets_in_arudha = self._get_planets_in_sign(arudha_sign)
        planet_names = [p['planet'] for p in planets_in_arudha]
        
        return {
            'house_number': house_number,
            'arudha_pada_house': arudha_house,
            'arudha_pada_sign': arudha_name,
            'arudha_pada_lord': arudha_lord,
            'planets_in_arudha': planet_names
        }
    
    def calculate_all_arudha_padas(self) -> Dict[str, Dict[str, Any]]:
        """
        Calculate all 12 Arudha Padas (AL + A2-A12).
        
        Returns:
            Dict with keys 'AL', 'A2', ..., 'A12' containing Arudha details
        """
        logger.info("Calculating all 12 Arudha Padas")
        
        # House significations for interpretation
        HOUSE_SIGNIFICATIONS = {
            1: "Self, personality, public image",
            2: "Wealth, family, speech, food",
            3: "Siblings, courage, efforts, communication",
            4: "Mother, home, happiness, property",
            5: "Children, creativity, intelligence, romance",
            6: "Enemies, diseases, service, obstacles",
            7: "Spouse, partnerships, marriage",
            8: "Longevity, transformation, occult, inheritance",
            9: "Father, luck, dharma, higher learning",
            10: "Career, status, reputation, authority",
            11: "Gains, income, friends, aspirations",
            12: "Losses, expenses, liberation, spouse's family"
        }
        
        arudha_padas = {}
        
        for house_num in range(1, 13):
            # Calculate Arudha Pada for this house
            arudha_data = self.calculate_arudha_pada(house_num)
            
            # Generate key name
            if house_num == 1:
                key = "AL"
                name = "Arudha Lagna"
            else:
                key = f"A{house_num}"
                name = f"Arudha of {house_num}th House"
            
            # Build complete result
            arudha_padas[key] = {
                'name': name,
                'house_number': house_num,
                'arudha_pada_house': arudha_data['arudha_pada_house'],
                'arudha_pada_sign': arudha_data['arudha_pada_sign'],
                'arudha_pada_lord': arudha_data['arudha_pada_lord'],
                'planets_in_arudha': arudha_data['planets_in_arudha'],
                'signification': HOUSE_SIGNIFICATIONS[house_num],
                'interpretation': self._generate_arudha_interpretation(
                    house_num,
                    arudha_data['arudha_pada_house'],
                    arudha_data['planets_in_arudha']
                )
            }
        
        logger.info("Completed calculation of all 12 Arudha Padas")
        return arudha_padas
    
    def _generate_arudha_interpretation(self, house_num: int, arudha_house: int, planets: List[str]) -> str:
        """
        Generate interpretation for Arudha Pada.
        
        Args:
            house_num: Original house (1-12)
            arudha_house: Where Arudha falls (1-12)
            planets: Planets in Arudha pada
            
        Returns:
            Interpretation string
        """
        # Base interpretations for each house
        INTERPRETATIONS = {
            1: "Shows public image and how the world perceives you",
            2: "Reveals material wealth manifestation and family's perception",
            3: "Indicates visible courage, efforts, and sibling relationships",
            4: "Shows physical property, home environment, and mother's status",
            5: "Reveals manifest creativity, children's success, and romantic results",
            6: "Indicates work environment, service quality, and health perception",
            7: "Shows visible partnership quality and how spouse appears",
            8: "Reveals inheritance patterns and transformation outcomes",
            9: "Indicates father's status, spiritual reputation, and dharma results",
            10: "Shows career success, public reputation, and professional standing",
            11: "Reveals income sources, friendship circles, and gains manifestation",
            12: "Shows spouse's family nature, spiritual progress (Upapada)"
        }
        
        base_interp = INTERPRETATIONS[house_num]
        
        # Add planet influences
        if planets:
            planet_str = ", ".join(planets)
            base_interp += f". Influenced by {planet_str} positioned in {arudha_house}th house"
            
            # Add specific planet effects (brief)
            if "Jupiter" in planets:
                base_interp += " - Jupiter brings expansion and wisdom"
            elif "Saturn" in planets:
                base_interp += " - Saturn adds discipline and delays"
            elif "Mars" in planets:
                base_interp += " - Mars brings energy and drive"
            elif "Venus" in planets:
                base_interp += " - Venus adds grace and harmony"
        
        return base_interp


# ==============================================================================
# CONVENIENCE FUNCTIONS
# ==============================================================================

def calculate_upapada_lagna(chart_data: Dict) -> UpapadaLagnaResult:
    """
    Convenience function to calculate Upapada Lagna.
    
    Args:
        chart_data: Chart data dictionary
        
    Returns:
        UpapadaLagnaResult
    """
    calculator = UpapadaCalculator(chart_data)
    return calculator.calculate_upapada_lagna()


def calculate_a7_arudha(chart_data: Dict, upapada_result: Optional[UpapadaLagnaResult] = None) -> A7ArudhaResult:
    """
    Convenience function to calculate A7 Arudha.
    
    Args:
        chart_data: Chart data dictionary
        upapada_result: Optional pre-calculated UL result
        
    Returns:
        A7ArudhaResult
    """
    calculator = UpapadaCalculator(chart_data)
    return calculator.calculate_a7_arudha(upapada_result)
