"""
Comprehensive Dosha Detection System for Vedic Astrology.

This module detects all major doshas (malefic combinations) including:
- Manglik Dosha (Mars affliction affecting marriage)
- Kaal Sarp Dosha (Rahu-Ketu axis affliction)
- Putra Dosha (afflictions affecting children)
- Pitra Dosha (ancestral afflictions)
- Nadi Dosha (compatibility dosha)
- Bhakoot Dosha (compatibility dosha)
- Arishta Yogas (health afflictions)
"""

from typing import List, Dict, Any, Optional, Tuple
from src.models.comprehensive_chart import Yoga, Chart, PlanetInChart


class DoshaDetector:
    """Detect all major doshas in a Vedic birth chart."""
    
    # Nakshatra to Nadi mapping (for Kundali matching)
    NAKSHATRA_NADI = {
        # Aadi Nadi (1, 10, 19)
        1: "Aadi", 10: "Aadi", 19: "Aadi",  # Ashwini, Magha, Mula
        # Madhya Nadi (2, 5, 7, 11, 14, 16, 20, 23, 25)
        2: "Madhya", 5: "Madhya", 7: "Madhya", 11: "Madhya", 14: "Madhya",
        16: "Madhya", 20: "Madhya", 23: "Madhya", 25: "Madhya",
        # Antya Nadi (3, 6, 9, 12, 15, 18, 21, 24, 27)
        3: "Antya", 6: "Antya", 9: "Antya", 12: "Antya", 15: "Antya",
        18: "Antya", 21: "Antya", 24: "Antya", 27: "Antya",
        # Remaining mapped to Madhya
        4: "Madhya", 8: "Madhya", 13: "Madhya", 17: "Madhya",
        22: "Madhya", 26: "Madhya"
    }
    
    # Sign lordships
    SIGN_LORDS = {
        "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
        "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Mars",
        "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
    }
    
    # Kaal Sarp Dosha types based on Rahu house position
    KAAL_SARP_TYPES = {
        1: "Anant Kaal Sarp Dosha",
        2: "Kulik Kaal Sarp Dosha",
        3: "Vasuki Kaal Sarp Dosha",
        4: "Shankhapal Kaal Sarp Dosha",
        5: "Padma Kaal Sarp Dosha",
        6: "Mahapadma Kaal Sarp Dosha",
        7: "Takshak Kaal Sarp Dosha",
        8: "Karkotak Kaal Sarp Dosha",
        9: "Shankhachur Kaal Sarp Dosha",
        10: "Ghatak Kaal Sarp Dosha",
        11: "Vishdhar Kaal Sarp Dosha",
        12: "Sheshnag Kaal Sarp Dosha"
    }
    
    def __init__(self, chart_data: Dict[str, Any] = None):
        """Initialize the dosha detector with chart data.
        
        Args:
            chart_data: Dictionary containing chart calculation results from Chart.calculate()
        """
        self.chart_data = chart_data
        self.planet_positions = {}
        self.house_lords = {}
        self.moon_nakshatra = None
        
        if chart_data:
            self._prepare_chart_data_from_dict()
    
    def detect_all_doshas(self, chart: Chart, moon_nakshatra: int = None) -> List[Yoga]:
        """
        Detect all doshas in the given chart.
        
        Args:
            chart: Birth chart data
            moon_nakshatra: Moon's nakshatra number (1-27) for matching doshas
            
        Returns:
            List of detected doshas
        """
        self.chart_data = chart
        self.moon_nakshatra = moon_nakshatra
        self._prepare_chart_data()
        
        doshas = []
        
        # Detect different types of doshas
        doshas.extend(self._detect_manglik_dosha())
        doshas.extend(self._detect_kaal_sarp_dosha())
        doshas.extend(self._detect_putra_dosha())
        doshas.extend(self._detect_pitra_dosha())
        doshas.extend(self._detect_arishta_yogas())
        
        return doshas
    
    def _prepare_chart_data_from_dict(self):
        """Prepare chart data from dictionary format (from Chart.calculate())."""
        self.planet_positions = {}
        
        # Extract planetary positions from dictionary
        planets_data = self.chart_data.get('planetary_positions', {})
        for planet_name, planet_info in planets_data.items():
            house_data = planet_info.get('house', {})
            rashi_data = planet_info.get('rashi', {})
            nakshatra_data = planet_info.get('nakshatra', {})
            
            self.planet_positions[planet_name] = {
                'house': house_data.get('house_number'),
                'sign': rashi_data.get('rashi_name'),
                'longitude': planet_info.get('longitude'),
                'dignity': planet_info.get('dignity'),
                'is_retrograde': planet_info.get('is_retrograde', False)
            }
            
            # Extract Moon nakshatra if not set
            if planet_name == 'Moon' and not self.moon_nakshatra:
                self.moon_nakshatra = nakshatra_data.get('nakshatra_number')
        
        # House lords from chart data
        self.house_lords = self.chart_data.get('house_lords', {})
    
    def _prepare_chart_data(self):
        """Prepare chart data for dosha detection from Chart model object."""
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
    
    def _detect_manglik_dosha(self) -> List[Yoga]:
        """
        Detect Manglik Dosha (Mars affliction affecting marriage).
        
        Manglik Dosha occurs when Mars is placed in specific houses from:
        1. Ascendant (Lagna)
        2. Moon (Chandra Lagna)
        3. Venus (for some traditions)
        
        Houses: 1, 2, 4, 7, 8, 12
        """
        doshas = []
        
        mars_info = self.planet_positions.get('Mars', {})
        mars_house_from_asc = mars_info.get('house')
        
        if not mars_house_from_asc:
            return doshas
        
        # Manglik houses
        manglik_houses = [1, 2, 4, 7, 8, 12]
        
        # Check from Ascendant
        from_ascendant = mars_house_from_asc in manglik_houses
        
        # Check from Moon (Chandra Lagna)
        moon_house = self.planet_positions.get('Moon', {}).get('house')
        from_moon = False
        if moon_house:
            # Calculate house from Moon
            house_from_moon = ((mars_house_from_asc - moon_house) % 12) + 1
            if house_from_moon > 12:
                house_from_moon -= 12
            from_moon = house_from_moon in manglik_houses
        
        # Check from Venus (some traditions)
        venus_house = self.planet_positions.get('Venus', {}).get('house')
        from_venus = False
        if venus_house:
            house_from_venus = ((mars_house_from_asc - venus_house) % 12) + 1
            if house_from_venus > 12:
                house_from_venus -= 12
            from_venus = house_from_venus in manglik_houses
        
        # Determine if Manglik Dosha is present
        is_manglik = from_ascendant or from_moon or from_venus
        
        if is_manglik:
            # Check cancellation conditions
            cancellation_reasons = self._check_manglik_cancellation(mars_info, mars_house_from_asc)
            
            strength = "Weak" if cancellation_reasons else "Strong"
            if from_ascendant and from_moon:
                strength = "Very Strong" if not cancellation_reasons else "Moderate"
            
            description_parts = []
            if from_ascendant:
                description_parts.append(f"Mars in {mars_house_from_asc}th house from Ascendant")
            if from_moon:
                description_parts.append(f"Mars in manglik house from Moon")
            if from_venus:
                description_parts.append(f"Mars in manglik house from Venus")
            
            description = "; ".join(description_parts)
            
            if cancellation_reasons:
                description += f". Partial cancellation: {', '.join(cancellation_reasons)}"
            
            effects = "Delays in marriage, marital discord, disputes with spouse, impulsive behavior in relationships"
            if cancellation_reasons:
                effects = "Manglik effects partially cancelled - reduced marital discord, better compatibility if partner also has Manglik or strong benefics present"
            
            doshas.append(Yoga(
                name="Manglik Dosha",
                type="Dosha",
                planets_involved=["Mars"],
                houses_involved=[mars_house_from_asc],
                strength=strength,
                description=description,
                effects=effects
            ))
        
        return doshas
    
    def _check_manglik_cancellation(self, mars_info: Dict, mars_house: int) -> List[str]:
        """
        Check conditions that cancel or reduce Manglik Dosha.
        
        Cancellation conditions:
        1. Mars in own sign (Aries, Scorpio) or exaltation (Capricorn)
        2. Mars in 2nd house (less severe)
        3. Jupiter in Kendra (1, 4, 7, 10)
        4. Venus strongly placed
        5. Both partners have Manglik Dosha (checked separately in matching)
        """
        cancellations = []
        
        # Check if Mars is in own sign or exalted
        if mars_info.get('dignity') in ['Own', 'Exalted']:
            cancellations.append("Mars in own sign/exaltation")
        
        # Mars in 2nd house is less severe
        if mars_house == 2:
            cancellations.append("Mars in 2nd house (milder)")
        
        # Check Jupiter in Kendra
        jupiter_house = self.planet_positions.get('Jupiter', {}).get('house')
        if jupiter_house in [1, 4, 7, 10]:
            cancellations.append(f"Jupiter in Kendra ({jupiter_house}th house)")
        
        # Check Venus strength
        venus_info = self.planet_positions.get('Venus', {})
        if venus_info.get('dignity') in ['Own', 'Exalted']:
            cancellations.append("Venus strongly placed")
        
        return cancellations
    
    def _detect_kaal_sarp_dosha(self) -> List[Yoga]:
        """
        Detect Kaal Sarp Dosha (all planets hemmed between Rahu and Ketu).
        
        This dosha occurs when all 7 planets (Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn)
        are placed on one side of the Rahu-Ketu axis with no planet on the other side.
        
        There are 12 types based on Rahu's house position.
        """
        doshas = []
        
        rahu_house = self.planet_positions.get('Rahu', {}).get('house')
        ketu_house = self.planet_positions.get('Ketu', {}).get('house')
        
        if not rahu_house or not ketu_house:
            return doshas
        
        # Get positions of all 7 planets
        main_planets = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']
        planet_houses = []
        
        for planet in main_planets:
            house = self.planet_positions.get(planet, {}).get('house')
            if house:
                planet_houses.append(house)
        
        if len(planet_houses) < 7:
            return doshas  # All planets must be present
        
        # Check if all planets are on one side of Rahu-Ketu axis
        # Planets should be in consecutive houses from Rahu to Ketu (or vice versa)
        
        # Calculate if planets are hemmed between Rahu and Ketu
        planets_between = []
        
        # Determine direction (Rahu to Ketu or Ketu to Rahu)
        if rahu_house < ketu_house:
            # Check houses between Rahu and Ketu
            for house in planet_houses:
                if rahu_house < house < ketu_house:
                    planets_between.append(house)
        else:
            # Rahu is after Ketu (wraps around)
            for house in planet_houses:
                if house > rahu_house or house < ketu_house:
                    planets_between.append(house)
        
        # If all 7 planets are between Rahu and Ketu
        if len(planets_between) == 7:
            dosha_type = self.KAAL_SARP_TYPES.get(rahu_house, "Kaal Sarp Dosha")
            
            # Check for partial Kaal Sarp (Kaal Sarp Yoga - beneficial variation)
            is_partial = self._check_partial_kaal_sarp()
            
            strength = "Moderate" if is_partial else "Strong"
            description = f"{dosha_type} - All 7 planets between Rahu (house {rahu_house}) and Ketu (house {ketu_house})"
            
            if is_partial:
                description += ". Partial Kaal Sarp (one planet slightly outside axis)"
            
            effects = "Delays in life goals, obstacles in career, mental stress, serpent dreams. "
            effects += "However, can give sudden rise after struggles, spiritual inclination, research abilities."
            
            if is_partial:
                effects = "Mild Kaal Sarp effects - some delays but also opportunities for transformation and success"
            
            doshas.append(Yoga(
                name=dosha_type,
                type="Dosha",
                planets_involved=["Rahu", "Ketu"] + main_planets,
                houses_involved=[rahu_house, ketu_house],
                strength=strength,
                description=description,
                effects=effects
            ))
        
        return doshas
    
    def _check_partial_kaal_sarp(self) -> bool:
        """
        Check if it's partial Kaal Sarp (one planet slightly outside the axis).
        Partial Kaal Sarp has milder effects.
        """
        # Simplified check - in reality, need to check exact degrees
        # Return False for now (full detection)
        return False
    
    def _detect_putra_dosha(self) -> List[Yoga]:
        """
        Detect Putra Dosha (afflictions affecting children/progeny).
        
        Conditions:
        1. 5th house afflicted by malefics (Mars, Saturn, Rahu, Ketu)
        2. 5th lord debilitated or combust
        3. Jupiter (karaka for children) afflicted
        4. No benefics in 5th house
        """
        doshas = []
        
        # Check 5th house for malefics
        malefics_in_5th = []
        for planet in ['Mars', 'Saturn', 'Rahu', 'Ketu', 'Sun']:
            if self.planet_positions.get(planet, {}).get('house') == 5:
                malefics_in_5th.append(planet)
        
        # Check 5th lord condition
        lord_5 = self.house_lords.get(5)
        lord_5_info = self.planet_positions.get(lord_5, {})
        lord_5_weak = lord_5_info.get('dignity') == 'Debilitated'
        
        # Check Jupiter condition
        jupiter_info = self.planet_positions.get('Jupiter', {})
        jupiter_afflicted = (
            jupiter_info.get('dignity') == 'Debilitated' or
            jupiter_info.get('house') in [6, 8, 12]
        )
        
        # Determine if Putra Dosha is present
        has_dosha = False
        description_parts = []
        
        if len(malefics_in_5th) >= 2:
            has_dosha = True
            description_parts.append(f"Multiple malefics ({', '.join(malefics_in_5th)}) in 5th house")
        
        if lord_5_weak:
            has_dosha = True
            description_parts.append(f"5th lord ({lord_5}) debilitated")
        
        if jupiter_afflicted:
            description_parts.append("Jupiter (karaka for children) afflicted")
        
        if has_dosha:
            strength = "Strong" if (len(malefics_in_5th) >= 2 and lord_5_weak) else "Moderate"
            
            doshas.append(Yoga(
                name="Putra Dosha",
                type="Dosha",
                planets_involved=malefics_in_5th + [lord_5] if lord_5 else malefics_in_5th,
                houses_involved=[5],
                strength=strength,
                description="; ".join(description_parts),
                effects="Delays in childbirth, difficulties in conceiving, need for medical intervention, perform remedies for children"
            ))
        
        return doshas
    
    def _detect_pitra_dosha(self) -> List[Yoga]:
        """
        Detect Pitra Dosha (ancestral afflictions).
        
        Conditions:
        1. Sun conjunct or aspected by Rahu
        2. 9th house (house of father/ancestors) afflicted by malefics
        3. Sun in 5th house with Rahu/Ketu
        4. 9th lord debilitated
        """
        doshas = []
        
        sun_house = self.planet_positions.get('Sun', {}).get('house')
        rahu_house = self.planet_positions.get('Rahu', {}).get('house')
        ketu_house = self.planet_positions.get('Ketu', {}).get('house')
        
        has_dosha = False
        description_parts = []
        planets_involved = []
        
        # Check Sun-Rahu conjunction
        if sun_house == rahu_house:
            has_dosha = True
            description_parts.append(f"Sun conjunct Rahu in {sun_house}th house")
            planets_involved.extend(['Sun', 'Rahu'])
        
        # Check Sun-Rahu opposition (7th house aspect)
        if sun_house and rahu_house and abs(sun_house - rahu_house) == 6:
            has_dosha = True
            description_parts.append(f"Sun opposed by Rahu (houses {sun_house} and {rahu_house})")
            planets_involved.extend(['Sun', 'Rahu'])
        
        # Check Sun in 5th with Rahu/Ketu
        if sun_house == 5 and (rahu_house == 5 or ketu_house == 5):
            has_dosha = True
            node = "Rahu" if rahu_house == 5 else "Ketu"
            description_parts.append(f"Sun with {node} in 5th house")
            planets_involved.extend(['Sun', node])
        
        # Check 9th house afflictions
        malefics_in_9th = []
        for planet in ['Mars', 'Saturn', 'Rahu', 'Ketu']:
            if self.planet_positions.get(planet, {}).get('house') == 9:
                malefics_in_9th.append(planet)
        
        if len(malefics_in_9th) >= 2:
            has_dosha = True
            description_parts.append(f"9th house afflicted by {', '.join(malefics_in_9th)}")
            planets_involved.extend(malefics_in_9th)
        
        # Check 9th lord
        lord_9 = self.house_lords.get(9)
        if lord_9:
            lord_9_info = self.planet_positions.get(lord_9, {})
            if lord_9_info.get('dignity') == 'Debilitated':
                has_dosha = True
                description_parts.append(f"9th lord ({lord_9}) debilitated")
                planets_involved.append(lord_9)
        
        if has_dosha:
            strength = "Strong" if len(description_parts) >= 2 else "Moderate"
            
            doshas.append(Yoga(
                name="Pitra Dosha",
                type="Dosha",
                planets_involved=list(set(planets_involved)),
                houses_involved=[9, 5] if sun_house == 5 else [9],
                strength=strength,
                description="; ".join(description_parts),
                effects="Ancestral displeasure, family disputes, obstacles due to forefathers' karma, need for ancestor worship and remedies"
            ))
        
        return doshas
    
    def _detect_arishta_yogas(self) -> List[Yoga]:
        """
        Detect Arishta Yogas (health afflictions and chronic illness indicators).
        
        Conditions:
        1. Malefics in 6th, 8th, or 12th houses
        2. Ascendant lord debilitated
        3. 6th lord stronger than ascendant lord
        4. Moon or Sun severely afflicted
        """
        doshas = []
        
        # Check malefics in dusthana houses (6, 8, 12)
        malefics_in_dusthana = {}
        for house in [6, 8, 12]:
            malefics = []
            for planet in ['Mars', 'Saturn', 'Rahu', 'Ketu']:
                if self.planet_positions.get(planet, {}).get('house') == house:
                    malefics.append(planet)
            if malefics:
                malefics_in_dusthana[house] = malefics
        
        # Check ascendant lord
        lord_1 = self.house_lords.get(1)
        lord_1_info = self.planet_positions.get(lord_1, {})
        lagna_lord_weak = lord_1_info.get('dignity') == 'Debilitated'
        
        # Check 6th lord
        lord_6 = self.house_lords.get(6)
        lord_6_info = self.planet_positions.get(lord_6, {})
        sixth_lord_strong = lord_6_info.get('dignity') in ['Own', 'Exalted']
        
        # Check Moon/Sun affliction
        moon_info = self.planet_positions.get('Moon', {})
        sun_info = self.planet_positions.get('Sun', {})
        
        moon_afflicted = (
            moon_info.get('house') in [6, 8, 12] or
            moon_info.get('dignity') == 'Debilitated'
        )
        
        sun_afflicted = (
            sun_info.get('house') in [6, 8, 12] or
            sun_info.get('dignity') == 'Debilitated'
        )
        
        # Determine if Arishta Yoga is present
        has_dosha = False
        description_parts = []
        planets_involved = []
        
        if len(malefics_in_dusthana) >= 2:
            has_dosha = True
            for house, malefics in malefics_in_dusthana.items():
                description_parts.append(f"Malefics ({', '.join(malefics)}) in {house}th house")
                planets_involved.extend(malefics)
        
        if lagna_lord_weak:
            has_dosha = True
            description_parts.append(f"Ascendant lord ({lord_1}) debilitated")
            planets_involved.append(lord_1)
        
        if sixth_lord_strong and lagna_lord_weak:
            has_dosha = True
            description_parts.append(f"6th lord ({lord_6}) stronger than Ascendant lord")
            planets_involved.append(lord_6)
        
        if moon_afflicted:
            description_parts.append("Moon afflicted (mental health concerns)")
            planets_involved.append('Moon')
        
        if sun_afflicted:
            description_parts.append("Sun afflicted (vitality concerns)")
            planets_involved.append('Sun')
        
        if has_dosha:
            strength = "Strong" if len(description_parts) >= 3 else "Moderate"
            
            doshas.append(Yoga(
                name="Arishta Yoga",
                type="Dosha",
                planets_involved=list(set(planets_involved)),
                houses_involved=[1, 6, 8, 12],
                strength=strength,
                description="; ".join(description_parts),
                effects="Health challenges, chronic illness susceptibility, need for preventive healthcare, mental health attention required"
            ))
        
        return doshas
    
    # Public API methods for individual dosha detection
    
    def detect_manglik_dosha(self) -> Dict[str, Any]:
        """Public API method to detect Manglik Dosha.
        
        Returns:
            Dictionary with dosha information
        """
        doshas = self._detect_manglik_dosha()
        
        if doshas:
            dosha = doshas[0]  # Take first (should only be one)
            return {
                'name': dosha.name,
                'present': True,
                'strength': dosha.strength,
                'description': dosha.description,
                'effects': [dosha.effects] if isinstance(dosha.effects, str) else dosha.effects,
                'cancellations': [],
                'remedies': [
                    "Worship Lord Hanuman on Tuesdays",
                    "Recite Mars mantras (Om Kram Kreem Kroum Sah Bhaumaya Namah)",
                    "Donate red lentils on Tuesdays",
                    "Kumbh Vivah (marriage with tree/idol) before actual marriage"
                ],
                'details': {
                    'planets_involved': dosha.planets_involved,
                    'houses_involved': dosha.houses_involved
                }
            }
        else:
            return {
                'name': 'Manglik Dosha',
                'present': False,
                'strength': None,
                'description': 'No Manglik Dosha present',
                'effects': [],
                'cancellations': [],
                'remedies': [],
                'details': {}
            }
    
    def detect_kaal_sarp_dosha(self) -> Dict[str, Any]:
        """Public API method to detect Kaal Sarp Dosha.
        
        Returns:
            Dictionary with dosha information
        """
        doshas = self._detect_kaal_sarp_dosha()
        
        if doshas:
            dosha = doshas[0]
            return {
                'name': dosha.name,
                'present': True,
                'strength': dosha.strength,
                'description': dosha.description,
                'effects': [dosha.effects] if isinstance(dosha.effects, str) else dosha.effects,
                'cancellations': [],
                'remedies': [
                    "Perform Kaal Sarp Dosha Puja at Trimbakeshwar or Ujjain",
                    "Recite Rahu-Ketu mantras daily",
                    "Donate to serpent deities",
                    "Wear Gomed (Hessonite) and Cat's Eye gemstones after consultation"
                ],
                'details': {
                    'planets_involved': dosha.planets_involved,
                    'houses_involved': dosha.houses_involved
                }
            }
        else:
            return {
                'name': 'Kaal Sarp Dosha',
                'present': False,
                'strength': None,
                'description': 'No Kaal Sarp Dosha present',
                'effects': [],
                'cancellations': [],
                'remedies': [],
                'details': {}
            }
    
    def detect_putra_dosha(self) -> Dict[str, Any]:
        """Public API method to detect Putra Dosha.
        
        Returns:
            Dictionary with dosha information
        """
        doshas = self._detect_putra_dosha()
        
        if doshas:
            dosha = doshas[0]
            return {
                'name': dosha.name,
                'present': True,
                'strength': dosha.strength,
                'description': dosha.description,
                'effects': [dosha.effects] if isinstance(dosha.effects, str) else dosha.effects,
                'cancellations': [],
                'remedies': [
                    "Worship Lord Ganesha for removing obstacles",
                    "Perform Santan Gopal Puja",
                    "Donate to children's welfare",
                    "Recite Putra Prapti mantras"
                ],
                'details': {
                    'planets_involved': dosha.planets_involved,
                    'houses_involved': dosha.houses_involved
                }
            }
        else:
            return {
                'name': 'Putra Dosha',
                'present': False,
                'strength': None,
                'description': 'No Putra Dosha present',
                'effects': [],
                'cancellations': [],
                'remedies': [],
                'details': {}
            }
    
    def detect_pitra_dosha(self) -> Dict[str, Any]:
        """Public API method to detect Pitra Dosha.
        
        Returns:
            Dictionary with dosha information
        """
        doshas = self._detect_pitra_dosha()
        
        if doshas:
            dosha = doshas[0]
            return {
                'name': dosha.name,
                'present': True,
                'strength': dosha.strength,
                'description': dosha.description,
                'effects': [dosha.effects] if isinstance(dosha.effects, str) else dosha.effects,
                'cancellations': [],
                'remedies': [
                    "Perform Pitra Dosha Puja and Shradh rituals",
                    "Feed Brahmins and poor on Amavasya",
                    "Donate to ancestral causes",
                    "Visit Gaya for Pind Daan"
                ],
                'details': {
                    'planets_involved': dosha.planets_involved,
                    'houses_involved': dosha.houses_involved
                }
            }
        else:
            return {
                'name': 'Pitra Dosha',
                'present': False,
                'strength': None,
                'description': 'No Pitra Dosha present',
                'effects': [],
                'cancellations': [],
                'remedies': [],
                'details': {}
            }
    
    def detect_arishta_yoga(self) -> Dict[str, Any]:
        """Public API method to detect Arishta Yoga.
        
        Returns:
            Dictionary with dosha information
        """
        doshas = self._detect_arishta_yogas()
        
        if doshas:
            dosha = doshas[0]
            return {
                'name': dosha.name,
                'present': True,
                'strength': dosha.strength,
                'description': dosha.description,
                'effects': [dosha.effects] if isinstance(dosha.effects, str) else dosha.effects,
                'cancellations': [],
                'remedies': [
                    "Regular health checkups and preventive care",
                    "Worship Dhanvantari (God of health)",
                    "Recite Mahamrityunjaya Mantra",
                    "Maintain healthy lifestyle and stress management"
                ],
                'details': {
                    'planets_involved': dosha.planets_involved,
                    'houses_involved': dosha.houses_involved
                }
            }
        else:
            return {
                'name': 'Arishta Yoga',
                'present': False,
                'strength': None,
                'description': 'No Arishta Yoga present',
                'effects': [],
                'cancellations': [],
                'remedies': [],
                'details': {}
            }
    
    # Matching-specific dosha detection (used in compatibility API)
    
    def check_nadi_dosha(self, partner_chart_data: Dict[str, Any]) -> Dict[str, Any]:
        """Check Nadi Dosha for Kundali matching (public API method).
        
        Args:
            partner_chart_data: Partner's chart data dictionary
            
        Returns:
            Dictionary with Nadi Dosha analysis
        """
        # Get Moon nakshatras
        moon1_nak = self.moon_nakshatra
        if not moon1_nak:
            moon1_data = self.chart_data.get('planetary_positions', {}).get('Moon', {})
            moon1_nak = moon1_data.get('nakshatra', {}).get('nakshatra_number')
        
        partner_moon = partner_chart_data.get('planetary_positions', {}).get('Moon', {})
        moon2_nak = partner_moon.get('nakshatra', {}).get('nakshatra_number')
        
        if not moon1_nak or not moon2_nak:
            return {
                'present': False,
                'same_nadi': False,
                'severity': 'None',
                'description': 'Unable to determine Nadi',
                'remedies': []
            }
        
        nadi1 = self.NAKSHATRA_NADI.get(moon1_nak)
        nadi2 = self.NAKSHATRA_NADI.get(moon2_nak)
        
        if nadi1 == nadi2:
            return {
                'present': True,
                'same_nadi': True,
                'nadi_type': nadi1,
                'severity': 'High',
                'description': f'Both partners have {nadi1} Nadi - genetic incompatibility',
                'remedies': [
                    "Perform Nadi Dosha Nivaran Puja",
                    "Check if same Nakshatra but different Pada (may cancel dosha)",
                    "Consult expert astrologer for confirmation",
                    "Consider medical consultation for family planning"
                ]
            }
        else:
            return {
                'present': False,
                'same_nadi': False,
                'severity': 'None',
                'description': f'Different Nadis ({nadi1} and {nadi2}) - no Nadi Dosha',
                'remedies': []
            }
    
    def check_bhakoot_dosha(self, partner_chart_data: Dict[str, Any]) -> Dict[str, Any]:
        """Check Bhakoot Dosha for Kundali matching (public API method).
        
        Args:
            partner_chart_data: Partner's chart data dictionary
            
        Returns:
            Dictionary with Bhakoot Dosha analysis
        """
        # Get Moon signs
        moon1_data = self.chart_data.get('planetary_positions', {}).get('Moon', {})
        sign1 = moon1_data.get('rashi', {}).get('rashi_name')
        
        moon2_data = partner_chart_data.get('planetary_positions', {}).get('Moon', {})
        sign2 = moon2_data.get('rashi', {}).get('rashi_name')
        
        if not sign1 or not sign2:
            return {
                'present': False,
                'severity': 'None',
                'description': 'Unable to determine Moon signs',
                'remedies': []
            }
        
        signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
                "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
        
        if sign1 not in signs or sign2 not in signs:
            return {
                'present': False,
                'severity': 'None',
                'description': 'Invalid sign names',
                'remedies': []
            }
        
        pos1 = signs.index(sign1) + 1
        pos2 = signs.index(sign2) + 1
        
        # Calculate relative position
        diff = abs(pos1 - pos2)
        if diff > 6:
            diff = 12 - diff
        
        # Dosha if in 2-12, 5-9, or 6-8 positions
        if diff in [1, 4, 5]:  # 2-12 is diff 1, 5-9 is diff 4, 6-8 is diff 5
            dosha_type = {
                1: "2-12 position",
                4: "5-9 position",
                5: "6-8 position"
            }.get(diff, "unfavorable position")
            
            return {
                'present': True,
                'position_type': dosha_type,
                'severity': 'Moderate',
                'description': f'Moon signs in {dosha_type} ({sign1} and {sign2})',
                'remedies': [
                    "Perform Bhakoot Dosha Shanti Puja",
                    "Worship Lord Shiva and Goddess Parvati",
                    "Recite Mahamrityunjaya Mantra",
                    "Consider astrological remedies based on specific position"
                ]
            }
        else:
            return {
                'present': False,
                'severity': 'None',
                'description': f'Moon signs in favorable position ({sign1} and {sign2})',
                'remedies': []
            }
    
    def detect_nadi_dosha(self, nakshatra1: int, nakshatra2: int) -> Optional[Yoga]:
        """
        Detect Nadi Dosha for Kundali matching.
        
        Args:
            nakshatra1: Boy's Moon nakshatra (1-27)
            nakshatra2: Girl's Moon nakshatra (1-27)
            
        Returns:
            Dosha object if Nadi Dosha is present, None otherwise
        """
        nadi1 = self.NAKSHATRA_NADI.get(nakshatra1)
        nadi2 = self.NAKSHATRA_NADI.get(nakshatra2)
        
        if nadi1 == nadi2:
            return Yoga(
                name="Nadi Dosha",
                type="Matching Dosha",
                planets_involved=["Moon", "Moon"],
                houses_involved=[],
                strength="Strong",
                description=f"Both partners have {nadi1} Nadi (same Nadi)",
                effects="Potential health issues in children, genetic incompatibility, reduced progeny happiness. Exception: Same Nakshatra but different Pada may cancel."
            )
        
        return None
    
    def detect_bhakoot_dosha(self, sign1: str, sign2: str) -> Optional[Yoga]:
        """
        Detect Bhakoot Dosha for Kundali matching.
        
        Bhakoot Dosha occurs when Moon signs are in 2-12, 5-9, or 6-8 positions from each other.
        
        Args:
            sign1: Boy's Moon sign
            sign2: Girl's Moon sign
            
        Returns:
            Dosha object if Bhakoot Dosha is present, None otherwise
        """
        signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
                "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
        
        if sign1 not in signs or sign2 not in signs:
            return None
        
        pos1 = signs.index(sign1) + 1
        pos2 = signs.index(sign2) + 1
        
        # Calculate relative position
        diff = abs(pos1 - pos2)
        if diff > 6:
            diff = 12 - diff
        
        # Dosha if in 2-12, 5-9, or 6-8 positions
        if diff in [1, 4, 5]:  # 2-12 is diff 1, 5-9 is diff 4, 6-8 is diff 5
            dosha_type = {
                1: "2-12 position",
                4: "5-9 position",
                5: "6-8 position"
            }.get(diff, "unfavorable position")
            
            return Yoga(
                name="Bhakoot Dosha",
                type="Matching Dosha",
                planets_involved=["Moon", "Moon"],
                houses_involved=[],
                strength="Moderate",
                description=f"Moon signs in {dosha_type} ({sign1} and {sign2})",
                effects="Financial difficulties, health issues, lack of mutual understanding, family disputes"
            )
        
        return None
