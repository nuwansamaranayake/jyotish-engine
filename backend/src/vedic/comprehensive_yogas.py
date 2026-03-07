"""
Comprehensive Yoga Detection System for Vedic Astrology.
Detects major yogas including Raj Yogas, Dhana Yogas, Mahapurusha Yogas, and more.
"""

from typing import List, Dict, Any, Set
from src.models.comprehensive_chart import Yoga, Chart, PlanetInChart

class ComprehensiveYogaDetector:
    """Detect all major yogas in a Vedic birth chart."""
    
    # Planet mappings
    PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu", "Ascendant"]
    BENEFIC_PLANETS = ["Jupiter", "Venus", "Moon", "Mercury"]
    MALEFIC_PLANETS = ["Sun", "Mars", "Saturn", "Rahu", "Ketu"]
    
    # House categorizations
    KENDRA_HOUSES = [1, 4, 7, 10]  # Angular houses
    TRIKONA_HOUSES = [1, 5, 9]     # Trinal houses
    DUSTHANA_HOUSES = [6, 8, 12]   # Malefic houses
    UPACHAYA_HOUSES = [3, 6, 10, 11]  # Growing houses
    
    # Sign lordships
    SIGN_LORDS = {
        "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
        "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Mars",
        "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
    }
    
    # Exaltation signs
    EXALTATION_SIGNS = {
        "Sun": "Aries", "Moon": "Taurus", "Mars": "Capricorn", "Mercury": "Virgo",
        "Jupiter": "Cancer", "Venus": "Pisces", "Saturn": "Libra"
    }
    
    def __init__(self):
        """Initialize the yoga detector."""
        self.chart_data = None
        self.planet_positions = {}
        self.house_lords = {}
    
    def detect_all_yogas(self, chart: Chart) -> List[Yoga]:
        """Detect all yogas in the given chart."""
        self.chart_data = chart
        self._prepare_chart_data()
        
        yogas = []
        
        # Detect different categories of yogas
        yogas.extend(self._detect_raj_yogas())
        yogas.extend(self._detect_dhana_yogas())
        yogas.extend(self._detect_mahapurusha_yogas())
        yogas.extend(self._detect_special_combination_yogas())
        yogas.extend(self._detect_malefic_yogas())
        yogas.extend(self._detect_moon_yogas())
        yogas.extend(self._detect_sun_yogas())
        yogas.extend(self._detect_spiritual_yogas())
        
        return yogas
    
    def _prepare_chart_data(self):
        """Prepare chart data for yoga detection."""
        self.planet_positions = {}
        
        for planet in self.chart_data.planets:
            self.planet_positions[planet.planet] = {
                'house': planet.house,
                'sign': planet.sign,
                'longitude': planet.longitude,
                'dignity': planet.dignity,
                'is_retrograde': planet.is_retrograde
            }
        
        # Calculate house lords
        self.house_lords = {}
        for house_info in self.chart_data.houses:
            self.house_lords[house_info.house] = house_info.lord
    
    def _detect_raj_yogas(self) -> List[Yoga]:
        """Detect Raj Yogas (royal combinations) indicating power and status."""
        yogas = []
        
        # 1. Kendra-Trikona Raj Yoga
        for kendra in self.KENDRA_HOUSES:
            for trikona in self.TRIKONA_HOUSES:
                if kendra == trikona:  # Same house (1st house is both kendra and trikona)
                    continue
                
                kendra_lord = self.house_lords.get(kendra)
                trikona_lord = self.house_lords.get(trikona)
                
                if self._planets_in_conjunction(kendra_lord, trikona_lord):
                    yogas.append(Yoga(
                        name="Kendra-Trikona Raj Yoga",
                        type="Raj Yoga",
                        planets_involved=[kendra_lord, trikona_lord],
                        houses_involved=[kendra, trikona],
                        strength="Strong",
                        description=f"Lords of {kendra}th and {trikona}th houses in conjunction",
                        effects="Brings power, status, leadership qualities, and success in endeavors"
                    ))
                
                if self._planets_in_mutual_aspect(kendra_lord, trikona_lord):
                    yogas.append(Yoga(
                        name="Kendra-Trikona Raj Yoga (Aspect)",
                        type="Raj Yoga",
                        planets_involved=[kendra_lord, trikona_lord],
                        houses_involved=[kendra, trikona],
                        strength="Moderate",
                        description=f"Lords of {kendra}th and {trikona}th houses in mutual aspect",
                        effects="Provides authority, recognition, and gradual rise to prominence"
                    ))
        
        # 2. Neecha Bhanga Raj Yoga (Debilitation Cancellation)
        for planet_name, planet_info in self.planet_positions.items():
            if planet_info['dignity'] == 'Debilitated':
                if self._check_neecha_bhanga_conditions(planet_name, planet_info):
                    yogas.append(Yoga(
                        name="Neecha Bhanga Raj Yoga",
                        type="Raj Yoga",
                        planets_involved=[planet_name],
                        houses_involved=[planet_info['house']],
                        strength="Very Strong",
                        description=f"Debilitated {planet_name} gets cancellation and becomes powerful",
                        effects="Initially struggles, then rises to great heights through perseverance"
                    ))
        
        return yogas
    
    def _detect_dhana_yogas(self) -> List[Yoga]:
        """Detect Dhana Yogas (wealth combinations)."""
        yogas = []
        
        # 1. 2nd and 11th house lord conjunction
        lord_2 = self.house_lords.get(2)
        lord_11 = self.house_lords.get(11)
        
        if self._planets_in_conjunction(lord_2, lord_11):
            yogas.append(Yoga(
                name="Dhana Yoga (2-11)",
                type="Dhana Yoga",
                planets_involved=[lord_2, lord_11],
                houses_involved=[2, 11],
                strength="Strong",
                description="Lords of 2nd and 11th houses in conjunction",
                effects="Multiple sources of income, wealth accumulation, financial stability"
            ))
        
        # 2. 1st, 2nd, and 11th house lords connection
        lord_1 = self.house_lords.get(1)
        if (self._planets_in_conjunction(lord_1, lord_2) or 
            self._planets_in_conjunction(lord_1, lord_11)):
            yogas.append(Yoga(
                name="Dhana Yoga (Lagna Connection)",
                type="Dhana Yoga", 
                planets_involved=[lord_1, lord_2, lord_11],
                houses_involved=[1, 2, 11],
                strength="Moderate",
                description="Ascendant lord connected with wealth houses",
                effects="Self-made wealth, prosperity through personal efforts"
            ))
        
        # 3. Jupiter-Venus conjunction in wealth houses
        jupiter_house = self.planet_positions.get('Jupiter', {}).get('house')
        venus_house = self.planet_positions.get('Venus', {}).get('house')
        
        if (jupiter_house == venus_house and 
            jupiter_house in [2, 5, 9, 11]):
            yogas.append(Yoga(
                name="Guru-Shukra Dhana Yoga",
                type="Dhana Yoga",
                planets_involved=["Jupiter", "Venus"],
                houses_involved=[jupiter_house],
                strength="Strong",
                description=f"Jupiter and Venus conjunction in {jupiter_house}th house",
                effects="Wealth through knowledge, luxury, artistic pursuits, or spiritual work"
            ))
        
        return yogas
    
    def _detect_mahapurusha_yogas(self) -> List[Yoga]:
        """Detect Pancha Mahapurusha Yogas (five great person yogas)."""
        yogas = []
        
        mahapurusha_definitions = {
            "Mars": ("Ruchaka Yoga", "Makes a person brave, victorious, commander-like"),
            "Mercury": ("Bhadra Yoga", "Brings intelligence, eloquence, scholarly nature"),
            "Jupiter": ("Hamsa Yoga", "Provides wisdom, spirituality, righteous conduct"),
            "Venus": ("Malavya Yoga", "Grants beauty, luxury, artistic talents, happiness"),
            "Saturn": ("Shasha Yoga", "Gives leadership in practical matters, organizational skills")
        }
        
        for planet, (yoga_name, effects) in mahapurusha_definitions.items():
            planet_info = self.planet_positions.get(planet, {})
            planet_house = planet_info.get('house')
            planet_sign = planet_info.get('sign')
            
            # Check if planet is in kendra and in own sign or exaltation
            if (planet_house in self.KENDRA_HOUSES and 
                (planet_info.get('dignity') in ['Own', 'Exalted'])):
                
                strength = "Very Strong" if planet_info.get('dignity') == 'Exalted' else "Strong"
                
                yogas.append(Yoga(
                    name=yoga_name,
                    type="Mahapurusha Yoga",
                    planets_involved=[planet],
                    houses_involved=[planet_house],
                    strength=strength,
                    description=f"{planet} in {planet_sign} in {planet_house}th house (Kendra)",
                    effects=effects
                ))
        
        return yogas
    
    def _detect_special_combination_yogas(self) -> List[Yoga]:
        """Detect special planetary combination yogas."""
        yogas = []
        
        # 1. Gaja Kesari Yoga (Jupiter-Moon combination)
        jupiter_house = self.planet_positions.get('Jupiter', {}).get('house')
        moon_house = self.planet_positions.get('Moon', {}).get('house')
        
        if jupiter_house and moon_house:
            # Moon and Jupiter in Kendra from each other
            house_diff = abs(jupiter_house - moon_house)
            if house_diff in [0, 3, 6, 9] or house_diff == 0:  # Kendra relationship
                yogas.append(Yoga(
                    name="Gaja Kesari Yoga",
                    type="Special Yoga",
                    planets_involved=["Jupiter", "Moon"],
                    houses_involved=[jupiter_house, moon_house],
                    strength="Strong",
                    description="Jupiter and Moon in Kendra from each other",
                    effects="Intelligence, fame, virtuous conduct, prosperity, and respect in society"
                ))
        
        # 2. Adhi Yoga (Benefics in 6th, 7th, 8th from Moon)
        if moon_house:
            benefics_in_678 = []
            for house_offset in [6, 7, 8]:
                check_house = ((moon_house + house_offset - 1) % 12) + 1
                for planet in ["Jupiter", "Venus", "Mercury"]:
                    if self.planet_positions.get(planet, {}).get('house') == check_house:
                        benefics_in_678.append(planet)
            
            if len(benefics_in_678) >= 2:
                yogas.append(Yoga(
                    name="Adhi Yoga",
                    type="Special Yoga",
                    planets_involved=benefics_in_678,
                    houses_involved=[moon_house + 5, moon_house + 6, moon_house + 7],
                    strength="Strong",
                    description="Benefic planets in 6th, 7th, 8th from Moon",
                    effects="Leadership qualities, victory over enemies, prosperity, and high status"
                ))
        
        return yogas
    
    def _detect_malefic_yogas(self) -> List[Yoga]:
        """Detect challenging yogas that indicate difficulties."""
        yogas = []
        
        # Get planet positions
        moon_house = self.planet_positions.get('Moon', {}).get('house')
        jupiter_house = self.planet_positions.get('Jupiter', {}).get('house')
        
        # 1. Kemadruma Yoga (Moon isolated)
        if moon_house:
            prev_house = 12 if moon_house == 1 else moon_house - 1
            next_house = 1 if moon_house == 12 else moon_house + 1
            
            planets_prev = self._get_planets_in_house(prev_house)
            planets_next = self._get_planets_in_house(next_house)
            
            # Exclude Sun, Rahu, Ketu for this check
            beneficial_prev = [p for p in planets_prev if p not in ["Sun", "Rahu", "Ketu"]]
            beneficial_next = [p for p in planets_next if p not in ["Sun", "Rahu", "Ketu"]]
            
            if not beneficial_prev and not beneficial_next:
                yogas.append(Yoga(
                    name="Kemadruma Yoga",
                    type="Malefic Yoga",
                    planets_involved=["Moon"],
                    houses_involved=[moon_house],
                    strength="Moderate",
                    description="Moon isolated without planets on either side",
                    effects="Emotional instability, lack of support, financial struggles initially"
                ))
        
        # 2. Shakata Yoga (Moon-Jupiter opposition)
        if (jupiter_house and moon_house and 
            abs(jupiter_house - moon_house) == 6):
            yogas.append(Yoga(
                name="Shakata Yoga", 
                type="Malefic Yoga",
                planets_involved=["Moon", "Jupiter"],
                houses_involved=[moon_house, jupiter_house],
                strength="Weak",
                description="Moon and Jupiter in opposition (7th from each other)",
                effects="Fluctuations in fortune, ups and downs in life, inconsistent prosperity"
            ))
        
        return yogas
    
    def _detect_moon_yogas(self) -> List[Yoga]:
        """Detect Moon-specific yogas."""
        yogas = []
        
        moon_info = self.planet_positions.get('Moon', {})
        moon_house = moon_info.get('house')
        
        if not moon_house:
            return yogas
        
        # 1. Chandra Mangal Yoga (Moon-Mars conjunction)
        mars_house = self.planet_positions.get('Mars', {}).get('house')
        if moon_house == mars_house:
            yogas.append(Yoga(
                name="Chandra Mangal Yoga",
                type="Moon Yoga",
                planets_involved=["Moon", "Mars"],
                houses_involved=[moon_house],
                strength="Moderate",
                description="Moon and Mars in conjunction",
                effects="Wealth through real estate, business acumen, but potential for impulsive decisions"
            ))
        
        # 2. Sunapha Yoga (Planet other than Sun in 2nd from Moon)
        second_from_moon = 1 if moon_house == 12 else moon_house + 1
        planets_in_2nd = [p for p in self._get_planets_in_house(second_from_moon) 
                         if p not in ["Sun", "Rahu", "Ketu"]]
        
        if planets_in_2nd:
            yogas.append(Yoga(
                name="Sunapha Yoga",
                type="Moon Yoga", 
                planets_involved=planets_in_2nd + ["Moon"],
                houses_involved=[moon_house, second_from_moon],
                strength="Moderate",
                description=f"Planets {', '.join(planets_in_2nd)} in 2nd house from Moon",
                effects="Self-made success, intelligence, wealth through own efforts"
            ))
        
        return yogas
    
    def _detect_sun_yogas(self) -> List[Yoga]:
        """Detect Sun-specific yogas.""" 
        yogas = []
        
        sun_info = self.planet_positions.get('Sun', {})
        sun_house = sun_info.get('house')
        
        if not sun_house:
            return yogas
        
        # 1. Budhaditya Yoga (Sun-Mercury conjunction)
        mercury_house = self.planet_positions.get('Mercury', {}).get('house')
        if sun_house == mercury_house:
            yogas.append(Yoga(
                name="Budhaditya Yoga",
                type="Sun Yoga",
                planets_involved=["Sun", "Mercury"],
                houses_involved=[sun_house],
                strength="Strong",
                description="Sun and Mercury in conjunction",
                effects="Intelligence, eloquence, success in education, communication skills"
            ))
        
        return yogas
    
    def _detect_spiritual_yogas(self) -> List[Yoga]:
        """Detect yogas indicating spiritual inclination."""
        yogas = []
        
        # 1. Jupiter in Kendra + spiritually significant houses
        jupiter_house = self.planet_positions.get('Jupiter', {}).get('house')
        if jupiter_house in [1, 4, 5, 9, 12]:
            yogas.append(Yoga(
                name="Dharma Karmadhipati Yoga",
                type="Spiritual Yoga",
                planets_involved=["Jupiter"],
                houses_involved=[jupiter_house],
                strength="Moderate",
                description=f"Jupiter in {jupiter_house}th house",
                effects="Spiritual inclination, dharmic nature, interest in higher learning"
            ))
        
        # 2. 9th and 12th house lords connected
        lord_9 = self.house_lords.get(9)
        lord_12 = self.house_lords.get(12)
        if self._planets_in_conjunction(lord_9, lord_12):
            yogas.append(Yoga(
                name="Moksha Karaka Yoga",
                type="Spiritual Yoga", 
                planets_involved=[lord_9, lord_12],
                houses_involved=[9, 12],
                strength="Strong",
                description="Lords of 9th and 12th houses in conjunction",
                effects="Strong spiritual inclination, potential for liberation, foreign travels"
            ))
        
        return yogas
    
    # Helper methods
    def _planets_in_conjunction(self, planet1: str, planet2: str) -> bool:
        """Check if two planets are in conjunction (same house)."""
        if not planet1 or not planet2:
            return False
        house1 = self.planet_positions.get(planet1, {}).get('house')
        house2 = self.planet_positions.get(planet2, {}).get('house')
        return house1 == house2 and house1 is not None
    
    def _planets_in_mutual_aspect(self, planet1: str, planet2: str) -> bool:
        """Check if two planets aspect each other."""
        if not planet1 or not planet2:
            return False
        house1 = self.planet_positions.get(planet1, {}).get('house')
        house2 = self.planet_positions.get(planet2, {}).get('house')
        
        if not house1 or not house2:
            return False
        
        # Check 7th house aspect (all planets)
        return abs(house1 - house2) == 6
    
    def _check_neecha_bhanga_conditions(self, planet: str, planet_info: Dict) -> bool:
        """Check conditions for debilitation cancellation."""
        # This is a simplified check - real neecha bhanga has multiple conditions
        planet_house = planet_info.get('house')
        
        # If exaltation lord is in kendra from ascendant or moon
        # Or if the debilitated planet is in kendra
        return planet_house in self.KENDRA_HOUSES
    
    def _get_planets_in_house(self, house: int) -> List[str]:
        """Get list of planets in a specific house."""
        planets = []
        for planet, info in self.planet_positions.items():
            if info.get('house') == house:
                planets.append(planet)
        return planets