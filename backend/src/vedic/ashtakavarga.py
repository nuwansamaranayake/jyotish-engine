"""
Complete Ashtakavarga System for Vedic Astrology.

Ashtakavarga is a predictive method in Vedic astrology that assigns points (bindus) 
to each house based on planetary positions. It's highly accurate for timing events 
and understanding house strength.

Components:
1. Bhinna Ashtakavarga - Individual planet contributions (8 sets)
2. Sarvashtakavarga - Combined total from all planets
3. Transit predictions using Ashtakavarga
"""

from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)


class AshtakavargaCalculator:
    """Calculate complete Ashtakavarga system."""
    
    # Benefic point rules for each planet
    # Format: {planet: {contributing_planet: [houses_that_get_points]}}
    ASHTAKAVARGA_RULES = {
        "Sun": {
            "Sun": [1, 2, 4, 7, 8, 9, 10, 11],
            "Moon": [3, 6, 10, 11],
            "Mars": [1, 2, 4, 7, 8, 9, 10, 11],
            "Mercury": [3, 5, 6, 9, 10, 11, 12],
            "Jupiter": [5, 6, 9, 11],
            "Venus": [6, 7, 12],
            "Saturn": [1, 2, 4, 7, 8, 9, 10, 11]
        },
        "Moon": {
            "Sun": [3, 6, 7, 8, 10, 11],
            "Moon": [1, 3, 6, 7, 10, 11],
            "Mars": [2, 3, 5, 6, 9, 10, 11],
            "Mercury": [1, 3, 4, 5, 7, 8, 10, 11],
            "Jupiter": [1, 4, 7, 8, 10, 11, 12],
            "Venus": [3, 4, 5, 7, 9, 10, 11],
            "Saturn": [3, 5, 6, 11]
        },
        "Mars": {
            "Sun": [3, 5, 6, 10, 11],
            "Moon": [3, 6, 11],
            "Mars": [1, 2, 4, 7, 8, 10, 11],
            "Mercury": [3, 5, 6, 11],
            "Jupiter": [6, 10, 11, 12],
            "Venus": [6, 8, 11, 12],
            "Saturn": [1, 4, 7, 8, 9, 10, 11]
        },
        "Mercury": {
            "Sun": [5, 6, 9, 11, 12],
            "Moon": [2, 4, 6, 8, 10, 11],
            "Mars": [1, 2, 4, 7, 8, 9, 10, 11],
            "Mercury": [1, 3, 5, 6, 9, 10, 11, 12],
            "Jupiter": [6, 8, 11, 12],
            "Venus": [1, 2, 3, 4, 5, 8, 9, 11],
            "Saturn": [1, 2, 4, 7, 8, 9, 10, 11]
        },
        "Jupiter": {
            "Sun": [1, 2, 3, 4, 7, 8, 9, 10, 11],
            "Moon": [2, 5, 7, 9, 11],
            "Mars": [1, 2, 4, 7, 8, 10, 11],
            "Mercury": [1, 2, 4, 5, 6, 9, 10, 11],
            "Jupiter": [1, 2, 3, 4, 7, 8, 10, 11],
            "Venus": [2, 5, 6, 9, 10, 11],
            "Saturn": [3, 5, 6, 12]
        },
        "Venus": {
            "Sun": [8, 11, 12],
            "Moon": [1, 2, 3, 4, 5, 8, 9, 11, 12],
            "Mars": [3, 4, 6, 9, 11, 12],
            "Mercury": [3, 5, 6, 9, 11],
            "Jupiter": [5, 8, 9, 10, 11],
            "Venus": [1, 2, 3, 4, 5, 8, 9, 10, 11],
            "Saturn": [3, 4, 5, 8, 9, 10, 11]
        },
        "Saturn": {
            "Sun": [1, 2, 4, 7, 8, 10, 11],
            "Moon": [3, 6, 11],
            "Mars": [3, 5, 6, 10, 11, 12],
            "Mercury": [6, 8, 9, 10, 11, 12],
            "Jupiter": [5, 6, 11, 12],
            "Venus": [6, 11, 12],
            "Saturn": [3, 5, 6, 11]
        }
    }
    
    def __init__(self):
        """Initialize Ashtakavarga calculator."""
        self.planet_houses = {}
        self.bhinna_ashtakavarga = {}
        self.sarvashtakavarga = {}
    
    def calculate_complete_ashtakavarga(self, planetary_positions: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate complete Ashtakavarga system.
        
        Args:
            planetary_positions: Dictionary with planet positions including house numbers
            
        Returns:
            Complete Ashtakavarga data with Bhinna and Sarva
        """
        try:
            # Extract house positions
            self._extract_planet_houses(planetary_positions)
            
            # Calculate Bhinna Ashtakavarga for each planet
            self._calculate_bhinna_ashtakavarga()
            
            # Calculate Sarvashtakavarga (combined)
            self._calculate_sarvashtakavarga()
            
            # Generate interpretations
            interpretations = self._generate_interpretations()
            
            return {
                "bhinna_ashtakavarga": self.bhinna_ashtakavarga,
                "sarvashtakavarga": self.sarvashtakavarga,
                "interpretations": interpretations,
                "transit_scores": self._calculate_transit_scores()
            }
            
        except Exception as e:
            logger.error(f"Ashtakavarga calculation failed: {e}", exc_info=True)
            raise
    
    def _extract_planet_houses(self, planetary_positions: Dict[str, Any]):
        """Extract house numbers for each planet."""
        self.planet_houses = {}
        
        for planet_name, position in planetary_positions.items():
            if planet_name in ["Rahu", "Ketu", "Ascendant"]:
                continue  # Ashtakavarga uses only 7 planets
            
            # Get house number
            if isinstance(position, dict):
                house = position.get('house') or position.get('rashi', {}).get('rashi_number')
            else:
                house = None
            
            if house:
                self.planet_houses[planet_name] = int(house)
        
        logger.info(f"Extracted planet houses: {self.planet_houses}")
    
    def _calculate_bhinna_ashtakavarga(self):
        """Calculate Bhinna Ashtakavarga for each planet."""
        self.bhinna_ashtakavarga = {}
        
        for main_planet in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]:
            if main_planet not in self.planet_houses:
                logger.warning(f"Planet {main_planet} not found in positions")
                continue
            
            main_planet_house = self.planet_houses[main_planet]
            
            # Initialize house scores
            house_scores = {h: 0 for h in range(1, 13)}
            
            # Apply rules from each contributing planet
            for contributing_planet, benefic_houses in self.ASHTAKAVARGA_RULES[main_planet].items():
                if contributing_planet not in self.planet_houses:
                    continue
                
                contributing_house = self.planet_houses[contributing_planet]
                
                # Calculate which houses get points
                for benefic_position in benefic_houses:
                    # Calculate target house (from contributing planet's position)
                    target_house = ((contributing_house + benefic_position - 2) % 12) + 1
                    house_scores[target_house] += 1
            
            # Store results
            self.bhinna_ashtakavarga[main_planet] = {
                "house_scores": house_scores,
                "total_bindus": sum(house_scores.values()),
                "planet_house": main_planet_house
            }
            
            logger.info(f"{main_planet} Ashtakavarga: {sum(house_scores.values())} total bindus")
    
    def _calculate_sarvashtakavarga(self):
        """Calculate Sarvashtakavarga (combined points from all planets)."""
        # Initialize combined scores
        combined_scores = {h: 0 for h in range(1, 13)}
        
        # Sum up points from all Bhinna Ashtakavarga
        for planet, data in self.bhinna_ashtakavarga.items():
            for house, score in data["house_scores"].items():
                combined_scores[house] += score
        
        # Calculate total
        total_bindus = sum(combined_scores.values())
        
        # Generate house-wise interpretation
        house_interpretations = {}
        for house, score in combined_scores.items():
            house_interpretations[house] = self._interpret_house_score(house, score)
        
        self.sarvashtakavarga = {
            "house_scores": combined_scores,
            "total_bindus": total_bindus,
            "house_interpretations": house_interpretations
        }
        
        logger.info(f"Sarvashtakavarga total: {total_bindus} bindus")
    
    def _interpret_house_score(self, house: int, score: int) -> Dict[str, str]:
        """Interpret the Ashtakavarga score for a house."""
        if score >= 35:
            strength = "Excellent"
            interpretation = "Very auspicious, excellent results, strong support"
        elif score >= 30:
            strength = "Very Good"
            interpretation = "Highly favorable, good outcomes, beneficial period"
        elif score >= 25:
            strength = "Good"
            interpretation = "Favorable results, moderate success, support available"
        elif score >= 20:
            strength = "Moderate"
            interpretation = "Mixed results, some challenges but manageable"
        else:
            strength = "Weak"
            interpretation = "Challenging, requires extra effort, limited support"
        
        return {
            "score": score,
            "strength": strength,
            "interpretation": interpretation
        }
    
    def _generate_interpretations(self) -> Dict[str, Any]:
        """Generate comprehensive interpretations."""
        interpretations = {
            "overall": self._get_overall_strength(),
            "strongest_houses": self._get_strongest_houses(),
            "weakest_houses": self._get_weakest_houses(),
            "planetary_strength": self._get_planetary_strength()
        }
        
        return interpretations
    
    def _get_overall_strength(self) -> str:
        """Determine overall chart strength."""
        total = self.sarvashtakavarga["total_bindus"]
        
        # Standard total is around 337 bindus for Sarvashtakavarga
        if total >= 340:
            return "Very Strong - Highly favorable chart with excellent support"
        elif total >= 330:
            return "Strong - Good overall strength and life support"
        elif total >= 320:
            return "Moderate - Balanced chart with adequate support"
        else:
            return "Below Average - May face challenges, requires effort"
    
    def _get_strongest_houses(self) -> List[Dict[str, Any]]:
        """Identify strongest houses."""
        scores = self.sarvashtakavarga["house_scores"]
        sorted_houses = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        
        return [
            {
                "house": h,
                "score": s,
                "meaning": self._get_house_meaning(h)
            }
            for h, s in sorted_houses[:3]
        ]
    
    def _get_weakest_houses(self) -> List[Dict[str, Any]]:
        """Identify weakest houses needing attention."""
        scores = self.sarvashtakavarga["house_scores"]
        sorted_houses = sorted(scores.items(), key=lambda x: x[1])
        
        return [
            {
                "house": h,
                "score": s,
                "meaning": self._get_house_meaning(h),
                "recommendation": "Requires extra attention and effort"
            }
            for h, s in sorted_houses[:3]
        ]
    
    def _get_planetary_strength(self) -> Dict[str, Any]:
        """Get strength analysis for each planet."""
        strength_analysis = {}
        
        for planet, data in self.bhinna_ashtakavarga.items():
            total = data["total_bindus"]
            
            # Standard totals for each planet's Bhinna Ashtakavarga
            standards = {
                "Sun": 49, "Moon": 49, "Mars": 39, "Mercury": 54,
                "Jupiter": 56, "Venus": 52, "Saturn": 39
            }
            
            standard = standards.get(planet, 49)
            percentage = (total / standard) * 100
            
            strength_analysis[planet] = {
                "total_bindus": total,
                "standard": standard,
                "percentage": round(percentage, 1),
                "strength": "Strong" if percentage >= 90 else "Moderate" if percentage >= 70 else "Weak"
            }
        
        return strength_analysis
    
    def _get_house_meaning(self, house: int) -> str:
        """Get the meaning/significance of a house."""
        house_meanings = {
            1: "Self, personality, health, vitality",
            2: "Wealth, family, speech, values",
            3: "Siblings, courage, short journeys, communication",
            4: "Mother, home, property, emotional foundation",
            5: "Children, creativity, intelligence, past karma",
            6: "Health, enemies, service, daily work",
            7: "Spouse, partnerships, business, relationships",
            8: "Longevity, transformation, inheritance, occult",
            9: "Father, luck, dharma, higher learning, long journeys",
            10: "Career, status, authority, public life",
            11: "Gains, income, aspirations, elder siblings",
            12: "Losses, expenses, spirituality, foreign lands"
        }
        return house_meanings.get(house, "Unknown")
    
    def _calculate_transit_scores(self) -> Dict[int, Dict[str, Any]]:
        """Calculate transit predictions for each house."""
        transit_scores = {}
        
        for house in range(1, 13):
            score = self.sarvashtakavarga["house_scores"][house]
            
            transit_scores[house] = {
                "score": score,
                "transit_result": "Favorable" if score >= 28 else "Moderate" if score >= 22 else "Challenging",
                "recommendation": self._get_transit_recommendation(score)
            }
        
        return transit_scores
    
    def _get_transit_recommendation(self, score: int) -> str:
        """Get recommendations for transits through houses."""
        if score >= 30:
            return "Excellent time for activities related to this house"
        elif score >= 25:
            return "Good time for initiatives in this area"
        elif score >= 20:
            return "Proceed with caution, moderate support"
        else:
            return "Delay major activities, wait for better period"
