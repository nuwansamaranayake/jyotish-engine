"""
Aragala Service

Service for Jaimini system Aragala (Intervention/Obstruction) calculations.
"""

from typing import Dict, List
from datetime import datetime

from src.models.aragala import (
    AragalaDetail, HouseAragala, ChartAragala, PlanetAragala,
    AragalaType, AragalaPosition
)


class AragalaService:
    """Service for Aragala (Jaimini) calculations"""
    
    # Benefic and Malefic classification
    BENEFICS = ['Jupiter', 'Venus', 'Mercury']  # Mercury when with benefics
    MALEFICS = ['Sun', 'Mars', 'Saturn', 'Rahu', 'Ketu']
    NEUTRAL = ['Moon']  # Can be benefic or malefic based on paksha
    
    # House significations (Vedic tradition)
    HOUSE_SIGNIFICATIONS = {
        1: ["Self", "Personality", "Health", "Vitality"],
        2: ["Wealth", "Family", "Speech", "Food"],
        3: ["Siblings", "Courage", "Efforts", "Communication"],
        4: ["Mother", "Home", "Happiness", "Education"],
        5: ["Children", "Intelligence", "Creativity", "Romance"],
        6: ["Enemies", "Diseases", "Service", "Obstacles"],
        7: ["Spouse", "Partnership", "Business"],
        8: ["Longevity", "Transformation", "Occult"],
        9: ["Father", "Luck", "Religion", "Higher Learning"],
        10: ["Career", "Status", "Authority"],
        11: ["Gains", "Income", "Friends", "Aspirations"],
        12: ["Loss", "Expenses", "Spirituality", "Foreign Lands"]
    }
    
    def analyze_chart_aragala(self, planet_houses: Dict[str, int], chart_id: str = None) -> ChartAragala:
        """
        Complete Aragala analysis for entire chart.
        
        Args:
            planet_houses: Dictionary mapping planet names to house numbers (1-12)
            chart_id: Optional chart identifier
            
        Returns:
            Complete chart Aragala analysis
        """
        # Analyze each house
        house_aragala = {}
        for house in range(1, 13):
            analysis = self._analyze_house_aragala(house, planet_houses)
            house_aragala[f'house_{house}'] = analysis
        
        # Identify key findings
        strongest_support = self._find_strongest_support(house_aragala)
        strongest_obstruction = self._find_strongest_obstruction(house_aragala)
        
        # Generate insights
        insights = self._generate_insights(house_aragala)
        recommendations = self._generate_recommendations(house_aragala)
        
        return ChartAragala(
            chart_id=chart_id,
            house_wise_aragala=house_aragala,
            strongest_support=strongest_support,
            strongest_obstruction=strongest_obstruction,
            key_insights=insights,
            recommendations=recommendations,
            metadata={
                'calculated_at': datetime.utcnow().isoformat(),
                'methodology': 'Jaimini Sutras - Aragala System'
            }
        )
    
    def _analyze_house_aragala(
        self,
        reference_house: int,
        planet_houses: Dict[str, int]
    ) -> HouseAragala:
        """
        Analyze Aragala for one house.
        
        Aragala positions from reference house:
        - Primary: 2nd house (strongest intervention)
        - Secondary: 4th house (moderate intervention)
        - Tertiary: 11th house (weak intervention)
        
        Virodha (cancellation) positions:
        - 12th house cancels 2nd house Aragala
        - 10th house cancels 4th house Aragala
        - 3rd house cancels 11th house Aragala
        """
        # Define positions
        positions = {
            'primary': {
                'aragala': (reference_house % 12) + 1,  # 2nd house
                'virodha': ((reference_house + 10) % 12) + 1  # 12th house
            },
            'secondary': {
                'aragala': ((reference_house + 2) % 12) + 1,  # 4th house
                'virodha': ((reference_house + 8) % 12) + 1   # 10th house
            },
            'tertiary': {
                'aragala': ((reference_house + 9) % 12) + 1,  # 11th house
                'virodha': ((reference_house + 1) % 12) + 1   # 3rd house
            }
        }
        
        # Analyze each position
        aragala_details = {}
        for pos_name, houses in positions.items():
            detail = self._analyze_position(
                pos_name,
                houses['aragala'],
                houses['virodha'],
                planet_houses
            )
            aragala_details[pos_name] = detail
        
        # Calculate totals
        total_subha = sum(
            d.strength for d in aragala_details.values()
            if d.type == AragalaType.SUBHA
        )
        
        total_papa = sum(
            d.strength for d in aragala_details.values()
            if d.type == AragalaType.PAPA
        )
        
        net_strength = total_subha - total_papa
        overall = self._assess_overall(net_strength)
        
        return HouseAragala(
            reference_house=reference_house,
            primary=aragala_details['primary'],
            secondary=aragala_details['secondary'],
            tertiary=aragala_details['tertiary'],
            total_subha_strength=total_subha,
            total_papa_strength=total_papa,
            net_strength=net_strength,
            overall_assessment=overall,
            house_significations=self.HOUSE_SIGNIFICATIONS[reference_house]
        )
    
    def _analyze_position(
        self,
        position: str,
        aragala_house: int,
        virodha_house: int,
        planet_houses: Dict[str, int]
    ) -> AragalaDetail:
        """
        Analyze one Aragala position.
        
        Args:
            position: 'primary', 'secondary', or 'tertiary'
            aragala_house: House number for Aragala
            virodha_house: House number for Virodha (cancellation)
            planet_houses: Planet to house mapping
            
        Returns:
            Detailed Aragala analysis for this position
        """
        # Find planets in Aragala position
        aragala_planets = [
            p for p, h in planet_houses.items()
            if h == aragala_house and p not in ['Ascendant']
        ]
        
        # Find planets in Virodha position
        virodha_planets = [
            p for p, h in planet_houses.items()
            if h == virodha_house and p not in ['Ascendant']
        ]
        
        if not aragala_planets:
            return AragalaDetail(
                position=AragalaPosition(position),
                house_number=aragala_house,
                present=False,
                strength=0.0,
                type=AragalaType.NONE,
                planets=[],
                virodha_planets=[],
                virodha_active=False,
                effect="No intervention present"
            )
        
        # Classify planets
        benefic_count = sum(1 for p in aragala_planets if p in self.BENEFICS)
        malefic_count = sum(1 for p in aragala_planets if p in self.MALEFICS)
        
        # Determine type
        if benefic_count > malefic_count:
            aragala_type = AragalaType.SUBHA
            effect = "Benefic support and assistance"
        elif malefic_count > benefic_count:
            aragala_type = AragalaType.PAPA
            effect = "Malefic obstruction and hindrance"
        else:
            aragala_type = AragalaType.MIXED
            effect = "Mixed interventions - both support and obstacles"
        
        # Calculate strength
        base_strength = len(aragala_planets) * 10  # 10 points per planet
        
        # Position multiplier
        if position == 'primary':
            multiplier = 3.0
        elif position == 'secondary':
            multiplier = 2.0
        else:  # tertiary
            multiplier = 1.0
        
        total_strength = base_strength * multiplier
        
        # Check Virodha (cancellation)
        virodha_active = len(virodha_planets) > 0
        if virodha_active:
            virodha_reduction = len(virodha_planets) * 10 * multiplier
            total_strength = max(0, total_strength - virodha_reduction)
            
            virodha_planet_names = ', '.join(virodha_planets)
            if total_strength == 0:
                effect += f" (Completely cancelled by {virodha_planet_names})"
            else:
                effect += f" (Partially reduced by {virodha_planet_names})"
        
        return AragalaDetail(
            position=AragalaPosition(position),
            house_number=aragala_house,
            present=True,
            strength=total_strength,
            type=aragala_type,
            planets=aragala_planets,
            virodha_planets=virodha_planets,
            virodha_active=virodha_active,
            virodha_house=virodha_house if virodha_active else None,
            effect=effect
        )
    
    def _assess_overall(self, net_strength: float) -> str:
        """Assess overall Aragala effect"""
        if net_strength > 50:
            return "Strong support - favorable outcomes highly likely"
        elif net_strength > 20:
            return "Moderate support - generally favorable conditions"
        elif net_strength > -20:
            return "Balanced - mixed support and obstacles"
        elif net_strength > -50:
            return "Moderate obstruction - challenges likely, effort required"
        else:
            return "Strong obstruction - significant difficulties, strategic approach needed"
    
    def _find_strongest_support(self, house_aragala: Dict) -> Dict:
        """Find house with strongest benefic Aragala"""
        max_support = {'house': None, 'strength': 0}
        
        for house_key, analysis in house_aragala.items():
            if analysis.total_subha_strength > max_support['strength']:
                max_support = {
                    'house': analysis.reference_house,
                    'house_key': house_key,
                    'strength': analysis.total_subha_strength,
                    'significations': analysis.house_significations
                }
        
        return max_support
    
    def _find_strongest_obstruction(self, house_aragala: Dict) -> Dict:
        """Find house with strongest malefic Aragala"""
        max_obstruction = {'house': None, 'strength': 0}
        
        for house_key, analysis in house_aragala.items():
            if analysis.total_papa_strength > max_obstruction['strength']:
                max_obstruction = {
                    'house': analysis.reference_house,
                    'house_key': house_key,
                    'strength': analysis.total_papa_strength,
                    'significations': analysis.house_significations
                }
        
        return max_obstruction
    
    def _generate_insights(self, house_aragala: Dict) -> List[str]:
        """Generate key insights from Aragala analysis"""
        insights = []
        
        # Find houses with strong net support
        strong_support = [
            (k, v) for k, v in house_aragala.items()
            if v.net_strength > 30
        ]
        
        # Find houses with strong obstruction
        strong_obstruction = [
            (k, v) for k, v in house_aragala.items()
            if v.net_strength < -30
        ]
        
        if strong_support:
            houses = [v.reference_house for _, v in strong_support]
            insights.append(
                f"Strong support in houses: {', '.join(map(str, houses))}. "
                "These life areas have beneficial interventions from Jaimini Aragala."
            )
        
        if strong_obstruction:
            houses = [v.reference_house for _, v in strong_obstruction]
            insights.append(
                f"Significant obstacles in houses: {', '.join(map(str, houses))}. "
                "Extra effort and strategic timing needed in these areas per Jaimini system."
            )
        
        # Check for Virodha patterns
        virodha_count = sum(
            1 for _, v in house_aragala.items()
            if any([
                v.primary.virodha_active,
                v.secondary.virodha_active,
                v.tertiary.virodha_active
            ])
        )
        
        if virodha_count > 3:
            insights.append(
                "Multiple Virodha (cancellations) present in chart. "
                "Both supports and obstacles are being neutralized - "
                "outcomes depend more on personal effort than external factors."
            )
        
        if not insights:
            insights.append("Balanced Aragala pattern. Moderate external influences in most areas.")
        
        return insights
    
    def _generate_recommendations(self, house_aragala: Dict) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Leverage support
        support_houses = [
            v.reference_house for _, v in house_aragala.items()
            if v.net_strength > 20
        ]
        
        if support_houses:
            areas = []
            for house in support_houses:
                areas.extend(self.HOUSE_SIGNIFICATIONS[house][:2])
            
            recommendations.append(
                f"**Leverage Support**: Focus on {', '.join(areas[:4])}. "
                "These areas have benefic Jaimini Aragala - ideal for new initiatives."
            )
        
        # Overcome obstacles
        obstruction_houses = [
            v.reference_house for _, v in house_aragala.items()
            if v.net_strength < -20
        ]
        
        if obstruction_houses:
            areas = []
            for house in obstruction_houses:
                areas.extend(self.HOUSE_SIGNIFICATIONS[house][:2])
            
            recommendations.append(
                f"**Strategic Approach**: Exercise caution with {', '.join(areas[:4])}. "
                "Papa Aragala present - careful planning and expert guidance recommended."
            )
        
        # Timing with dasha
        recommendations.append(
            "**Timing Strategy**: Initiate activities in supported houses during "
            "favorable dasha periods of planets creating Subha Aragala for maximum benefit."
        )
        
        return recommendations
    
    def analyze_planet_aragala(
        self,
        planet_name: str,
        planet_houses: Dict[str, int],
        chart_id: str = None
    ) -> PlanetAragala:
        """
        Get Aragala affecting a specific planet.
        
        Args:
            planet_name: Name of the planet
            planet_houses: Planet to house mapping
            chart_id: Optional chart identifier
            
        Returns:
            Planet-specific Aragala analysis
        """
        # Find planet's house
        planet_house = planet_houses.get(planet_name)
        
        if not planet_house:
            raise ValueError(f"Planet {planet_name} not found in chart")
        
        # Get Aragala for that house
        house_aragala = self._analyze_house_aragala(planet_house, planet_houses)
        
        # Interpret for planet
        interpretation = self._interpret_for_planet(planet_name, house_aragala)
        
        return PlanetAragala(
            planet=planet_name,
            planet_house=planet_house,
            aragala_to_planet=house_aragala,
            interpretation=interpretation
        )
    
    def _interpret_for_planet(
        self,
        planet: str,
        aragala: HouseAragala
    ) -> str:
        """Interpret Aragala for specific planet"""
        planet_significations = {
            'Sun': 'authority, father, government, vitality',
            'Moon': 'mind, emotions, mother, public',
            'Mars': 'energy, courage, property, siblings',
            'Mercury': 'intellect, communication, business, friends',
            'Jupiter': 'wisdom, growth, children, spirituality',
            'Venus': 'relationships, art, luxury, spouse',
            'Saturn': 'discipline, delays, service, longevity',
            'Rahu': 'ambition, foreign, innovation, material success',
            'Ketu': 'spirituality, detachment, past life, moksha'
        }
        
        signif = planet_significations.get(planet, 'planetary matters')
        
        if aragala.net_strength > 20:
            return (
                f"{planet} receives strong Subha Aragala (benefic intervention). "
                f"Matters related to {signif} will have external support "
                f"and favorable interventions per Jaimini system. "
                f"Excellent for achievements in these areas."
            )
        elif aragala.net_strength < -20:
            return (
                f"{planet} faces Papa Aragala (malefic obstruction). "
                f"Matters related to {signif} will encounter hindrances "
                f"and require additional effort. Strategic timing and perseverance recommended."
            )
        else:
            return (
                f"{planet} has balanced Aragala. "
                f"Matters related to {signif} depend primarily on "
                f"personal effort rather than external interventions."
            )
