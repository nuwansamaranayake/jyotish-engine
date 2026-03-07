"""
Vedic Aspect Calculator

Enterprise-grade implementation of Vedic (Jyotish) aspect system with:
- Planet-specific aspect patterns (Mars 4,7,8 | Jupiter 5,7,9 | Saturn 3,7,10)
- Orb-based strength calculation
- Applying/separating detection
- Retrograde consideration
- Comprehensive logging

Based on classical texts: Brihat Parashara Hora Shastra, Jaimini Sutras
"""

import logging
from typing import List, Dict, Tuple, Optional
from enum import Enum

from ..models.transit_extended import (
    VedicAspect,
    AspectStrength,
    AspectPattern,
    AspectType,
    AspectNature,
    PlanetEnum
)


logger = logging.getLogger(__name__)


class VedicAspectCalculator:
    """
    Calculate Vedic (Parashari & Jaimini) aspects between planets.
    
    Implements traditional Jyotish aspect rules where planets aspect
    specific houses from their position, not just degree-based aspects.
    
    SOLID Principles:
    - Single Responsibility: Only handles aspect calculations
    - Open/Closed: Extensible for new aspect types
    - Liskov Substitution: Can be subclassed for variants
    - Interface Segregation: Clean, focused interface
    - Dependency Inversion: Depends on abstractions (models)
    """
    
    # Vedic aspect patterns: which houses each planet aspects
    ASPECT_PATTERNS = {
        "Mars": [4, 7, 8],       # 4th, 7th, 8th houses from position
        "Jupiter": [5, 7, 9],     # 5th, 7th, 9th houses (Guru Drishti)
        "Saturn": [3, 7, 10],     # 3rd, 7th, 10th houses (Shani Drishti)
        "Rahu": [5, 7, 9],        # Same as Jupiter
        "Ketu": [5, 7, 9],        # Same as Jupiter
        # All other planets (Sun, Moon, Mercury, Venus) aspect 7th only
        "default": [7]
    }
    
    # Orb tolerance for aspects (degrees)
    DEFAULT_ORB = 8.0  # Standard orb for aspects
    TIGHT_ORB = 5.0    # Tight orb for special aspects
    
    # Vedic signs for house calculation
    SIGNS = [
        "Aries", "Taurus", "Gemini", "Cancer",
        "Leo", "Virgo", "Libra", "Scorpio",
        "Sagittarius", "Capricorn", "Aquarius", "Pisces"
    ]
    
    # Planet natures for aspect interpretation
    PLANET_NATURES = {
        "Sun": "malefic",      # Natural malefic
        "Moon": "benefic",     # Natural benefic
        "Mars": "malefic",     # Natural malefic
        "Mercury": "neutral",  # Neutral (benefic when with benefics)
        "Jupiter": "benefic",  # Great benefic
        "Venus": "benefic",    # Lesser benefic
        "Saturn": "malefic",   # Great malefic
        "Rahu": "malefic",     # Shadow planet, malefic
        "Ketu": "malefic"      # Shadow planet, malefic
    }
    
    def __init__(self, orb_tolerance: float = DEFAULT_ORB):
        """
        Initialize Vedic aspect calculator.
        
        Args:
            orb_tolerance: Maximum orb for aspects in degrees
        """
        self.orb_tolerance = orb_tolerance
        logger.info(f"VedicAspectCalculator initialized with orb tolerance: {orb_tolerance}°")
    
    def calculate_aspects(
        self,
        planets: Dict[str, Dict[str, float]],
        include_applying: bool = True
    ) -> List[VedicAspect]:
        """
        Calculate all Vedic aspects between planets.
        
        Args:
            planets: Dict mapping planet names to their data
                    {'longitude': float, 'speed': float, 'is_retrograde': bool}
            include_applying: Whether to calculate applying/separating status
        
        Returns:
            List of VedicAspect objects
        
        Raises:
            ValueError: If planet data is invalid
        """
        if not planets:
            raise ValueError("planets dictionary cannot be empty")
        
        aspects = []
        planet_names = list(planets.keys())
        
        for i, aspecting_planet in enumerate(planet_names):
            aspecting_data = planets[aspecting_planet]
            
            # Validate planet data
            self._validate_planet_data(aspecting_planet, aspecting_data)
            
            aspecting_lon = aspecting_data['longitude']
            
            # Get aspect pattern for this planet
            aspect_houses = self._get_aspect_pattern(aspecting_planet)
            
            for aspected_planet in planet_names:
                if aspecting_planet == aspected_planet:
                    continue  # Planet doesn't aspect itself
                
                aspected_data = planets[aspected_planet]
                aspected_lon = aspected_data['longitude']
                
                # Calculate house difference
                house_diff = self._calculate_house_difference(aspecting_lon, aspected_lon)
                
                # Check if this house difference is in the aspect pattern
                if house_diff in aspect_houses:
                    # Calculate orb
                    orb = self._calculate_orb(aspecting_lon, aspected_lon, house_diff)
                    
                    # Check if within orb tolerance
                    if orb <= self.orb_tolerance:
                        # Determine if applying or separating
                        is_applying = False
                        if include_applying:
                            is_applying = self._is_applying(
                                aspecting_data, aspected_data, house_diff
                            )
                        
                        # Calculate strength
                        strength = self._calculate_strength(
                            orb, house_diff, aspecting_planet, aspected_planet
                        )
                        
                        # Determine aspect type
                        aspect_type = self._determine_aspect_type(house_diff)
                        
                        # Determine nature
                        nature = self._determine_nature(aspecting_planet, aspected_planet)
                        
                        # Generate interpretation
                        interpretation = self._generate_interpretation(
                            aspecting_planet, aspected_planet, house_diff, orb, strength
                        )
                        
                        # Remove any prefix (T_ or N_) from planet names for enum
                        clean_aspecting = aspecting_planet.replace("T_", "").replace("N_", "")
                        clean_aspected = aspected_planet.replace("T_", "").replace("N_", "")
                        
                        aspect = VedicAspect(
                            aspecting_planet=PlanetEnum(clean_aspecting),
                            aspecting_longitude=aspecting_lon,
                            aspected_planet=PlanetEnum(clean_aspected),
                            aspected_longitude=aspected_lon,
                            aspect_type=aspect_type,
                            house_difference=house_diff,
                            orb=orb,
                            is_exact=orb < 1.0,
                            is_applying=is_applying,
                            strength=strength,
                            nature=nature,
                            interpretation=interpretation
                        )
                        
                        aspects.append(aspect)
                        
                        logger.debug(
                            f"Aspect found: {aspecting_planet} -> {aspected_planet} "
                            f"(house {house_diff}, orb {orb:.2f}°, strength {strength:.1f})"
                        )
        
        logger.info(f"Calculated {len(aspects)} Vedic aspects")
        return aspects
    
    def calculate_aspect_pattern(
        self,
        planet_name: str,
        all_aspects: List[VedicAspect]
    ) -> AspectPattern:
        """
        Calculate aspect pattern for a specific planet.
        
        Args:
            planet_name: Name of the planet
            all_aspects: All aspects in the chart
        
        Returns:
            AspectPattern showing aspects cast and received
        """
        aspects_cast = [
            a for a in all_aspects 
            if a.aspecting_planet.value == planet_name
        ]
        
        aspects_received = [
            a for a in all_aspects 
            if a.aspected_planet.value == planet_name
        ]
        
        # Find strongest aspects
        strongest_cast = max(aspects_cast, key=lambda a: a.strength) if aspects_cast else None
        strongest_received = max(aspects_received, key=lambda a: a.strength) if aspects_received else None
        
        # Determine overall balance
        balance = self._calculate_aspect_balance(aspects_cast, aspects_received)
        
        return AspectPattern(
            planet=PlanetEnum(planet_name),
            aspects_cast=aspects_cast,
            aspects_received=aspects_received,
            total_aspects_cast=len(aspects_cast),
            total_aspects_received=len(aspects_received),
            strongest_aspect_cast=strongest_cast,
            strongest_aspect_received=strongest_received,
            overall_aspect_balance=balance
        )
    
    def _get_aspect_pattern(self, planet: str) -> List[int]:
        """Get aspect pattern for planet."""
        # Remove any prefix (T_ or N_) from planet name
        clean_planet = planet.replace("T_", "").replace("N_", "")
        return self.ASPECT_PATTERNS.get(clean_planet, self.ASPECT_PATTERNS["default"])
    
    def _calculate_house_difference(self, from_lon: float, to_lon: float) -> int:
        """
        Calculate house difference (1-12) between two longitudes.
        
        In Vedic astrology, houses are 30° each starting from the planet's position.
        
        Args:
            from_lon: Longitude of aspecting planet
            to_lon: Longitude of aspected planet
        
        Returns:
            House number (1-12) where 1 = same house, 7 = opposite, etc.
        """
        # Convert to signs (0-11)
        from_sign = int(from_lon / 30)
        to_sign = int(to_lon / 30)
        
        # Calculate difference
        diff = (to_sign - from_sign) % 12
        
        # Convert to house number (1-12 instead of 0-11)
        house_diff = diff + 1 if diff != 0 else 12
        
        return house_diff if house_diff <= 12 else house_diff - 12
    
    def _calculate_orb(self, from_lon: float, to_lon: float, house_diff: int) -> float:
        """
        Calculate orb (angular distance from exact aspect).
        
        For Vedic aspects, we calculate the deviation from the exact
        house cusp based aspect.
        """
        # Expected angle for this house aspect
        expected_angle = (house_diff - 1) * 30
        
        # Actual angular distance
        actual_angle = (to_lon - from_lon) % 360
        
        # Orb is deviation from expected
        orb = abs(actual_angle - expected_angle)
        
        # Handle wrap-around (e.g., 358° should be 2°)
        if orb > 180:
            orb = 360 - orb
        
        return orb
    
    def _is_applying(
        self,
        aspecting_data: Dict,
        aspected_data: Dict,
        house_diff: int
    ) -> bool:
        """
        Determine if aspect is applying (forming) or separating.
        
        An aspect is applying if the faster planet is moving toward
        the exact aspect angle.
        """
        # Get speeds (daily motion)
        aspecting_speed = aspecting_data.get('speed', 0)
        aspected_speed = aspected_data.get('speed', 0)
        
        # Account for retrograde motion (speed is negative)
        aspecting_retro = aspecting_data.get('is_retrograde', False)
        aspected_retro = aspected_data.get('is_retrograde', False)
        
        # If retrograde, effective speed is negative
        if aspecting_retro:
            aspecting_speed = -abs(aspecting_speed)
        if aspected_retro:
            aspected_speed = -abs(aspected_speed)
        
        # Relative speed determines applying/separating
        relative_speed = aspecting_speed - aspected_speed
        
        # If aspecting planet is moving faster in the direction of aspect, it's applying
        return relative_speed > 0
    
    def _calculate_strength(
        self,
        orb: float,
        house_diff: int,
        aspecting_planet: str,
        aspected_planet: str
    ) -> float:
        """
        Calculate aspect strength (0-100) based on multiple factors.
        
        Factors:
        1. Orb (tighter = stronger)
        2. Aspect type (7th = strongest, special aspects next, others moderate)
        3. Planet strength (natural strength of aspecting planet)
        """
        # Remove prefixes for lookups
        clean_aspecting = aspecting_planet.replace("T_", "").replace("N_", "")
        
        # Base strength from orb (inverse relationship)
        orb_strength = max(0, 100 * (1 - orb / self.orb_tolerance))
        
        # Weight based on aspect type
        aspect_weight = 1.0
        if house_diff == 7:  # Opposition - strongest
            aspect_weight = 1.0
        elif house_diff in [4, 8] and clean_aspecting == "Mars":  # Mars special
            aspect_weight = 0.9
        elif house_diff in [3, 10] and clean_aspecting == "Saturn":  # Saturn special
            aspect_weight = 0.9
        elif house_diff in [5, 9]:  # Trines - very strong
            aspect_weight = 0.95
        else:
            aspect_weight = 0.85
        
        # Planet strength modifier (simplified - in full version would use Shadbala)
        planet_strength = {
            "Sun": 0.9, "Moon": 0.8, "Mars": 0.95,
            "Mercury": 0.85, "Jupiter": 1.0, "Venus": 0.85,
            "Saturn": 0.9, "Rahu": 0.8, "Ketu": 0.8
        }.get(clean_aspecting, 0.85)
        
        # Calculate final strength
        final_strength = orb_strength * aspect_weight * planet_strength
        
        return min(100.0, max(0.0, final_strength))
    
    def _determine_aspect_type(self, house_diff: int) -> AspectType:
        """Determine aspect type from house difference."""
        if house_diff == 7:
            return AspectType.OPPOSITION
        elif house_diff in [5, 9]:
            return AspectType.TRINE
        else:
            return AspectType.SPECIAL
    
    def _determine_nature(self, aspecting_planet: str, aspected_planet: str) -> AspectNature:
        """
        Determine aspect nature (benefic/malefic/neutral).
        
        Rules:
        - Benefic to benefic = benefic
        - Malefic to malefic = neutral (two malefics can stabilize)
        - Benefic to malefic = beneficial influence
        - Malefic to benefic = challenging influence
        """
        # Remove prefixes for lookups
        clean_aspecting = aspecting_planet.replace("T_", "").replace("N_", "")
        clean_aspected = aspected_planet.replace("T_", "").replace("N_", "")
        
        aspecting_nature = self.PLANET_NATURES.get(clean_aspecting, "neutral")
        aspected_nature = self.PLANET_NATURES.get(clean_aspected, "neutral")
        
        if aspecting_nature == "benefic" and aspected_nature == "benefic":
            return AspectNature.BENEFIC
        elif aspecting_nature == "malefic" and aspected_nature == "malefic":
            return AspectNature.NEUTRAL
        elif aspecting_nature == "benefic":
            return AspectNature.BENEFIC
        elif aspecting_nature == "malefic":
            return AspectNature.MALEFIC
        else:
            return AspectNature.NEUTRAL
    
    def _generate_interpretation(
        self,
        aspecting_planet: str,
        aspected_planet: str,
        house_diff: int,
        orb: float,
        strength: float
    ) -> str:
        """Generate human-readable interpretation."""
        # Remove prefixes for display
        clean_aspecting = aspecting_planet.replace("T_", "").replace("N_", "")
        clean_aspected = aspected_planet.replace("T_", "").replace("N_", "")
        
        ordinal = ["", "1st", "2nd", "3rd", "4th", "5th", "6th", "7th",
                   "8th", "9th", "10th", "11th", "12th"][house_diff]
        
        strength_desc = "powerful" if strength > 70 else "moderate" if strength > 40 else "weak"
        orb_desc = "exact" if orb < 1 else "close" if orb < 3 else "wide"
        
        return (
            f"{clean_aspecting} casts {orb_desc} aspect to {clean_aspected} "
            f"({ordinal} house aspect, {strength_desc} influence)"
        )
    
    def _calculate_aspect_balance(
        self,
        aspects_cast: List[VedicAspect],
        aspects_received: List[VedicAspect]
    ) -> str:
        """Calculate overall aspect balance."""
        all_aspects = aspects_cast + aspects_received
        
        if not all_aspects:
            return "neutral"
        
        benefic_count = sum(1 for a in all_aspects if a.nature == AspectNature.BENEFIC)
        malefic_count = sum(1 for a in all_aspects if a.nature == AspectNature.MALEFIC)
        
        if benefic_count > malefic_count * 1.5:
            return "predominantly benefic"
        elif malefic_count > benefic_count * 1.5:
            return "predominantly malefic"
        else:
            return "balanced"
    
    def _validate_planet_data(self, planet_name: str, data: Dict) -> None:
        """Validate planet data structure."""
        required_keys = {'longitude', 'speed', 'is_retrograde'}
        missing = required_keys - set(data.keys())
        
        if missing:
            raise ValueError(
                f"Planet {planet_name} missing required data: {missing}"
            )
        
        if not (0 <= data['longitude'] < 360):
            raise ValueError(
                f"Planet {planet_name} longitude {data['longitude']} out of range [0, 360)"
            )
