"""
Bhava Chart Service

Service for calculating Bhava (House) charts with different house systems.
"""

from typing import Dict, List, Optional
from datetime import datetime
import math

from src.models.bhava_chart import (
    BhavaChart, BhavaInfo, BhavaMadhya, PlanetInBhava,
    HouseSystem, StrengthLevel, BhavaChartResponse
)


class BhavaChartService:
    """Service for Bhava Chart calculations"""
    
    # House significations (Vedic tradition)
    HOUSE_SIGNIFICATIONS = {
        1: ["Self", "Personality", "Physical body", "Vitality", "Fame"],
        2: ["Wealth", "Family", "Speech", "Food", "Savings"],
        3: ["Siblings", "Courage", "Efforts", "Communication", "Short travels"],
        4: ["Mother", "Home", "Happiness", "Education", "Property", "Vehicles"],
        5: ["Children", "Intelligence", "Creativity", "Romance", "Speculation"],
        6: ["Enemies", "Diseases", "Debts", "Service", "Obstacles"],
        7: ["Spouse", "Partnership", "Business", "Marriage", "Travel abroad"],
        8: ["Longevity", "Death", "Transformation", "Occult", "Inheritance"],
        9: ["Father", "Luck", "Religion", "Higher education", "Long travels"],
        10: ["Career", "Status", "Government", "Authority", "Profession"],
        11: ["Gains", "Income", "Friends", "Aspirations", "Elder siblings"],
        12: ["Loss", "Expenses", "Isolation", "Spirituality", "Foreign lands", "Liberation"]
    }
    
    # Sign lords
    SIGN_LORDS = {
        'Aries': 'Mars', 'Taurus': 'Venus', 'Gemini': 'Mercury',
        'Cancer': 'Moon', 'Leo': 'Sun', 'Virgo': 'Mercury',
        'Libra': 'Venus', 'Scorpio': 'Mars', 'Sagittarius': 'Jupiter',
        'Capricorn': 'Saturn', 'Aquarius': 'Saturn', 'Pisces': 'Jupiter'
    }
    
    # Zodiac signs
    SIGNS = [
        'Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
        'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
    ]
    
    def calculate_bhava_chart(
        self,
        ascendant_degree: float,
        planets: List[Dict],
        house_system: HouseSystem = HouseSystem.WHOLE_SIGN
    ) -> BhavaChart:
        """
        Calculate complete Bhava chart.
        
        Args:
            ascendant_degree: Ascendant degree (0-360)
            planets: List of planet dictionaries with 'name', 'longitude', 'retrograde'
            house_system: House system to use
            
        Returns:
            Complete Bhava chart
        """
        
        # Calculate houses based on system
        if house_system == HouseSystem.WHOLE_SIGN:
            houses = self._calculate_whole_sign_houses(ascendant_degree)
        elif house_system == HouseSystem.EQUAL_HOUSE:
            houses = self._calculate_equal_houses(ascendant_degree)
        else:
            # Default to Whole Sign for unsupported systems
            houses = self._calculate_whole_sign_houses(ascendant_degree)
        
        # Assign planets to houses
        bhava_placements = self._assign_planets_to_bhavas(planets, houses)
        
        # Calculate strengths
        bhava_placements = self._calculate_bhava_strengths(bhava_placements)
        
        # Build house info
        house_list = []
        for house in houses:
            house_num = house['house_number']
            house_info = BhavaInfo(
                house_number=house_num,
                cusp_degree=house['cusp_degree'],
                bhava_madhya=house['bhava_madhya'],
                sign=house['sign'],
                lord=self._get_sign_lord(house['sign']),
                planets=bhava_placements.get(house_num, []),
                significations=self.HOUSE_SIGNIFICATIONS[house_num]
            )
            house_list.append(house_info)
        
        # Analysis
        strongest = self._identify_strongest_houses(house_list)
        empty = [h.house_number for h in house_list if len(h.planets) == 0]
        
        # Build result
        bhava_chart = BhavaChart(
            house_system=house_system,
            ascendant_degree=ascendant_degree,
            houses=house_list,
            strongest_houses=strongest,
            empty_houses=empty,
            metadata={
                'calculated_at': datetime.utcnow().isoformat(),
                'calculation_method': f'Vedic Bhava Chart - {house_system.value}'
            }
        )
        
        return bhava_chart
    
    def _calculate_whole_sign_houses(self, ascendant_degree: float) -> List[Dict]:
        """Calculate Whole Sign house system"""
        asc_sign = int(ascendant_degree / 30)
        
        houses = []
        for i in range(12):
            house_sign = (asc_sign + i) % 12
            cusp = house_sign * 30
            madhya = cusp + 15
            
            houses.append({
                'house_number': i + 1,
                'cusp_degree': cusp,
                'bhava_madhya': madhya,
                'sign': self.SIGNS[house_sign],
                'start_degree': cusp,
                'end_degree': (cusp + 30) % 360
            })
        
        return houses
    
    def _calculate_equal_houses(self, ascendant_degree: float) -> List[Dict]:
        """Calculate Equal House system"""
        houses = []
        for i in range(12):
            cusp = (ascendant_degree + (i * 30)) % 360
            madhya = (ascendant_degree + (i * 30) + 15) % 360
            
            houses.append({
                'house_number': i + 1,
                'cusp_degree': cusp,
                'bhava_madhya': madhya,
                'sign': self._get_sign_from_degree(cusp),
                'start_degree': cusp,
                'end_degree': (cusp + 30) % 360
            })
        
        return houses
    
    def _assign_planets_to_bhavas(
        self, 
        planets: List[Dict], 
        houses: List[Dict]
    ) -> Dict[int, List[Dict]]:
        """Assign each planet to its house"""
        bhava_chart = {i: [] for i in range(1, 13)}
        
        for planet in planets:
            planet_deg = planet['longitude']
            planet_name = planet['name']
            retrograde = planet.get('retrograde', False)
            
            for house in houses:
                if self._is_within_house(planet_deg, house):
                    distance = self._calculate_distance(
                        planet_deg, 
                        house['bhava_madhya']
                    )
                    
                    bhava_chart[house['house_number']].append({
                        'planet': planet_name,
                        'degree': planet_deg,
                        'distance_from_madhya': distance,
                        'retrograde': retrograde
                    })
                    break
        
        return bhava_chart
    
    def _is_within_house(self, planet_deg: float, house: Dict) -> bool:
        """Check if planet is within house boundaries"""
        start = house['start_degree']
        end = house['end_degree']
        
        # Handle wraparound case (e.g., 350° to 20°)
        if start < end:
            return start <= planet_deg < end
        else:
            return planet_deg >= start or planet_deg < end
    
    def _calculate_distance(self, deg1: float, deg2: float) -> float:
        """Calculate shortest angular distance between two degrees"""
        diff = abs(deg1 - deg2)
        if diff > 180:
            diff = 360 - diff
        return min(diff, 15)  # Max 15° from madhya in one house
    
    def _calculate_bhava_strengths(
        self, 
        bhava_chart: Dict[int, List[Dict]]
    ) -> Dict[int, List[PlanetInBhava]]:
        """Calculate strength based on proximity to Bhava Madhya"""
        result = {}
        
        for house_num, planets in bhava_chart.items():
            planet_list = []
            
            for planet_data in planets:
                distance = planet_data['distance_from_madhya']
                
                # Strength calculation: maximum at madhya, minimum at cusp
                strength = max(0, 100 - (distance / 15 * 100))
                
                # Determine strength level
                if strength > 80:
                    level = StrengthLevel.VERY_STRONG
                elif strength > 60:
                    level = StrengthLevel.STRONG
                elif strength > 40:
                    level = StrengthLevel.MODERATE
                else:
                    level = StrengthLevel.WEAK
                
                planet_list.append(PlanetInBhava(
                    planet=planet_data['planet'],
                    degree=planet_data['degree'],
                    distance_from_madhya=distance,
                    bhava_strength=strength,
                    strength_level=level,
                    retrograde=planet_data['retrograde']
                ))
            
            result[house_num] = planet_list
        
        return result
    
    def _identify_strongest_houses(self, houses: List[BhavaInfo]) -> List[int]:
        """Identify houses with planets near Bhava Madhya"""
        strong_houses = []
        
        for house in houses:
            for planet in house.planets:
                if planet.bhava_strength > 70:
                    strong_houses.append(house.house_number)
                    break
        
        return strong_houses
    
    def _get_sign_from_degree(self, degree: float) -> str:
        """Get zodiac sign from degree"""
        return self.SIGNS[int(degree / 30) % 12]
    
    def _get_sign_lord(self, sign: str) -> str:
        """Get planetary ruler of sign"""
        return self.SIGN_LORDS.get(sign, 'Unknown')
    
    def compare_with_rashi(
        self,
        bhava_chart: BhavaChart,
        rashi_positions: Dict[str, int]
    ) -> Dict:
        """
        Compare Bhava chart with Rashi (sign) chart.
        
        Args:
            bhava_chart: Calculated Bhava chart
            rashi_positions: Dictionary of planet -> rashi house number
            
        Returns:
            Comparison analysis
        """
        differences = []
        
        for house in bhava_chart.houses:
            for planet in house.planets:
                rashi_house = rashi_positions.get(planet.planet)
                bhava_house = house.house_number
                
                if rashi_house and rashi_house != bhava_house:
                    differences.append({
                        'planet': planet.planet,
                        'rashi_house': rashi_house,
                        'bhava_house': bhava_house,
                        'significance': (
                            f"Different house interpretation for {planet.planet}. "
                            f"Use Bhava for timing, Rashi for inherent nature."
                        )
                    })
        
        interpretation = self._interpret_differences(differences)
        
        return {
            'has_differences': len(differences) > 0,
            'differences': differences,
            'interpretation': interpretation
        }
    
    def _interpret_differences(self, differences: List[Dict]) -> str:
        """Interpret differences between Rashi and Bhava"""
        if not differences:
            return "Rashi and Bhava charts are identical (Whole Sign system)"
        
        return (
            f"Found {len(differences)} planetary placement differences. "
            "This affects house-based predictions. Use Bhava chart for "
            "timing of events, Rashi chart for inherent nature."
        )
