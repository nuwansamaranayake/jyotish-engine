"""
Karakamsha Chart Service

Shared service for calculating Karakamsha charts.
Used by both standalone Karakamsha API and Comprehensive Chart API.
"""

import logging
from typing import Dict, Any
from datetime import datetime

from src.core.karakamsha import KarakamshaCalculator
from src.core.divisional_charts import DivisionalChartCalculator
from src.core.chart import Chart

logger = logging.getLogger(__name__)


class KarakamshaService:
    """Service for calculating Karakamsha charts with soul purpose analysis."""
    
    def __init__(self):
        """Initialize the Karakamsha service."""
        self.karakamsha_calc = KarakamshaCalculator()
        self.divisional_calc = DivisionalChartCalculator()
        logger.info("KarakamshaService initialized")
    
    def calculate_from_birth_data(
        self,
        birth_datetime: datetime,
        latitude: float,
        longitude: float,
        timezone: str,
        location_name: str = "",
        ayanamsa_type: str = "LAHIRI",
        name: str = ""
    ) -> Dict[str, Any]:
        """
        Calculate Karakamsha chart from birth data.
        
        This is a self-contained calculation that:
        1. Calculates D1 chart
        2. Calculates D9 chart
        3. Finds Atmakaraka
        4. Calculates Karakamsha and Charakarakas
        
        Args:
            birth_datetime: Birth datetime (naive, will be localized)
            latitude: Birth location latitude
            longitude: Birth location longitude
            timezone: IANA timezone identifier
            location_name: Name of birth location
            ayanamsa_type: Ayanamsa system (LAHIRI, RAMAN, etc.)
            name: Person's name
            
        Returns:
            Dictionary with complete Karakamsha chart data
        """
        try:
            logger.info(f"Calculating Karakamsha for {name or 'unnamed'}")
            
            # Step 1: Calculate D1 chart to get planetary positions
            chart = Chart(
                birth_datetime=birth_datetime,
                latitude=latitude,
                longitude=longitude,
                timezone=timezone,
                location_name=location_name,
                ayanamsa_type=ayanamsa_type,
                house_system="W",  # Whole Sign for Vedic
                name=name
            )
            
            base_chart_data = chart.calculate()
            planetary_positions = base_chart_data['planetary_positions']
            
            # Step 2: Calculate D9 (Navamsa) chart
            d9_chart_data = self.divisional_calc.calculate_divisional_chart(
                planetary_positions,
                9,  # Navamsa
                'D9'
            )
            
            # Step 3: Calculate Karakamsha using existing calculator
            karakamsha_data = self.karakamsha_calc.calculate_karakamsha_chart(
                planetary_positions,
                d9_chart_data['planetary_positions']
            )
            
            logger.info(
                f"Karakamsha calculated: Atmakaraka={karakamsha_data['atmakaraka']['planet']} "
                f"in {karakamsha_data['karakamsha_lagna']['sign_name']}"
            )
            
            return karakamsha_data
            
        except Exception as e:
            logger.error(f"Error calculating Karakamsha from birth data: {e}", exc_info=True)
            raise
    
    def calculate_from_chart_data(
        self,
        planetary_positions: Dict,
        d9_positions: Dict = None
    ) -> Dict[str, Any]:
        """
        Calculate Karakamsha chart from pre-calculated chart data.
        
        Used by Comprehensive Chart API to avoid recalculating D1 and D9.
        
        Args:
            planetary_positions: Planetary positions from D1 chart
            d9_positions: Pre-calculated D9 positions (optional)
            
        Returns:
            Dictionary with complete Karakamsha chart data
        """
        try:
            # If D9 not provided, calculate it
            if d9_positions is None:
                logger.info("Calculating D9 for Karakamsha")
                d9_chart_data = self.divisional_calc.calculate_divisional_chart(
                    planetary_positions,
                    9,
                    'D9'
                )
                d9_positions = d9_chart_data['planetary_positions']
            
            # Calculate Karakamsha
            karakamsha_data = self.karakamsha_calc.calculate_karakamsha_chart(
                planetary_positions,
                d9_positions
            )
            
            logger.info(
                f"Karakamsha calculated from chart data: "
                f"Atmakaraka={karakamsha_data['atmakaraka']['planet']}"
            )
            
            return karakamsha_data
            
        except Exception as e:
            logger.error(f"Error calculating Karakamsha from chart data: {e}", exc_info=True)
            raise
    
    def get_reference_info(self) -> Dict[str, Any]:
        """
        Get reference information about Karakamsha and Charakarakas.
        
        Returns:
            Dictionary with educational information
        """
        return {
            "karakamsha": {
                "definition": "Navamsha position of Atmakaraka planet",
                "significance": "Shows soul's desires, spiritual path, and life purpose",
                "usage": "Analyze planets positioned relative to Karakamsha for deeper insights",
                "tradition": "Jaimini astrology technique for soul purpose analysis"
            },
            "atmakaraka": {
                "definition": "Planet with highest longitude (degree) in the chart",
                "significance": "Soul significator representing deepest desires and karmic purpose",
                "calculation": "Highest degree among Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn",
                "note": "Some traditions include Rahu/Ketu, others exclude them"
            },
            "charakarakas": {
                "description": "Seven Jaimini significators based on planetary longitudes (descending order)",
                "list": {
                    "Atmakaraka": "Soul - planet with highest longitude",
                    "Amatyakaraka": "Career/Minister - 2nd highest longitude",
                    "Bhratrikaraka": "Siblings/Courage - 3rd highest",
                    "Matrikaraka": "Mother/Property - 4th highest",
                    "Putrakaraka": "Children/Creativity - 5th highest",
                    "Gnatikaraka": "Obstacles/Enemies - 6th highest",
                    "Darakaraka": "Spouse/Partners - 7th/lowest"
                }
            },
            "house_meanings_from_karakamsha": {
                "1": "Self, personality, soul's expression, spiritual identity",
                "2": "Wealth, values, speech, family resources",
                "3": "Courage, siblings, short journeys, communication",
                "4": "Mother, home, inner peace, emotional foundation",
                "5": "Children, creativity, intelligence, past life merit",
                "6": "Service, health, enemies, obstacles to overcome",
                "7": "Partnership, spouse, business relationships",
                "8": "Transformation, occult knowledge, sudden events",
                "9": "Dharma, spirituality, teachers, fortune",
                "10": "Career, public image, life purpose manifestation",
                "11": "Gains, aspirations, fulfillment of desires",
                "12": "Liberation, moksha, foreign lands, spiritual transcendence"
            },
            "interpretation_guidelines": {
                "planets_in_karakamsha": "Show how soul's purpose manifests",
                "planets_in_5th": "Indicate spiritual wisdom and guidance",
                "planets_in_9th": "Show dharma and higher purpose",
                "planets_in_12th": "Indicate liberation path and moksha"
            }
        }
