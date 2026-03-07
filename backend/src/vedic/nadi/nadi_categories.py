"""
Nadi Category Classification - Deva/Manushya/Rakshasa Ganas

This module adds karmic category classification to Nadi astrology
based on the 150-fold amsha division, providing soul-level insights.
"""

from typing import Dict, Any, List
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class NadiGanaInfo:
    """Nadi Gana (category) information for karmic interpretation."""
    category: str  # Deva, Manushya, or Rakshasa
    element: str   # Sattvic, Rajasic, or Tamasic
    nature: str    # Description of the nature
    traits: List[str]  # Characteristic traits
    color: str     # Color vibration
    temperament: str  # Overall temperament


class NadiCategoryClassifier:
    """
    Classifier for Nadi categories based on amsha positions.
    
    Divides the 150 amshas into three ganas representing different
    karmic and spiritual orientations.
    """
    
    # Nadi Gana classification by amsha ranges
    NADI_GANA_MAP = {
        # Amshas 1-50: Deva Gana (Divine nature)
        "Deva": {
            "range": (1, 50),
            "element": "Sattvic",
            "nature": "Divine, spiritual, harmonious",
            "traits": ["Peaceful", "Dharmic", "Spiritual", "Service-oriented"],
            "color": "White/Golden",
            "temperament": "Gentle and nurturing"
        },
        # Amshas 51-100: Manushya Gana (Human nature)
        "Manushya": {
            "range": (51, 100),
            "element": "Rajasic",
            "nature": "Human, ambitious, worldly",
            "traits": ["Practical", "Ambitious", "Social", "Material-focused"],
            "color": "Red/Orange",
            "temperament": "Active and dynamic"
        },
        # Amshas 101-150: Rakshasa Gana (Intense nature)
        "Rakshasa": {
            "range": (101, 150),
            "element": "Tamasic",
            "nature": "Intense, transformative, powerful",
            "traits": ["Intense", "Transformative", "Powerful", "Unconventional"],
            "color": "Black/Blue",
            "temperament": "Intense and passionate"
        }
    }
    
    # Karmic interpretations by planet and gana
    KARMIC_INTERPRETATIONS = {
        "Deva": {
            "Sun": "Past life spiritual leadership, dharmic authority, guiding light",
            "Moon": "Nurturing karmic role, emotional healing gifts, maternal wisdom",
            "Mars": "Warrior for justice, protective dharma, righteous action",
            "Mercury": "Teacher of sacred knowledge, divine communication, wisdom keeper",
            "Jupiter": "Guru from past lives, wisdom holder, spiritual guide",
            "Venus": "Divine artist, beauty through service, creative devotion",
            "Saturn": "Karmic teacher, dharmic discipline, patient wisdom",
            "Rahu": "Unconventional spiritual path, breaking religious dogma",
            "Ketu": "Deep spiritual detachment, moksha-oriented",
            "Ascendant": "Soul incarnated for spiritual service and upliftment"
        },
        "Manushya": {
            "Sun": "Worldly leadership, material success focus, practical authority",
            "Moon": "Emotional balance in worldly affairs, practical nurturing",
            "Mars": "Competitive drive, worldly achievements, practical action",
            "Mercury": "Practical skills, worldly intelligence, business acumen",
            "Jupiter": "Material wisdom, worldly expansion, teaching practical knowledge",
            "Venus": "Worldly relationships, material comforts, social grace",
            "Saturn": "Worldly responsibilities, material discipline, career focus",
            "Rahu": "Material ambition, worldly desires, social climbing",
            "Ketu": "Detachment from worldly success, seeking deeper meaning",
            "Ascendant": "Soul here for balanced life experiences and worldly mastery"
        },
        "Rakshasa": {
            "Sun": "Transformative power, breaking old structures, revolutionary leadership",
            "Moon": "Intense emotions, deep psychological work, emotional transformation",
            "Mars": "Revolutionary force, breaking boundaries, intense action",
            "Mercury": "Unconventional thinking, taboo knowledge, occult studies",
            "Jupiter": "Transformative wisdom, occult knowledge, tantric practices",
            "Venus": "Intense passions, transformative relationships, taboo love",
            "Saturn": "Deep karmic work, shadow integration, transformative discipline",
            "Rahu": "Obsessive desires, taboo pursuits, breaking all boundaries",
            "Ketu": "Radical detachment, spiritual transformation through crisis",
            "Ascendant": "Soul incarnated for intense transformation and breaking limits"
        }
    }
    
    # Soul purpose descriptions by gana
    SOUL_PURPOSE = {
        "Deva": {
            "primary": "To serve dharma and uplift others through spiritual example",
            "path": "Service, devotion, spiritual practices, teaching divine wisdom",
            "gifts": "Natural compassion, spiritual insight, healing abilities",
            "challenges": "May feel disconnected from material world, need to balance spirituality with practicality"
        },
        "Manushya": {
            "primary": "To achieve material success while maintaining ethical balance",
            "path": "Building, creating, leading in worldly affairs with integrity",
            "gifts": "Practical wisdom, social skills, ability to manifest in material world",
            "challenges": "Balancing ambition with ethics, avoiding excessive materialism"
        },
        "Rakshasa": {
            "primary": "To transform self and society through intense experiences",
            "path": "Breaking boundaries, challenging norms, deep transformation",
            "gifts": "Intense power, ability to transform, fearless exploration",
            "challenges": "Managing intensity, avoiding destructive tendencies, channeling power constructively"
        }
    }
    
    @staticmethod
    def get_nadi_category(amsha_150: int) -> NadiGanaInfo:
        """
        Get Nadi category (gana) for an amsha number.
        
        Args:
            amsha_150: Amsha number (1-150)
            
        Returns:
            NadiGanaInfo object with category details
        """
        
        for category, data in NadiCategoryClassifier.NADI_GANA_MAP.items():
            start, end = data["range"]
            if start <= amsha_150 <= end:
                return NadiGanaInfo(
                    category=category,
                    element=data["element"],
                    nature=data["nature"],
                    traits=data["traits"],
                    color=data["color"],
                    temperament=data["temperament"]
                )
        
        # Fallback (should never reach here)
        return NadiGanaInfo(
            category="Unknown",
            element="Unknown",
            nature="Undefined",
            traits=[],
            color="Unknown",
            temperament="Unknown"
        )
    
    @staticmethod
    def get_karmic_interpretation(
        amsha_150: int,
        planet_name: str
    ) -> Dict[str, Any]:
        """
        Get complete karmic interpretation for a planet's amsha.
        
        Args:
            amsha_150: Amsha number (1-150)
            planet_name: Name of the planet or point
            
        Returns:
            Dictionary with karmic interpretation
        """
        
        # Get gana info
        gana_info = NadiCategoryClassifier.get_nadi_category(amsha_150)
        
        # Get karmic interpretation for this planet and gana
        interpretation = NadiCategoryClassifier.KARMIC_INTERPRETATIONS.get(
            gana_info.category, {}
        ).get(planet_name, f"{gana_info.category} nature influences {planet_name} expression")
        
        # Get soul purpose info
        soul_purpose_data = NadiCategoryClassifier.SOUL_PURPOSE.get(
            gana_info.category,
            {"primary": "To fulfill unique karmic destiny"}
        )
        
        return {
            "nadi_gana": gana_info.category,
            "element": gana_info.element,
            "nature": gana_info.nature,
            "traits": gana_info.traits,
            "color_vibration": gana_info.color,
            "temperament": gana_info.temperament,
            "karmic_interpretation": interpretation,
            "soul_purpose": soul_purpose_data.get("primary", ""),
            "spiritual_path": soul_purpose_data.get("path", ""),
            "natural_gifts": soul_purpose_data.get("gifts", ""),
            "life_challenges": soul_purpose_data.get("challenges", "")
        }
    
    @staticmethod
    def calculate_nadi_with_category(
        longitude: float,
        planet_name: str
    ) -> Dict[str, Any]:
        """
        Calculate Nadi amsha with full categorization.
        
        Args:
            longitude: Planet longitude (0-360)
            planet_name: Name of the planet
            
        Returns:
            Complete Nadi data with categories
        """
        
        # Calculate 150-fold amsha
        amsha_150 = int((longitude % 360) / 2.4) + 1
        if amsha_150 > 150:
            amsha_150 = 150
        
        # Calculate 249-fold amsha (KP sub-sub level)
        amsha_249 = int((longitude % 360) / 1.446) + 1
        if amsha_249 > 249:
            amsha_249 = 249
        
        # Get category and karmic interpretation
        karmic_data = NadiCategoryClassifier.get_karmic_interpretation(
            amsha_150, planet_name
        )
        
        # Calculate strength (0-100)
        # Higher strength when planet is in middle of amsha
        position_in_amsha = (longitude % 2.4) / 2.4
        distance_from_center = abs(0.5 - position_in_amsha)
        strength = int(100 * (1 - (2 * distance_from_center)))
        strength = max(0, min(100, strength))
        
        # Check for special amshas
        special_flags = NadiCategoryClassifier._check_special_amshas(amsha_150)
        
        return {
            "longitude": round(longitude, 4),
            "amsha_150": amsha_150,
            "amsha_249": amsha_249,
            "theme_number": amsha_150,
            
            # Gana Classification (NEW)
            "nadi_gana": karmic_data["nadi_gana"],
            "element": karmic_data["element"],
            "nature": karmic_data["nature"],
            "traits": karmic_data["traits"],
            "color_vibration": karmic_data["color_vibration"],
            "temperament": karmic_data["temperament"],
            
            # Karmic Interpretation (NEW)
            "karmic_interpretation": karmic_data["karmic_interpretation"],
            "soul_purpose": karmic_data["soul_purpose"],
            "spiritual_path": karmic_data["spiritual_path"],
            "natural_gifts": karmic_data["natural_gifts"],
            "life_challenges": karmic_data["life_challenges"],
            
            # Additional data
            "special_flags": special_flags,
            "strength": strength
        }
    
    @staticmethod
    def _check_special_amshas(amsha: int) -> List[str]:
        """Check for special amshas."""
        
        special = []
        
        # Pushkara amshas (very auspicious)
        pushkara_amshas = [1, 21, 41, 61, 81, 101, 121, 141]
        if amsha in pushkara_amshas:
            special.append("Pushkara")
        
        # Visha amshas (challenging)
        visha_amshas = [15, 35, 55, 75, 95, 115, 135]
        if amsha in visha_amshas:
            special.append("Visha")
        
        # Amrita amshas (nectarous)
        amrita_amshas = [7, 27, 47, 67, 87, 107, 127, 147]
        if amsha in amrita_amshas:
            special.append("Amrita")
        
        # Kalpavriksha amshas (wish-fulfilling)
        if amsha % 15 == 0:
            special.append("Kalpavriksha")
        
        # Moksha amshas (liberation)
        if amsha % 30 == 0:
            special.append("Moksha")
        
        return special
    
    @staticmethod
    def analyze_chart_gana_distribution(
        planet_amshas: Dict[str, int]
    ) -> Dict[str, Any]:
        """
        Analyze the overall Gana distribution in a chart.
        
        Args:
            planet_amshas: Dictionary mapping planet names to their amsha_150 numbers
            
        Returns:
            Analysis of Gana distribution
        """
        
        gana_counts = {"Deva": 0, "Manushya": 0, "Rakshasa": 0}
        gana_planets = {"Deva": [], "Manushya": [], "Rakshasa": []}
        
        for planet, amsha in planet_amshas.items():
            gana_info = NadiCategoryClassifier.get_nadi_category(amsha)
            gana = gana_info.category
            
            if gana in gana_counts:
                gana_counts[gana] += 1
                gana_planets[gana].append(planet)
        
        total_planets = sum(gana_counts.values())
        
        # Determine dominant gana
        dominant_gana = max(gana_counts, key=gana_counts.get)
        
        # Calculate percentages
        gana_percentages = {
            gana: round((count / total_planets * 100), 1) if total_planets > 0 else 0
            for gana, count in gana_counts.items()
        }
        
        # Determine chart interpretation
        if gana_percentages["Deva"] >= 50:
            chart_nature = "Predominantly Spiritual/Sattvic - Soul oriented toward dharma and service"
        elif gana_percentages["Manushya"] >= 50:
            chart_nature = "Predominantly Worldly/Rajasic - Soul focused on material mastery and balance"
        elif gana_percentages["Rakshasa"] >= 50:
            chart_nature = "Predominantly Intense/Tamasic - Soul here for transformation and breaking boundaries"
        else:
            chart_nature = "Balanced Mix - Soul experiencing diverse karmic patterns"
        
        return {
            "gana_counts": gana_counts,
            "gana_percentages": gana_percentages,
            "gana_planets": gana_planets,
            "dominant_gana": dominant_gana,
            "chart_nature": chart_nature,
            "spiritual_orientation": NadiCategoryClassifier._get_spiritual_orientation(
                gana_percentages
            ),
            "karmic_focus": NadiCategoryClassifier._get_karmic_focus(
                gana_planets, dominant_gana
            )
        }
    
    @staticmethod
    def _get_spiritual_orientation(percentages: Dict[str, float]) -> str:
        """Get overall spiritual orientation based on percentages."""
        
        deva_pct = percentages.get("Deva", 0)
        manushya_pct = percentages.get("Manushya", 0)
        rakshasa_pct = percentages.get("Rakshasa", 0)
        
        if deva_pct > 40:
            return "Strong spiritual inclination - naturally drawn to higher consciousness"
        elif rakshasa_pct > 40:
            return "Transformative path - spirituality through intense experiences"
        elif manushya_pct > 40:
            return "Balanced approach - spirituality integrated with worldly life"
        else:
            return "Multi-dimensional path - experiencing all three modes"
    
    @staticmethod
    def _get_karmic_focus(planets: Dict[str, List[str]], dominant: str) -> str:
        """Determine the karmic focus based on dominant gana and planets."""
        
        focus_map = {
            "Deva": "Service, teaching, healing, and uplifting others",
            "Manushya": "Achievement, leadership, and material mastery",
            "Rakshasa": "Transformation, breaking patterns, and deep change"
        }
        
        return focus_map.get(dominant, "Diverse karmic experiences")


# Integration helper functions
def enhance_nadi_data_with_categories(
    nadi_results: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Enhance existing Nadi results with category classifications.
    
    Args:
        nadi_results: Existing Nadi calculation results
        
    Returns:
        Enhanced results with category data
    """
    
    enhanced = nadi_results.copy()
    
    # Add category data for each planet
    if "planetary_amshas" in nadi_results or "planet_amshas" in nadi_results:
        planets_key = "planetary_amshas" if "planetary_amshas" in nadi_results else "planet_amshas"
        
        for planet_name, amsha_data in nadi_results[planets_key].items():
            if isinstance(amsha_data, dict):
                # Get amsha number
                amsha_150 = amsha_data.get("amsha_150", amsha_data.get("amsha", 0))
                
                # Get category data
                category_data = NadiCategoryClassifier.get_karmic_interpretation(
                    amsha_150, planet_name
                )
                
                # Merge with existing data
                enhanced[planets_key][planet_name].update(category_data)
    
    # Add chart-level gana analysis
    planet_amshas = {}
    if "planetary_amshas" in nadi_results:
        for planet, data in nadi_results["planetary_amshas"].items():
            if isinstance(data, dict):
                planet_amshas[planet] = data.get("amsha_150", data.get("amsha", 0))
    
    if planet_amshas:
        enhanced["gana_distribution"] = NadiCategoryClassifier.analyze_chart_gana_distribution(
            planet_amshas
        )
    
    return enhanced
