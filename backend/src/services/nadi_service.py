"""
Nadi Service - Orchestrator for Nadi Astrology

Integrates all Nadi modules to provide complete karmic analysis including:
- Amsha calculations (150 and 249 divisions)
- Karmic theme interpretation
- Special amsha detection
- Dominant theme analysis
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime

from ..vedic.nadi.nadi_calculator import NadiCalculator, NadiAmshaInfo
from ..vedic.nadi.nadi_themes import (
    KARMIC_THEMES,
    SPECIAL_AMSHAS,
    get_theme_interpretation,
    get_special_amsha_flags,
    get_themes_by_category
)

from ..models.nadi_models import (
    NadiAnalysis,
    NadiPlanetAmsha,
    NadiAmshaPosition,
    DominantTheme,
    KarmicThemeInfo,
    SpecialAmshaInfo,
    ThemeCategoryInfo,
    PlanetaryAmshaComparison,
)

logger = logging.getLogger(__name__)


class NadiService:
    """
    Service class for Nadi Astrology analysis.
    
    Orchestrates all Nadi calculations and provides clean API
    for generating complete karmic analysis.
    """
    
    @staticmethod
    def generate_nadi_analysis(
        planet_positions: Dict[str, float],
        division: int = 150,
        include_dominant_themes: bool = True,
        top_themes_count: int = 5
    ) -> NadiAnalysis:
        """
        Generate complete Nadi analysis for a chart.
        
        Args:
            planet_positions: Dictionary mapping planet names to longitudes
            division: Division system (150 or 249)
            include_dominant_themes: Include dominant theme analysis
            top_themes_count: Number of top themes to return
            
        Returns:
            NadiAnalysis with complete karmic analysis
        """
        logger.info(f"Starting Nadi analysis with {division}-fold division")
        
        try:
            # Analyze all planetary amshas
            planet_amshas = {}
            all_special_flags = set()
            
            for planet_name, longitude in planet_positions.items():
                amsha_info = NadiCalculator.get_amsha(longitude, division)
                
                # Convert to Pydantic model
                planet_amshas[planet_name] = NadiPlanetAmsha(
                    planet=planet_name,
                    amsha_info=NadiService._convert_amsha_info(amsha_info)
                )
                
                # Collect special flags
                all_special_flags.update(amsha_info.special_flags)
            
            # Get dominant themes
            dominant_themes = []
            if include_dominant_themes:
                theme_analysis = NadiCalculator.get_dominant_themes(
                    planet_positions, top_themes_count
                )
                
                for theme_data in theme_analysis:
                    theme_info = get_theme_interpretation(theme_data['theme_number'])
                    dominant_themes.append(DominantTheme(
                        theme_number=theme_data['theme_number'],
                        theme_name=theme_data['theme_name'],
                        planet_count=theme_data['planet_count'],
                        planets=theme_data['planets'],
                        category=theme_info.get('category', 'General')
                    ))
            
            # Determine karmic focus
            karmic_focus = NadiService._determine_karmic_focus(dominant_themes)
            
            # Analyze special patterns
            spiritual_indicators = NadiService._get_spiritual_indicators(
                planet_amshas, all_special_flags
            )
            material_indicators = NadiService._get_material_indicators(
                planet_amshas
            )
            relationship_patterns = NadiService._get_relationship_patterns(
                planet_amshas
            )
            
            return NadiAnalysis(
                enabled=True,
                division_system=division,
                planet_amshas=planet_amshas,
                dominant_themes=dominant_themes,
                special_amshas_present=list(all_special_flags),
                karmic_focus=karmic_focus,
                spiritual_indicators=spiritual_indicators,
                material_indicators=material_indicators,
                relationship_patterns=relationship_patterns,
                metadata={
                    "system": "Nadi Astrology",
                    "version": "1.0",
                    "divisions": f"{division}-fold",
                    "themes": 150,
                    "calculation_timestamp": datetime.utcnow().isoformat()
                }
            )
            
        except Exception as e:
            logger.error(f"Error generating Nadi analysis: {e}")
            raise
    
    @staticmethod
    def _convert_amsha_info(amsha_info: NadiAmshaInfo) -> NadiAmshaPosition:
        """Convert NadiAmshaInfo to Pydantic model."""
        return NadiAmshaPosition(
            longitude=amsha_info.longitude,
            amsha_150=amsha_info.amsha_150,
            amsha_249=amsha_info.amsha_249,
            theme_number=amsha_info.theme_number,
            theme_name=amsha_info.theme_name,
            theme_description=amsha_info.theme_description,
            theme_category=amsha_info.theme_category,
            special_flags=amsha_info.special_flags,
            strength=amsha_info.strength,
            positive_significations=amsha_info.positive_significations,
            challenging_significations=amsha_info.challenging_significations,
            remedial_measures=amsha_info.remedial_measures
        )
    
    @staticmethod
    def _determine_karmic_focus(dominant_themes: List[DominantTheme]) -> str:
        """Determine primary karmic focus from dominant themes."""
        if not dominant_themes:
            return "Balanced development across multiple areas"
        
        # Get most dominant theme category
        primary_theme = dominant_themes[0]
        category = primary_theme.category
        
        focus_descriptions = {
            'Spiritual': "Spiritual evolution and inner awakening",
            'Material': "Material success and worldly achievements",
            'Relationships': "Relationships and emotional connections",
            'Knowledge': "Knowledge acquisition and intellectual growth",
            'Action': "Dynamic action and manifestation",
            'Transformation': "Deep transformation and rebirth",
            'Service': "Service to others and dharmic duty",
            'Completion': "Completion of karmic cycles and liberation"
        }
        
        return focus_descriptions.get(category, "Personal growth and development")
    
    @staticmethod
    def _get_spiritual_indicators(
        planet_amshas: Dict[str, NadiPlanetAmsha],
        special_flags: set
    ) -> List[str]:
        """Extract spiritual development indicators."""
        indicators = []
        
        # Check for Moksha amshas
        if 'Moksha' in special_flags:
            indicators.append("Strong potential for spiritual liberation")
        
        # Count spiritual themes
        spiritual_count = sum(
            1 for p in planet_amshas.values()
            if p.amsha_info.theme_category == 'Spiritual'
        )
        
        if spiritual_count >= 3:
            indicators.append("Multiple planets in spiritual themes")
        
        # Check for Jupiter/Ketu in special amshas
        for planet_name, amsha in planet_amshas.items():
            if planet_name in ['Jupiter', 'Ketu']:
                if amsha.amsha_info.special_flags:
                    indicators.append(
                        f"{planet_name} in special amsha ({', '.join(amsha.amsha_info.special_flags)})"
                    )
        
        if not indicators:
            indicators.append("Steady spiritual progress through life experience")
        
        return indicators
    
    @staticmethod
    def _get_material_indicators(
        planet_amshas: Dict[str, NadiPlanetAmsha]
    ) -> List[str]:
        """Extract material success indicators."""
        indicators = []
        
        # Check for Raja Yoga flag
        raja_yoga_count = sum(
            1 for p in planet_amshas.values()
            if 'Raja Yoga' in p.amsha_info.special_flags
        )
        
        if raja_yoga_count >= 2:
            indicators.append("Multiple Raja Yoga amshas indicate leadership potential")
        
        # Count material themes
        material_count = sum(
            1 for p in planet_amshas.values()
            if p.amsha_info.theme_category == 'Material'
        )
        
        if material_count >= 2:
            indicators.append("Strong focus on material prosperity")
        
        # Check for Kalpavriksha (wish-fulfilling)
        kalpa_count = sum(
            1 for p in planet_amshas.values()
            if 'Kalpavriksha' in p.amsha_info.special_flags
        )
        
        if kalpa_count >= 1:
            indicators.append("Kalpavriksha amsha grants wish fulfillment")
        
        if not indicators:
            indicators.append("Steady material growth through consistent effort")
        
        return indicators
    
    @staticmethod
    def _get_relationship_patterns(
        planet_amshas: Dict[str, NadiPlanetAmsha]
    ) -> List[str]:
        """Extract relationship karmic patterns."""
        patterns = []
        
        # Check Venus amsha
        if 'Venus' in planet_amshas:
            venus_theme = planet_amshas['Venus'].amsha_info.theme_category
            if venus_theme == 'Relationships':
                patterns.append("Venus in relationship theme indicates harmonious partnerships")
            elif venus_theme == 'Transformation':
                patterns.append("Venus in transformation theme indicates deep, transformative relationships")
        
        # Check Moon amsha
        if 'Moon' in planet_amshas:
            moon_theme = planet_amshas['Moon'].amsha_info.theme_category
            if moon_theme == 'Relationships':
                patterns.append("Moon in relationship theme enhances emotional bonding")
        
        # Count relationship-themed planets
        relationship_count = sum(
            1 for p in planet_amshas.values()
            if p.amsha_info.theme_category == 'Relationships'
        )
        
        if relationship_count >= 3:
            patterns.append("Multiple planets emphasize relationship lessons")
        
        if not patterns:
            patterns.append("Balanced approach to relationships with learning experiences")
        
        return patterns
    
    @staticmethod
    def query_amsha(longitude: float, division: int = 150) -> NadiAmshaPosition:
        """
        Query amsha information for a specific longitude.
        
        Args:
            longitude: Longitude in degrees (0-360)
            division: Division system (150 or 249)
            
        Returns:
            NadiAmshaPosition with complete amsha details
        """
        amsha_info = NadiCalculator.get_amsha(longitude, division)
        return NadiService._convert_amsha_info(amsha_info)
    
    @staticmethod
    def get_theme_info(theme_number: int) -> KarmicThemeInfo:
        """
        Get detailed information about a karmic theme.
        
        Args:
            theme_number: Theme number (1-150)
            
        Returns:
            KarmicThemeInfo with complete theme details
        """
        theme_data = get_theme_interpretation(theme_number)
        
        if not theme_data:
            raise ValueError(f"Theme {theme_number} not found")
        
        return KarmicThemeInfo(
            theme_number=theme_number,
            theme_name=theme_data['name'],
            description=theme_data['description'],
            category=theme_data['category'],
            positive_aspects=theme_data['positive'],
            challenging_aspects=theme_data['challenging'],
            remedies=theme_data['remedies']
        )
    
    @staticmethod
    def get_category_themes(category: str) -> ThemeCategoryInfo:
        """
        Get all themes in a specific category.
        
        Args:
            category: Category name
            
        Returns:
            ThemeCategoryInfo with all themes in category
        """
        themes_data = get_themes_by_category(category)
        
        if not themes_data:
            raise ValueError(f"Category '{category}' not found")
        
        themes = []
        for theme_data in themes_data:
            themes.append(KarmicThemeInfo(
                theme_number=theme_data['number'],
                theme_name=theme_data['name'],
                description=theme_data['description'],
                category=theme_data['category'],
                positive_aspects=theme_data['positive'],
                challenging_aspects=theme_data['challenging'],
                remedies=theme_data['remedies']
            ))
        
        # Determine range
        theme_numbers = [t.theme_number for t in themes]
        theme_range = f"{min(theme_numbers)}-{max(theme_numbers)}"
        
        category_descriptions = {
            'Spiritual': "Spiritual evolution and inner development",
            'Material': "Material success and worldly achievements",
            'Relationships': "Connections, partnerships, and emotional bonds",
            'Knowledge': "Learning, wisdom, and intellectual pursuits",
            'Action': "Dynamic energy, courage, and manifestation",
            'Transformation': "Deep change, rebirth, and psychological growth",
            'Service': "Service to others and dharmic duty",
            'Completion': "Completion of cycles and liberation"
        }
        
        return ThemeCategoryInfo(
            category_name=category,
            theme_range=theme_range,
            theme_count=len(themes),
            description=category_descriptions.get(category, "Life themes and patterns"),
            themes=themes
        )
    
    @staticmethod
    def analyze_compatibility(
        planet1_long: float,
        planet2_long: float,
        division: int = 150
    ) -> PlanetaryAmshaComparison:
        """
        Analyze compatibility between two planetary positions.
        
        Args:
            planet1_long: First planet longitude
            planet2_long: Second planet longitude
            division: Division system (150 or 249)
            
        Returns:
            PlanetaryAmshaComparison with compatibility analysis
        """
        comparison = NadiCalculator.compare_planetary_amshas(
            planet1_long, planet2_long
        )
        
        amsha1 = NadiCalculator.get_amsha(planet1_long, division)
        amsha2 = NadiCalculator.get_amsha(planet2_long, division)
        
        return PlanetaryAmshaComparison(
            planet1="Planet 1",
            planet2="Planet 2",
            planet1_amsha=amsha1.amsha_150 if division == 150 else amsha1.amsha_249,
            planet2_amsha=amsha2.amsha_150 if division == 150 else amsha2.amsha_249,
            same_amsha=comparison['same_amsha'],
            same_theme=comparison['same_theme'],
            same_category=comparison['same_category'],
            shared_flags=comparison['shared_flags'],
            compatibility_score=comparison['compatibility_score'],
            analysis=comparison['analysis']
        )
    
    @staticmethod
    def get_special_amshas_info() -> Dict[str, SpecialAmshaInfo]:
        """
        Get information about all special amsha types.
        
        Returns:
            Dictionary of special amsha information
        """
        special_amshas = {}
        
        for name, data in SPECIAL_AMSHAS.items():
            special_amshas[name] = SpecialAmshaInfo(
                name=name,
                amshas=data.get('amshas', []),
                description=data['description'],
                power=data['power'],
                remedies=data['remedies']
            )
        
        return special_amshas
