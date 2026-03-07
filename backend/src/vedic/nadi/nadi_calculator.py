"""
Nadi Calculator - Amsha Determination and Karmic Analysis

High-performance calculator for determining Nadi amshas and
interpreting karmic patterns for any planetary position.
"""

from dataclasses import dataclass
from typing import Optional, Dict, List
from functools import lru_cache

from .nadi_config import (
    AmshaInfo,
    get_amsha_150,
    get_amsha_249,
    get_theme_for_amsha,
    NADI_150_DIVISION_TABLE,
    NADI_249_DIVISION_TABLE,
)


@dataclass
class NadiAmshaInfo:
    """
    Complete Nadi amsha information for a planetary position.
    
    Attributes:
        longitude: Absolute longitude (0-360)
        amsha_150: 150-fold amsha number
        amsha_249: 249-fold amsha number (finer division)
        theme_number: Primary karmic theme number (1-150)
        theme_name: Name of the karmic theme
        theme_description: Detailed theme description
        theme_category: Theme category (e.g., "Spiritual", "Material", "Karmic")
        special_flags: List of special amsha flags (Kalpavriksha, Raja Yoga, etc.)
        strength: Theme strength (0-100)
        positive_significations: Positive karmic significations
        challenging_significations: Challenging karmic patterns
        remedial_measures: Suggested remedies for challenges
    """
    longitude: float
    amsha_150: int
    amsha_249: int
    theme_number: int
    theme_name: str
    theme_description: str
    theme_category: str
    special_flags: List[str]
    strength: int
    positive_significations: List[str]
    challenging_significations: List[str]
    remedial_measures: List[str]


class NadiCalculator:
    """
    Calculator for Nadi astrology amsha analysis.
    
    This class provides efficient amsha determination and
    karmic theme interpretation for any planetary position.
    """
    
    @staticmethod
    @lru_cache(maxsize=10000)
    def get_amsha(longitude: float, division: int = 150) -> NadiAmshaInfo:
        """
        Get complete Nadi amsha information for a given longitude.
        
        Args:
            longitude: Absolute longitude in degrees (0-360)
            division: Division system to use (150 or 249, default 150)
            
        Returns:
            NadiAmshaInfo object with complete amsha and theme details
        """
        # Normalize longitude
        longitude = longitude % 360.0
        
        # Get amsha information for both division systems
        amsha_150_info = get_amsha_150(longitude)
        amsha_249_info = get_amsha_249(longitude)
        
        # Primary amsha number (use 150 as standard)
        primary_amsha = amsha_150_info.number
        
        # Get theme information (from nadi_themes.py)
        theme_data = get_theme_for_amsha(primary_amsha)
        
        if theme_data is None:
            # Fallback theme if not found
            theme_data = NadiCalculator._get_fallback_theme(primary_amsha)
        
        # Extract special flags
        special_flags = NadiCalculator._extract_special_flags(
            primary_amsha, longitude
        )
        
        # Calculate theme strength based on longitude precision
        strength = NadiCalculator._calculate_theme_strength(
            longitude, amsha_150_info
        )
        
        return NadiAmshaInfo(
            longitude=longitude,
            amsha_150=amsha_150_info.number,
            amsha_249=amsha_249_info.number,
            theme_number=primary_amsha,
            theme_name=theme_data.get('name', 'Unknown Theme'),
            theme_description=theme_data.get('description', ''),
            theme_category=theme_data.get('category', 'General'),
            special_flags=special_flags,
            strength=strength,
            positive_significations=theme_data.get('positive', []),
            challenging_significations=theme_data.get('challenging', []),
            remedial_measures=theme_data.get('remedies', [])
        )
    
    @staticmethod
    def get_amsha_for_planet(
        planet_name: str,
        planet_longitude: float
    ) -> NadiAmshaInfo:
        """
        Get Nadi amsha information for a specific planet.
        
        Args:
            planet_name: Name of the planet
            planet_longitude: Longitude of the planet
            
        Returns:
            NadiAmshaInfo for the planet
        """
        return NadiCalculator.get_amsha(planet_longitude)
    
    @staticmethod
    def analyze_planetary_amshas(
        planet_positions: Dict[str, float]
    ) -> Dict[str, NadiAmshaInfo]:
        """
        Analyze Nadi amshas for all planets in a chart.
        
        Args:
            planet_positions: Dictionary mapping planet names to longitudes
            
        Returns:
            Dictionary mapping planet names to NadiAmshaInfo
        """
        results = {}
        
        for planet_name, longitude in planet_positions.items():
            results[planet_name] = NadiCalculator.get_amsha(longitude)
        
        return results
    
    @staticmethod
    def find_planets_in_amsha(
        planet_positions: Dict[str, float],
        amsha_number: int,
        division: int = 150
    ) -> List[str]:
        """
        Find all planets in a specific amsha.
        
        Args:
            planet_positions: Dictionary of planet longitudes
            amsha_number: Amsha number to search for
            division: Division system (150 or 249)
            
        Returns:
            List of planet names in the specified amsha
        """
        planets_in_amsha = []
        
        for planet_name, longitude in planet_positions.items():
            amsha_info = NadiCalculator.get_amsha(longitude, division)
            
            if division == 150 and amsha_info.amsha_150 == amsha_number:
                planets_in_amsha.append(planet_name)
            elif division == 249 and amsha_info.amsha_249 == amsha_number:
                planets_in_amsha.append(planet_name)
        
        return planets_in_amsha
    
    @staticmethod
    def get_dominant_themes(
        planet_positions: Dict[str, float],
        top_n: int = 5
    ) -> List[Dict]:
        """
        Get the most dominant karmic themes in a chart.
        
        Analyzes all planetary amshas and identifies the most
        frequently occurring themes.
        
        Args:
            planet_positions: Dictionary of planet longitudes
            top_n: Number of top themes to return
            
        Returns:
            List of dictionaries with theme info and planet count
        """
        theme_counts = {}
        theme_planets = {}
        
        for planet_name, longitude in planet_positions.items():
            amsha_info = NadiCalculator.get_amsha(longitude)
            theme_num = amsha_info.theme_number
            theme_name = amsha_info.theme_name
            
            key = (theme_num, theme_name)
            theme_counts[key] = theme_counts.get(key, 0) + 1
            
            if key not in theme_planets:
                theme_planets[key] = []
            theme_planets[key].append(planet_name)
        
        # Sort by frequency
        sorted_themes = sorted(
            theme_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )[:top_n]
        
        result = []
        for (theme_num, theme_name), count in sorted_themes:
            result.append({
                'theme_number': theme_num,
                'theme_name': theme_name,
                'planet_count': count,
                'planets': theme_planets[(theme_num, theme_name)]
            })
        
        return result
    
    @staticmethod
    def _get_fallback_theme(amsha_number: int) -> Dict:
        """
        Generate fallback theme if theme data not found.
        
        Args:
            amsha_number: Amsha number
            
        Returns:
            Basic theme dictionary
        """
        # General categorization based on amsha number
        if amsha_number <= 30:
            category = "Foundation"
            description = "Establishing roots and building foundations"
        elif amsha_number <= 60:
            category = "Growth"
            description = "Expansion and development phase"
        elif amsha_number <= 90:
            category = "Expression"
            description = "Manifestation and creative expression"
        elif amsha_number <= 120:
            category = "Transformation"
            description = "Change and evolution"
        else:
            category = "Completion"
            description = "Culmination and legacy"
        
        return {
            'name': f"Theme {amsha_number}",
            'description': description,
            'category': category,
            'positive': ["Growth opportunities", "Learning experiences"],
            'challenging': ["Requires patience", "Needs conscious effort"],
            'remedies': ["Meditation", "Self-reflection", "Charitable acts"]
        }
    
    @staticmethod
    def _extract_special_flags(amsha_number: int, longitude: float) -> List[str]:
        """
        Extract special amsha flags for the position.
        
        Certain amshas are considered especially auspicious or significant.
        
        Args:
            amsha_number: Amsha number
            longitude: Longitude
            
        Returns:
            List of special flag names
        """
        flags = []
        
        # Kalpavriksha amshas (wish-fulfilling) - every 15th amsha
        if amsha_number % 15 == 0:
            flags.append("Kalpavriksha")
        
        # Raja Yoga amshas (power and authority) - specific amshas
        raja_yoga_amshas = [5, 10, 25, 30, 45, 60, 75, 90, 105, 120, 135, 150]
        if amsha_number in raja_yoga_amshas:
            flags.append("Raja Yoga")
        
        # Moksha amshas (spiritual liberation) - every 30th amsha
        if amsha_number % 30 == 0:
            flags.append("Moksha")
        
        # Pushkara Navamsa equivalent (highly auspicious)
        # Corresponds to specific degree ranges
        pushkara_ranges = [
            (10, 12), (40, 42), (70, 72), (100, 102),
            (130, 132), (160, 162), (190, 192), (220, 222),
            (250, 252), (280, 282), (310, 312), (340, 342)
        ]
        for start, end in pushkara_ranges:
            if start <= longitude < end:
                flags.append("Pushkara")
                break
        
        # Amrita amsha (nectar of immortality) - every 25th amsha
        if amsha_number % 25 == 0:
            flags.append("Amrita")
        
        return flags
    
    @staticmethod
    def _calculate_theme_strength(
        longitude: float,
        amsha_info: AmshaInfo
    ) -> int:
        """
        Calculate the strength of theme manifestation.
        
        Strength is higher when planet is in the middle of an amsha.
        
        Args:
            longitude: Planet longitude
            amsha_info: Amsha information
            
        Returns:
            Strength score (0-100)
        """
        # Position within amsha (0.0 to 1.0)
        amsha_span = amsha_info.end_degree - amsha_info.start_degree
        position_in_amsha = longitude - amsha_info.start_degree
        
        if amsha_span == 0:
            return 50  # Default
        
        relative_position = position_in_amsha / amsha_span
        
        # Maximum strength at center (0.5), minimum at edges
        # Using quadratic formula for smooth curve
        distance_from_center = abs(0.5 - relative_position)
        strength = int(100 * (1 - (2 * distance_from_center)))
        
        # Ensure bounds
        return max(0, min(100, strength))
    
    @staticmethod
    def compare_planetary_amshas(
        planet1_long: float,
        planet2_long: float
    ) -> Dict:
        """
        Compare the Nadi amshas of two planets.
        
        Useful for relationship analysis and planetary combinations.
        
        Args:
            planet1_long: Longitude of first planet
            planet2_long: Longitude of second planet
            
        Returns:
            Dictionary with comparison analysis
        """
        amsha1 = NadiCalculator.get_amsha(planet1_long)
        amsha2 = NadiCalculator.get_amsha(planet2_long)
        
        same_amsha_150 = (amsha1.amsha_150 == amsha2.amsha_150)
        same_theme = (amsha1.theme_number == amsha2.theme_number)
        same_category = (amsha1.theme_category == amsha2.theme_category)
        
        # Calculate compatibility score
        compatibility = 0
        if same_amsha_150:
            compatibility += 50
        elif same_theme:
            compatibility += 30
        elif same_category:
            compatibility += 15
        
        # Bonus for shared special flags
        shared_flags = set(amsha1.special_flags) & set(amsha2.special_flags)
        compatibility += len(shared_flags) * 10
        
        compatibility = min(100, compatibility)
        
        return {
            'same_amsha': same_amsha_150,
            'same_theme': same_theme,
            'same_category': same_category,
            'shared_flags': list(shared_flags),
            'compatibility_score': compatibility,
            'analysis': NadiCalculator._generate_compatibility_text(
                amsha1, amsha2, compatibility
            )
        }
    
    @staticmethod
    def _generate_compatibility_text(
        amsha1: NadiAmshaInfo,
        amsha2: NadiAmshaInfo,
        score: int
    ) -> str:
        """Generate human-readable compatibility analysis."""
        if score >= 70:
            return (f"Strong karmic connection. Both planets share similar "
                   f"themes ({amsha1.theme_category}), indicating harmonious "
                   f"energy flow and mutual support.")
        elif score >= 40:
            return (f"Moderate compatibility. Planets in related but distinct "
                   f"themes ({amsha1.theme_name} and {amsha2.theme_name}), "
                   f"offering complementary perspectives.")
        else:
            return (f"Divergent karmic patterns. Planets occupy different "
                   f"thematic spaces, requiring conscious integration.")


# Convenience function
def calculate_nadi_amsha(longitude: float, division: int = 150) -> NadiAmshaInfo:
    """Convenience wrapper for NadiCalculator.get_amsha()"""
    return NadiCalculator.get_amsha(longitude, division)
