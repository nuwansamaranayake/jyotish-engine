"""
Enhanced Varshaphal Calculator - Complete Tajik System Implementation

Implements all 4 major enhancements:
1. Sahams (5 Arabic Parts with comprehensive analysis)
2. Tajik Yogas (4 types: Ishraf, Itthasala, Ikabala, Yamaya)
3. Enhanced Mudda Dasha (with detailed interpretations)
4. Monthly Predictions (synthesizing all components)

Classical References:
- Tajika Neelakanthi
- Varshaphal Paddathi
- Tajika Shastra texts
"""

import logging
from datetime import datetime, date, timedelta
from typing import Dict, List, Tuple, Optional
from src.models.varshaphal import (
    Saham, SahamCollection, Nakshatra,
    TajikaYoga, TajikaYogaCollection,
    MuddaDashaPeriod, MuddaDashaSystem,
    MonthlyHighlight, MonthlyPredictions
)

logger = logging.getLogger(__name__)


class EnhancedVarshaphalCalculator:
    """
    Complete enhanced Varshaphal calculator with all Tajik components.
    """
    
    SIGNS = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
             'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces']
    
    PLANET_SIGNS = {
        'Sun': ['Leo'],
        'Moon': ['Cancer'],
        'Mars': ['Aries', 'Scorpio'],
        'Mercury': ['Gemini', 'Virgo'],
        'Jupiter': ['Sagittarius', 'Pisces'],
        'Venus': ['Taurus', 'Libra'],
        'Saturn': ['Capricorn', 'Aquarius']
    }
    
    PLANET_AGES = {
        'Sun': 20,
        'Moon': 25,
        'Mars': 15,
        'Mercury': 20,
        'Jupiter': 30,
        'Venus': 25,
        'Saturn': 30
    }
    
    PLANET_ORDER = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']
    
    # Planet speeds (relative order for Itthasala)
    PLANET_SPEEDS = {
        'Moon': 1,
        'Mercury': 2,
        'Venus': 3,
        'Sun': 4,
        'Mars': 5,
        'Jupiter': 6,
        'Saturn': 7
    }
    
    NAKSHATRAS = [
        "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
        "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
        "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
        "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
        "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
    ]
    
    # ========== ENHANCEMENT 1: SAHAMS (Arabic Parts) ==========
    
    def calculate_sahams(
        self,
        annual_chart: Dict,
        natal_chart: Optional[Dict] = None
    ) -> SahamCollection:
        """
        Calculate all 5 essential Sahams with comprehensive analysis.
        
        Sahams:
        1. Punya Saham (Fortune): Asc + Moon - Sun
        2. Mrityu Saham (Longevity/Health): Asc + 8th Lord - Moon
        3. Vidya Saham (Learning): Asc + Jupiter - Mercury
        4. Vivaha Saham (Marriage): Asc + Venus - Saturn
        5. Rajya Saham (Authority): Asc + Sun - Mars
        """
        asc = annual_chart['ascendant']
        planets = {p['name']: p for p in annual_chart['planets']}
        
        logger.info("Calculating 5 essential Sahams...")
        
        punya = self._calculate_punya_saham(asc, planets, annual_chart)
        mrityu = self._calculate_mrityu_saham(asc, planets, annual_chart)
        vidya = self._calculate_vidya_saham(asc, planets, annual_chart)
        vivaha = self._calculate_vivaha_saham(asc, planets, annual_chart)
        rajya = self._calculate_rajya_saham(asc, planets, annual_chart)
        
        # Overall assessment
        all_sahams = [punya, mrityu, vidya, vivaha, rajya]
        most_favorable = self._find_strongest_saham(all_sahams)
        key_areas = self._extract_key_focus_areas(all_sahams)
        overall = self._assess_sahams_overall(all_sahams)
        
        logger.info(f"Sahams calculated. Strongest: {most_favorable}")
        
        return SahamCollection(
            punya_saham=punya,
            mrityu_saham=mrityu,
            vidya_saham=vidya,
            vivaha_saham=vivaha,
            rajya_saham=rajya,
            most_favorable=most_favorable,
            key_focus_areas=key_areas,
            overall_assessment=overall
        )
    
    def _calculate_punya_saham(self, asc: float, planets: Dict, annual_chart: Dict) -> Saham:
        """Calculate Punya Saham (Part of Fortune)."""
        # Formula: Asc + Moon - Sun
        longitude = (asc + planets['Moon']['longitude'] - planets['Sun']['longitude']) % 360
        
        return self._create_saham(
            name="Punya Saham",
            sanskrit_name="पुण्य सहम",
            longitude=longitude,
            annual_chart=annual_chart,
            formula="Asc + Moon - Sun",
            meaning="Fortune, prosperity, and overall success for the year",
            saham_type='punya'
        )
    
    def _calculate_mrityu_saham(self, asc: float, planets: Dict, annual_chart: Dict) -> Saham:
        """Calculate Mrityu Saham (Part of Death/Longevity) - HEALTH FOCUS ONLY."""
        # Formula: Asc + 8th Lord - Moon
        eighth_sign_idx = (int(asc / 30) + 7) % 12
        eighth_lord_name = self._get_sign_lord(eighth_sign_idx)
        eighth_lord_long = planets[eighth_lord_name]['longitude']
        
        longitude = (asc + eighth_lord_long - planets['Moon']['longitude']) % 360
        
        return self._create_saham(
            name="Mrityu Saham",
            sanskrit_name="मृत्यु सहम",
            longitude=longitude,
            annual_chart=annual_chart,
            formula="Asc + 8th Lord - Moon",
            meaning="Health, longevity, and vulnerable periods (NOT death prediction)",
            saham_type='mrityu'
        )
    
    def _calculate_vidya_saham(self, asc: float, planets: Dict, annual_chart: Dict) -> Saham:
        """Calculate Vidya Saham (Part of Learning)."""
        # Formula: Asc + Jupiter - Mercury
        longitude = (asc + planets['Jupiter']['longitude'] - planets['Mercury']['longitude']) % 360
        
        return self._create_saham(
            name="Vidya Saham",
            sanskrit_name="विद्या सहम",
            longitude=longitude,
            annual_chart=annual_chart,
            formula="Asc + Jupiter - Mercury",
            meaning="Education, knowledge acquisition, and intellectual growth",
            saham_type='vidya'
        )
    
    def _calculate_vivaha_saham(self, asc: float, planets: Dict, annual_chart: Dict) -> Saham:
        """Calculate Vivaha Saham (Part of Marriage)."""
        # Formula: Asc + Venus - Saturn
        longitude = (asc + planets['Venus']['longitude'] - planets['Saturn']['longitude']) % 360
        
        return self._create_saham(
            name="Vivaha Saham",
            sanskrit_name="विवाह सहम",
            longitude=longitude,
            annual_chart=annual_chart,
            formula="Asc + Venus - Saturn",
            meaning="Marriage prospects, relationship quality, and partnerships",
            saham_type='vivaha'
        )
    
    def _calculate_rajya_saham(self, asc: float, planets: Dict, annual_chart: Dict) -> Saham:
        """Calculate Rajya Saham (Part of Kingdom/Authority)."""
        # Formula: Asc + Sun - Mars
        longitude = (asc + planets['Sun']['longitude'] - planets['Mars']['longitude']) % 360
        
        return self._create_saham(
            name="Rajya Saham",
            sanskrit_name="राज्य सहम",
            longitude=longitude,
            annual_chart=annual_chart,
            formula="Asc + Sun - Mars",
            meaning="Power, authority, status, and government dealings",
            saham_type='rajya'
        )
    
    def _create_saham(
        self,
        name: str,
        sanskrit_name: str,
        longitude: float,
        annual_chart: Dict,
        formula: str,
        meaning: str,
        saham_type: str
    ) -> Saham:
        """Create a Saham object with full analysis."""
        sign_idx = int(longitude / 30)
        sign = self.SIGNS[sign_idx]
        degree_in_sign = longitude % 30
        house = self._get_house_from_longitude(longitude, annual_chart['ascendant'])
        nakshatra = self._get_nakshatra(longitude)
        
        # Generate interpretation
        interpretation = self._interpret_saham(sign, house, saham_type)
        themes = self._get_saham_themes(house, sign, saham_type)
        strength = self._assess_saham_strength(longitude, annual_chart, saham_type)
        favorable = self._is_favorable_saham_placement(house, saham_type)
        
        # Check aspects and conjunctions
        planets = annual_chart['planets']
        aspected_by = self._find_aspecting_planets(longitude, planets)
        conjunct_with = self._find_conjunctions(longitude, planets)
        
        # Recommendations
        activities = self._get_saham_activities(house, sign, saham_type)
        avoid = self._get_saham_cautions(house, aspected_by, saham_type)
        
        return Saham(
            name=name,
            sanskrit_name=sanskrit_name,
            longitude=longitude,
            sign=sign,
            sign_number=sign_idx + 1,
            house=house,
            degree_in_sign=degree_in_sign,
            nakshatra=nakshatra,
            meaning=meaning,
            formula=formula,
            interpretation=interpretation,
            yearly_significance=themes,
            strength=strength,
            favorable=favorable,
            aspected_by=aspected_by,
            conjunct_with=conjunct_with,
            favorable_activities=activities,
            things_to_avoid=avoid
        )
    
    def _get_nakshatra(self, longitude: float) -> Nakshatra:
        """Get nakshatra details for longitude."""
        nakshatra_num = int(longitude / 13.333333333) + 1
        pada = int((longitude % 13.333333333) / 3.333333333) + 1
        
        return Nakshatra(
            number=nakshatra_num,
            name=self.NAKSHATRAS[nakshatra_num - 1],
            pada=pada
        )
    
    def _get_house_from_longitude(self, longitude: float, asc: float) -> int:
        """Determine house number from longitude using whole sign system."""
        asc_sign = int(asc / 30)
        planet_sign = int(longitude / 30)
        house = ((planet_sign - asc_sign) % 12) + 1
        return house
    
    def _get_sign_lord(self, sign_idx: int) -> str:
        """Get lord of zodiac sign."""
        sign_name = self.SIGNS[sign_idx]
        for planet, signs in self.PLANET_SIGNS.items():
            if sign_name in signs:
                return planet
        return 'Sun'  # Fallback
    
    def _interpret_saham(self, sign: str, house: int, saham_type: str) -> str:
        """Generate interpretation for Saham placement."""
        interpretations = {
            'punya': {
                1: "Fortune manifests through personal initiatives. Excellent for personal growth and visibility.",
                2: "Financial prosperity and family happiness highlighted. Good year for wealth accumulation.",
                3: "Success through own efforts and courage. Communications bring fortune.",
                4: "Property matters and domestic happiness favored. Good for real estate.",
                5: "Children's success and creative projects bring fortune. Investments favored.",
                6: "Victory over competitors and obstacles. Job benefits.",
                7: "Partnership and business success. Marriage/business deals favored.",
                8: "Gains through inheritance or partner's resources. Hidden benefits.",
                9: "Fortune through spirituality and learning. Luck is strong - take risks.",
                10: "Career recognition and professional success. Authority figures favor you.",
                11: "Major financial gains and wish fulfillment. Excellent for income.",
                12: "Foreign connections and spiritual pursuits bring fortune."
            },
            'mrityu': {
                1: "⚠️ Extra health vigilance needed. Focus on immunity. Avoid overexertion.",
                2: "Health affected by diet. Watch food habits and financial worries.",
                3: "Minor accidents possible. Be careful in travels.",
                4: "Emotional health important. Mother's health focus.",
                5: "Children's health or creative stress may impact you.",
                6: "⚠️ Disease-prone period. Regular medical checkups essential.",
                7: "Partner's health may affect you. Mutual support important.",
                8: "⚠️ Vulnerable for chronic issues. Avoid risks. Good for healing.",
                9: "Generally protected. Long journeys need care.",
                10: "Work stress may affect health. Balance work and self-care.",
                11: "Friends support health. Social activities positive.",
                12: "⚠️ Hospitalization possible. Excellent for healing retreats."
            },
            'vidya': {
                1: "Excellent for education and self-study. Personal learning highlighted.",
                2: "Good learning environment. Family supports education.",
                3: "Learning through communication and short courses.",
                4: "Home-based learning favored. Emotional intelligence grows.",
                5: "Creative learning and teaching children. Excellent for education.",
                6: "Learning obstacles require persistence. Service-oriented education.",
                7: "Learning through partnerships. Good for collaborative study.",
                8: "Deep research and occult studies favored.",
                9: "Higher education and philosophical learning. Excellent for degrees.",
                10: "Professional learning and certifications. Career education favored.",
                11: "Learning brings gains. Good for skill development.",
                12: "Spiritual education and foreign learning opportunities."
            },
            'vivaha': {
                1: "Strong marriage indications. Personal charm attracts partners.",
                2: "Family supports marriage. Financial stability in relationships.",
                3: "Communication key in relationships. Meeting through siblings/friends.",
                4: "Domestic harmony favored. Marriage brings home happiness.",
                5: "Romance blooms. Excellent for love marriages.",
                6: "Relationship challenges require work. Health affects relationships.",
                7: "Excellent for marriage. Partnership matters highlighted.",
                8: "Relationship transformation. Deep bonding possible.",
                9: "Marriage through long distance or different culture. Fortune in partnerships.",
                10: "Career affects relationships. Status-oriented partnerships.",
                11: "Social network brings marriage opportunities. Friends become partners.",
                12: "Secret relationships or foreign marriage possible."
            },
            'rajya': {
                1: "Rise in authority and personal power. Leadership opportunities.",
                2: "Financial authority and resource management.",
                3: "Authority through communication. Leadership in local matters.",
                4: "Property authority and domestic leadership.",
                5: "Creative leadership. Authority through children or creativity.",
                6: "Authority challenges require persistence. Service leadership.",
                7: "Partnership authority. Good for business leadership.",
                8: "Hidden power and transformation of authority.",
                9: "Spiritual or educational authority. Government connections abroad.",
                10: "Career authority and recognition. Excellent for promotions.",
                11: "Authority brings gains. Social position elevated.",
                12: "Behind-the-scenes authority. Foreign government dealings."
            }
        }
        
        base = interpretations.get(saham_type, {}).get(house, "General influence on life matters.")
        
        # Add sign modification
        sign_note = f" {sign} adds its qualities to this placement."
        return base + sign_note + " **Note**: This is based on annual chart, not natal prediction."
    
    def _get_saham_themes(self, house: int, sign: str, saham_type: str) -> List[str]:
        """Get yearly themes based on Saham placement."""
        # Simplified - can be expanded
        return [
            f"Focus on house {house} matters",
            f"{sign} qualities emphasized",
            f"{saham_type.capitalize()} themes prominent"
        ]
    
    def _assess_saham_strength(self, longitude: float, annual_chart: Dict, saham_type: str) -> str:
        """Assess Saham strength."""
        sign_idx = int(longitude / 30)
        planets = annual_chart['planets']
        
        # Check aspects
        aspected_by = self._find_aspecting_planets(longitude, planets)
        
        benefics = ['Jupiter', 'Venus', 'Mercury']
        malefics = ['Sun', 'Mars', 'Saturn', 'Rahu', 'Ketu']
        
        benefic_aspects = [p for p in aspected_by if p in benefics]
        malefic_aspects = [p for p in aspected_by if p in malefics]
        
        # Assess
        if benefic_aspects and not malefic_aspects:
            return "Strong"
        elif malefic_aspects and not benefic_aspects:
            return "Weak"
        else:
            return "Moderate"
    
    def _is_favorable_saham_placement(self, house: int, saham_type: str) -> bool:
        """Check if house placement is favorable for this Saham."""
        favorable_houses = {
            'punya': [1, 2, 4, 5, 7, 9, 10, 11],
            'mrityu': [3, 9, 11],  # Less vulnerable houses
            'vidya': [1, 2, 4, 5, 9, 10, 11],
            'vivaha': [1, 2, 4, 5, 7, 11],
            'rajya': [1, 2, 3, 5, 9, 10, 11]
        }
        return house in favorable_houses.get(saham_type, [])
    
    def _find_aspecting_planets(
        self,
        longitude: float,
        planets: List[Dict],
        orb: float = 10.0
    ) -> List[str]:
        """Find planets aspecting this longitude."""
        aspecting = []
        
        for planet in planets:
            if planet['name'] in ['Ascendant', 'Ketu']:
                continue
            
            p_long = planet['longitude']
            
            # Check 7th aspect (opposition) - all planets
            opp_long = (p_long + 180) % 360
            if abs(self._angular_distance(opp_long, longitude)) <= orb:
                aspecting.append(planet['name'])
                continue
            
            # Special aspects
            if planet['name'] == 'Mars':
                fourth = (p_long + 90) % 360
                eighth = (p_long + 210) % 360
                if (abs(self._angular_distance(fourth, longitude)) <= orb or
                    abs(self._angular_distance(eighth, longitude)) <= orb):
                    aspecting.append(planet['name'])
            elif planet['name'] == 'Jupiter':
                fifth = (p_long + 120) % 360
                ninth = (p_long + 240) % 360
                if (abs(self._angular_distance(fifth, longitude)) <= orb or
                    abs(self._angular_distance(ninth, longitude)) <= orb):
                    aspecting.append(planet['name'])
            elif planet['name'] == 'Saturn':
                third = (p_long + 60) % 360
                tenth = (p_long + 270) % 360
                if (abs(self._angular_distance(third, longitude)) <= orb or
                    abs(self._angular_distance(tenth, longitude)) <= orb):
                    aspecting.append(planet['name'])
        
        return aspecting
    
    def _find_conjunctions(
        self,
        longitude: float,
        planets: List[Dict],
        orb: float = 5.0
    ) -> List[str]:
        """Find planets conjunct with this longitude."""
        conjunct = []
        
        for planet in planets:
            if planet['name'] == 'Ascendant':
                continue
            
            if abs(self._angular_distance(planet['longitude'], longitude)) <= orb:
                conjunct.append(planet['name'])
        
        return conjunct
    
    def _angular_distance(self, long1: float, long2: float) -> float:
        """Calculate shortest angular distance."""
        diff = abs(long1 - long2)
        if diff > 180:
            diff = 360 - diff
        return diff
    
    def _get_saham_activities(self, house: int, sign: str, saham_type: str) -> List[str]:
        """Get favorable activities for Saham."""
        # Simplified
        return ["Activities aligned with this placement", "Focus on indicated matters"]
    
    def _get_saham_cautions(self, house: int, aspects: List[str], saham_type: str) -> List[str]:
        """Get cautions for Saham."""
        cautions = []
        if 'Saturn' in aspects:
            cautions.append("Delays possible - patience required")
        if 'Mars' in aspects:
            cautions.append("Avoid hasty actions")
        if not cautions:
            cautions.append("Maintain balance and moderation")
        return cautions
    
    def _find_strongest_saham(self, sahams: List[Saham]) -> str:
        """Find strongest Saham."""
        strong = [s for s in sahams if s.strength == "Strong"]
        if strong:
            return strong[0].name
        
        favorable = [s for s in sahams if s.favorable]
        return favorable[0].name if favorable else sahams[0].name
    
    def _extract_key_focus_areas(self, sahams: List[Saham]) -> List[str]:
        """Extract key focus areas from Sahams."""
        areas = []
        for saham in sahams:
            if saham.favorable and saham.strength in ["Strong", "Moderate"]:
                if saham.yearly_significance:
                    areas.append(saham.yearly_significance[0])
        return areas[:5]
    
    def _assess_sahams_overall(self, sahams: List[Saham]) -> str:
        """Generate overall assessment."""
        strong_count = sum(1 for s in sahams if s.strength == "Strong")
        favorable_count = sum(1 for s in sahams if s.favorable)
        
        if strong_count >= 3:
            return "Overall very favorable year with multiple strong Sahams supporting success."
        elif favorable_count >= 3:
            return "Generally favorable year with good support in key areas."
        elif strong_count == 0:
            return "Challenging year requiring extra effort. Focus on Saham-indicated strengths."
        else:
            return "Mixed year with both opportunities and challenges. Strategic planning essential."
    
    # ========== ENHANCEMENT 2: TAJIK YOGAS (4 Types) ==========
    
    def detect_tajika_yogas(self, annual_chart: Dict) -> TajikaYogaCollection:
        """
        Detect all 4 types of Tajik Yogas:
        1. Ishraf: Planet aspecting own sign
        2. Itthasala: Faster planet applying to slower (within 12° orb)
        3. Ikabala: Two planets in mutual aspect
        4. Yamaya: Two planets equidistant from a third
        """
        planets = annual_chart['planets']
        
        logger.info("Detecting Tajik Yogas...")
        
        ishraf = self._detect_ishraf_yogas(planets, annual_chart)
        itthasala = self._detect_itthasala_yogas(planets)
        ikabala = self._detect_ikabala_yogas(planets)
        yamaya = self._detect_yamaya_yogas(planets)
        
        total = len(ishraf) + len(itthasala) + len(ikabala) + len(yamaya)
        
        all_yogas = ishraf + itthasala + ikabala + yamaya
        strongest = self._find_strongest_yoga(all_yogas) if all_yogas else None
        overall = self._assess_overall_yoga_effect(all_yogas)
        
        logger.info(f"Detected {total} Tajik Yogas")
        
        return TajikaYogaCollection(
            ishraf_yogas=ishraf,
            itthasala_yogas=itthasala,
            ikabala_yogas=ikabala,
            yamaya_yogas=yamaya,
            total_count=total,
            strongest_yoga=strongest,
            overall_effect=overall
        )
    
    def _detect_ishraf_yogas(self, planets: List[Dict], annual_chart: Dict) -> List[TajikaYoga]:
        """Detect Ishraf Yogas (planet aspecting own sign)."""
        yogas = []
        
        for planet_data in planets:
            planet = planet_data['name']
            
            if planet not in self.PLANET_SIGNS:
                continue
            
            planet_long = planet_data['longitude']
            planet_sign_idx = int(planet_long / 30)
            
            # Which sign does this planet aspect (7th aspect)?
            aspected_sign_idx = (planet_sign_idx + 6) % 12
            aspected_sign = self.SIGNS[aspected_sign_idx]
            
            # Does planet rule this aspected sign?
            if aspected_sign in self.PLANET_SIGNS[planet]:
                planet_sign = self.SIGNS[planet_sign_idx]
                
                yogas.append(TajikaYoga(
                    name=f"Ishraf Yoga ({planet})",
                    type="Ishraf",
                    planets_involved=[planet],
                    details={
                        'planet': planet,
                        'planet_position': f"{planet_long:.2f}° ({planet_sign})",
                        'aspected_sign': aspected_sign,
                        'aspect_type': '7th house (opposition)'
                    },
                    effect=(
                        f"{planet} aspects its own sign {aspected_sign}, creating Ishraf Yoga. "
                        f"This grants powerful results in {aspected_sign} matters and "
                        f"{planet}'s significations manifest strongly."
                    ),
                    strength="Strong",
                    benefic=planet in ['Jupiter', 'Venus', 'Mercury'],
                    timing="Throughout the year, especially when transits activate this axis",
                    life_areas_affected=[f"{planet} significations", f"{aspected_sign} matters"],
                    favorable_activities=[f"{planet}-related activities"],
                    classical_description="Ishraf (Mutabbir) - Planet aspecting own sign"
                ))
        
        return yogas
    
    def _detect_itthasala_yogas(self, planets: List[Dict]) -> List[TajikaYoga]:
        """Detect Itthasala Yogas (application)."""
        yogas = []
        ORB = 12.0
        
        main_planets = [p for p in planets if p['name'] in self.PLANET_SPEEDS]
        
        for i, p1_data in enumerate(main_planets):
            for p2_data in main_planets[i+1:]:
                p1, p2 = p1_data['name'], p2_data['name']
                
                # Determine faster planet
                if self.PLANET_SPEEDS[p1] < self.PLANET_SPEEDS[p2]:
                    faster, faster_data = p1, p1_data
                    slower, slower_data = p2, p2_data
                else:
                    faster, faster_data = p2, p2_data
                    slower, slower_data = p1, p1_data
                
                # Check if approaching
                f_long = faster_data['longitude']
                s_long = slower_data['longitude']
                
                separation = self._calculate_separation(f_long, s_long)
                
                if 0 < separation <= ORB:
                    yogas.append(TajikaYoga(
                        name=f"Itthasala Yoga ({faster}-{slower})",
                        type="Itthasala",
                        planets_involved=[faster, slower],
                        details={
                            'faster_planet': faster,
                            'slower_planet': slower,
                            'separation': f"{separation:.2f}°"
                        },
                        orb=separation,
                        effect=(
                            f"{faster} is applying towards {slower} (within {separation:.1f}°), "
                            f"creating Itthasala Yoga. Pending issues will reach fruition."
                        ),
                        strength="Strong" if separation < 6 else "Moderate",
                        benefic=faster in ['Jupiter', 'Venus'] and slower in ['Jupiter', 'Venus'],
                        timing=self._estimate_itthasala_timing(separation),
                        life_areas_affected=[f"{faster}-{slower} matters"],
                        favorable_activities=["Complete pending projects"]
                    ))
        
        return yogas
    
    def _detect_ikabala_yogas(self, planets: List[Dict]) -> List[TajikaYoga]:
        """Detect Ikabala Yogas (mutual aspect)."""
        yogas = []
        main_planets = [p for p in planets if p['name'] in self.PLANET_SPEEDS]
        
        for i, p1_data in enumerate(main_planets):
            for p2_data in main_planets[i+1:]:
                p1, p2 = p1_data['name'], p2_data['name']
                
                # Check mutual aspect
                p1_aspects_p2 = self._does_planet_aspect(p1_data, p2_data['longitude'])
                p2_aspects_p1 = self._does_planet_aspect(p2_data, p1_data['longitude'])
                
                if p1_aspects_p2 and p2_aspects_p1:
                    yogas.append(TajikaYoga(
                        name=f"Ikabala Yoga ({p1}-{p2})",
                        type="Ikabala",
                        planets_involved=[p1, p2],
                        details={
                            'planet_1': p1,
                            'planet_2': p2,
                            'mutual': True
                        },
                        effect=(
                            f"{p1} and {p2} are in mutual aspect, creating Ikabala Yoga. "
                            f"Cooperation and unification between their significations."
                        ),
                        strength="Moderate",
                        benefic=True,
                        timing="Throughout the year",
                        life_areas_affected=[f"{p1}-{p2} combined effects"],
                        favorable_activities=["Cooperative activities"]
                    ))
        
        return yogas
    
    def _detect_yamaya_yogas(self, planets: List[Dict]) -> List[TajikaYoga]:
        """Detect Yamaya Yogas (equidistance)."""
        yogas = []
        main_planets = [p for p in planets if p['name'] in self.PLANET_SPEEDS]
        
        for i, p1_data in enumerate(main_planets):
            for j, p2_data in enumerate(main_planets[i+1:], i+1):
                for p3_data in main_planets[j+1:]:
                    p1, p2, p3 = p1_data['name'], p2_data['name'], p3_data['name']
                    
                    dist_p1_p3 = abs(self._angular_distance(
                        p1_data['longitude'], p3_data['longitude']
                    ))
                    dist_p2_p3 = abs(self._angular_distance(
                        p2_data['longitude'], p3_data['longitude']
                    ))
                    
                    if abs(dist_p1_p3 - dist_p2_p3) <= 2.0:
                        yogas.append(TajikaYoga(
                            name=f"Yamaya Yoga ({p1}-{p2} from {p3})",
                            type="Yamaya",
                            planets_involved=[p1, p2, p3],
                            details={
                                'equidistant_planets': [p1, p2],
                                'central_planet': p3,
                                'distance': f"{dist_p1_p3:.2f}°"
                            },
                            effect=(
                                f"{p1} and {p2} are equidistant from {p3}, creating Yamaya Yoga. "
                                f"Equal influence and balanced results."
                            ),
                            strength="Moderate",
                            benefic=True,
                            timing="When any planet is activated",
                            life_areas_affected=["Balanced outcomes"],
                            favorable_activities=["Balanced decision-making"]
                        ))
        
        return yogas
    
    def _calculate_separation(self, faster_long: float, slower_long: float) -> float:
        """Calculate separation with direction."""
        diff = (slower_long - faster_long) % 360
        if diff > 180:
            diff -= 360
        return diff
    
    def _does_planet_aspect(
        self,
        planet_data: Dict,
        target_long: float,
        orb: float = 10.0
    ) -> bool:
        """Check if planet aspects target longitude."""
        p_long = planet_data['longitude']
        planet = planet_data['name']
        
        # 7th aspect
        if abs(self._angular_distance((p_long + 180) % 360, target_long)) <= orb:
            return True
        
        # Special aspects
        if planet == 'Mars':
            if (abs(self._angular_distance((p_long + 90) % 360, target_long)) <= orb or
                abs(self._angular_distance((p_long + 210) % 360, target_long)) <= orb):
                return True
        elif planet == 'Jupiter':
            if (abs(self._angular_distance((p_long + 120) % 360, target_long)) <= orb or
                abs(self._angular_distance((p_long + 240) % 360, target_long)) <= orb):
                return True
        elif planet == 'Saturn':
            if (abs(self._angular_distance((p_long + 60) % 360, target_long)) <= orb or
                abs(self._angular_distance((p_long + 270) % 360, target_long)) <= orb):
                return True
        
        return False
    
    def _estimate_itthasala_timing(self, orb: float) -> str:
        """Estimate when Itthasala completes."""
        if orb < 3:
            return "First quarter of the year"
        elif orb < 6:
            return "First half of the year"
        elif orb < 9:
            return "Mid-year"
        else:
            return "Second half of the year"
    
    def _find_strongest_yoga(self, yogas: List[TajikaYoga]) -> Optional[str]:
        """Find strongest yoga."""
        strong = [y for y in yogas if y.strength == "Strong"]
        return strong[0].name if strong else None
    
    def _assess_overall_yoga_effect(self, yogas: List[TajikaYoga]) -> str:
        """Assess overall effect."""
        if not yogas:
            return "No major Tajik Yogas present. Year follows general patterns."
        
        benefic_count = sum(1 for y in yogas if y.benefic)
        total = len(yogas)
        
        if benefic_count > total * 0.7:
            return f"{total} Tajik Yogas present, mostly benefic. Strong positive combinations."
        elif benefic_count < total * 0.3:
            return f"{total} Tajik Yogas present with challenging themes."
        else:
            return f"{total} Tajik Yogas present with mixed effects."
    
    # ========== ENHANCEMENT 3: ENHANCED MUDDA DASHA ==========
    
    def calculate_mudda_dasha(
        self,
        varshesh_planet: str,
        solar_return_date: date,
        annual_chart: Dict,
        year: int
    ) -> MuddaDashaSystem:
        """
        Calculate complete Enhanced Mudda Dasha system.
        
        Divides the year into 7 planetary periods based on planet ages.
        Starting from Varshesh planet, each planet gets proportional time.
        
        Args:
            varshesh_planet: Year lord planet (starting planet)
            solar_return_date: Solar return date
            annual_chart: Annual chart data
            year: Calendar year
        """
        logger.info(f"Calculating Mudda Dasha starting with {varshesh_planet}...")
        
        # Total age units
        total_age = sum(self.PLANET_AGES.values())
        
        # Days per age unit (365 days / 165 total age)
        year_days = 365
        days_per_age = year_days / total_age
        
        # Create planet sequence starting from Varshesh
        sequence = self._create_planet_sequence(varshesh_planet)
        
        # Calculate periods
        periods = []
        current_date = solar_return_date
        
        for planet in sequence:
            duration = int(self.PLANET_AGES[planet] * days_per_age)
            end_date = current_date + timedelta(days=duration - 1)
            
            # Get planet details from annual chart
            planet_data = self._get_planet_data(planet, annual_chart)
            
            period = self._create_mudda_period(
                planet,
                current_date,
                end_date,
                duration,
                planet_data,
                annual_chart,
                year
            )
            
            periods.append(period)
            current_date = end_date + timedelta(days=1)
        
        # Analyze periods
        most_favorable = self._find_most_favorable_period(periods)
        most_challenging = self._find_most_challenging_period(periods)
        transitions = [p.start_date for p in periods]
        
        logger.info(f"Mudda Dasha calculated with {len(periods)} periods")
        
        return MuddaDashaSystem(
            year=year,
            solar_return_date=solar_return_date.isoformat(),
            varshesh_planet=varshesh_planet,
            periods=periods,
            most_favorable_period=most_favorable,
            most_challenging_period=most_challenging,
            key_transition_dates=transitions,
            metadata={
                'calculation_method': 'Proportional age-based division',
                'total_periods': len(periods),
                'classical_reference': 'Tajik Neelakanthi'
            }
        )
    
    def _create_planet_sequence(self, varshesh: str) -> List[str]:
        """Create planet sequence starting from Varshesh."""
        start_idx = self.PLANET_ORDER.index(varshesh)
        return self.PLANET_ORDER[start_idx:] + self.PLANET_ORDER[:start_idx]
    
    def _get_planet_data(self, planet: str, annual_chart: Dict) -> Dict:
        """Get planet data from annual chart."""
        for p in annual_chart['planets']:
            if p['name'] == planet:
                return p
        return {}
    
    def _create_mudda_period(
        self,
        planet: str,
        start: date,
        end: date,
        duration: int,
        planet_data: Dict,
        annual_chart: Dict,
        year: int
    ) -> MuddaDashaPeriod:
        """Create Enhanced Mudda Dasha period object."""
        
        # Extract planet details
        house = self._get_house_from_longitude(
            planet_data.get('longitude', 0),
            annual_chart['ascendant']
        )
        sign_idx = int(planet_data.get('longitude', 0) / 30)
        sign = self.SIGNS[sign_idx]
        degree = planet_data.get('longitude', 0) % 30
        
        # Generate comprehensive interpretations
        themes = self._get_period_themes(planet, house)
        focus = self._get_life_focus(planet, house)
        activities = self._get_favorable_activities(planet, house)
        avoid = self._get_things_to_avoid(planet)
        
        # Determine months covered
        months = self._get_months_covered(start, end, year)
        
        # Assess strength
        strength = self._assess_period_strength(planet_data, annual_chart)
        outlook = self._generate_period_outlook(planet, strength, house)
        
        return MuddaDashaPeriod(
            planet=planet,
            start_date=start.isoformat(),
            end_date=end.isoformat(),
            duration_days=duration,
            planet_house=house,
            planet_sign=sign,
            planet_degree=degree,
            key_themes=themes,
            life_focus=focus,
            favorable_activities=activities,
            things_to_avoid=avoid,
            months_covered=months,
            period_strength=strength,
            overall_outlook=outlook
        )
    
    def _get_period_themes(self, planet: str, house: int) -> List[str]:
        """Get key themes for planet's Mudda period."""
        planet_themes = {
            'Sun': ['Authority', 'Leadership', 'Government', 'Health vitality', 'Father'],
            'Moon': ['Emotions', 'Mother', 'Public life', 'Mind', 'Fluctuations'],
            'Mars': ['Energy', 'Property', 'Siblings', 'Courage', 'Action'],
            'Mercury': ['Business', 'Communication', 'Learning', 'Friends', 'Intellect'],
            'Jupiter': ['Wisdom', 'Children', 'Fortune', 'Spirituality', 'Growth'],
            'Venus': ['Relationships', 'Arts', 'Luxury', 'Marriage', 'Beauty'],
            'Saturn': ['Discipline', 'Service', 'Delays', 'Longevity', 'Karma']
        }
        
        house_themes = {
            1: 'Self and identity', 2: 'Wealth and resources', 3: 'Communication and courage',
            4: 'Home and emotions', 5: 'Creativity and children', 6: 'Health and service',
            7: 'Partnerships', 8: 'Transformation', 9: 'Fortune and wisdom',
            10: 'Career and status', 11: 'Gains and aspirations', 12: 'Spirituality and losses'
        }
        
        themes = planet_themes.get(planet, ['Planetary influence'])[:3]
        themes.append(f'Focus on {house_themes.get(house, "life matters")}')
        
        return themes
    
    def _get_life_focus(self, planet: str, house: int) -> List[str]:
        """Get life areas to focus on during period."""
        focus_areas = {
            'Sun': ['Career advancement', 'Authority figures', 'Health vitality', 'Father matters'],
            'Moon': ['Emotional wellbeing', 'Family matters', 'Public image', 'Mother'],
            'Mars': ['Physical activity', 'Property matters', 'Initiative', 'Siblings'],
            'Mercury': ['Communication projects', 'Business deals', 'Learning', 'Friends'],
            'Jupiter': ['Spiritual growth', 'Education', 'Children', 'Fortune'],
            'Venus': ['Relationships', 'Arts and creativity', 'Finances', 'Beauty'],
            'Saturn': ['Long-term planning', 'Discipline', 'Responsibilities', 'Service']
        }
        
        return focus_areas.get(planet, ['General life matters'])[:3]
    
    def _get_favorable_activities(self, planet: str, house: int) -> List[str]:
        """Get favorable activities for period."""
        activities = {
            'Sun': ['Leadership roles', 'Government dealings', 'Health initiatives', 'Father-related matters'],
            'Moon': ['Family time', 'Public activities', 'Emotional processing', 'Travel'],
            'Mars': ['Physical training', 'Property transactions', 'Competitive activities', 'Bold initiatives'],
            'Mercury': ['Business negotiations', 'Learning new skills', 'Communication projects', 'Networking'],
            'Jupiter': ['Educational pursuits', 'Spiritual practices', 'Financial planning', 'Teaching'],
            'Venus': ['Relationship building', 'Artistic projects', 'Social events', 'Beauty treatments'],
            'Saturn': ['Long-term planning', 'Disciplined practice', 'Service activities', 'Completing tasks']
        }
        
        return activities.get(planet, ['General activities'])[:4]
    
    def _get_things_to_avoid(self, planet: str) -> List[str]:
        """Get things to avoid during period."""
        avoid = {
            'Sun': ['Ego conflicts', 'Authority clashes', 'Overworking', 'Neglecting health'],
            'Moon': ['Emotional decisions', 'Mood swings', 'Water hazards', 'Family conflicts'],
            'Mars': ['Accidents', 'Conflicts', 'Rash actions', 'Over-exertion'],
            'Mercury': ['Hasty contracts', 'Miscommunication', 'Scams', 'Mental stress'],
            'Jupiter': ['Overindulgence', 'Overconfidence', 'Legal issues', 'Over-expansion'],
            'Venus': ['Overspending', 'Relationship drama', 'Laziness', 'Excessive pleasure'],
            'Saturn': ['Depression', 'Pessimism', 'Ignoring duties', 'Excessive delays']
        }
        
        return avoid.get(planet, ['Negative activities'])[:3]
    
    def _get_months_covered(self, start: date, end: date, year: int) -> List[str]:
        """Get calendar months covered by period."""
        months = []
        current = start
        
        while current <= end:
            month_name = current.strftime('%B %Y')
            if month_name not in months:
                months.append(month_name)
            # Move to next month
            if current.month == 12:
                current = date(current.year + 1, 1, 1)
            else:
                current = date(current.year, current.month + 1, 1)
        
        return months
    
    def _assess_period_strength(self, planet_data: Dict, annual_chart: Dict) -> str:
        """Assess period strength based on planet dignity."""
        if not planet_data:
            return "Moderate"
        
        # Simplified strength assessment
        # In full implementation, check exaltation, debilitation, own sign, etc.
        dignity = planet_data.get('dignity', 'Natural')
        
        if dignity in ['Exalted', 'Own Sign', 'Moolatrikona']:
            return "Strong"
        elif dignity in ['Debilitated', 'Enemy Sign']:
            return "Weak"
        else:
            return "Moderate"
    
    def _generate_period_outlook(self, planet: str, strength: str, house: int) -> str:
        """Generate overall outlook for period."""
        outlook_templates = {
            'Sun': {
                'Strong': "Excellent period for leadership and recognition. Authority figures favor you.",
                'Moderate': "Steady progress in career and authority matters. Moderate effort yields results.",
                'Weak': "Challenges with authority. Focus on health and avoid ego conflicts."
            },
            'Moon': {
                'Strong': "Emotionally fulfilling period. Family and public matters prosper.",
                'Moderate': "Balanced emotional state. Some fluctuations in mind and mood.",
                'Weak': "Emotional challenges. Practice mindfulness and avoid major decisions."
            },
            'Mars': {
                'Strong': "High energy and courage. Good for action-oriented projects.",
                'Moderate': "Moderate energy levels. Channel aggression constructively.",
                'Weak': "Low energy or conflicts. Avoid confrontations and risky activities."
            },
            'Mercury': {
                'Strong': "Highly favorable for business and communication. Intellect sharp.",
                'Moderate': "Good for learning and networking. Some communication delays.",
                'Weak': "Communication issues. Double-check contracts and avoid speculation."
            },
            'Jupiter': {
                'Strong': "Blessed period with wisdom and fortune. Spiritual growth.",
                'Moderate': "General growth and learning. Moderate gains expected.",
                'Weak': "Limited expansion. Focus on existing projects rather than new ventures."
            },
            'Venus': {
                'Strong': "Excellent for relationships and creativity. Harmony and beauty.",
                'Moderate': "Pleasant period for arts and relationships. Balance expenses.",
                'Weak': "Relationship challenges or financial strain. Practice moderation."
            },
            'Saturn': {
                'Strong': "Disciplined progress. Hard work yields concrete results.",
                'Moderate': "Steady but slow progress. Patience and persistence needed.",
                'Weak': "Delays and obstacles. Focus on duties and avoid new commitments."
            }
        }
        
        return outlook_templates.get(planet, {}).get(
            strength,
            f"{planet} period with {strength.lower()} energy."
        )
    
    def _find_most_favorable_period(self, periods: List[MuddaDashaPeriod]) -> str:
        """Find most favorable period."""
        strong_periods = [p for p in periods if p.period_strength == "Strong"]
        
        if strong_periods:
            # Prefer benefics
            benefics = ['Jupiter', 'Venus', 'Mercury']
            for period in strong_periods:
                if period.planet in benefics:
                    return f"{period.planet} period ({period.start_date} to {period.end_date})"
            return f"{strong_periods[0].planet} period ({strong_periods[0].start_date} to {strong_periods[0].end_date})"
        
        # Fallback to first moderate
        moderate = [p for p in periods if p.period_strength == "Moderate"]
        if moderate:
            return f"{moderate[0].planet} period ({moderate[0].start_date} to {moderate[0].end_date})"
        
        return f"{periods[0].planet} period (first period)"
    
    def _find_most_challenging_period(self, periods: List[MuddaDashaPeriod]) -> str:
        """Find most challenging period."""
        weak_periods = [p for p in periods if p.period_strength == "Weak"]
        
        if weak_periods:
            # Malefics are more challenging when weak
            malefics = ['Sun', 'Mars', 'Saturn', 'Rahu', 'Ketu']
            for period in weak_periods:
                if period.planet in malefics:
                    return f"{period.planet} period ({period.start_date} to {period.end_date})"
            return f"{weak_periods[0].planet} period ({weak_periods[0].start_date} to {weak_periods[0].end_date})"
        
        return "No particularly challenging periods"
    
    # ========== ENHANCEMENT 4: MONTHLY PREDICTIONS ==========
    
    def generate_monthly_predictions(
        self,
        year: int,
        mudda_periods: List[MuddaDashaPeriod],
        sahams: SahamCollection,
        yogas: TajikaYogaCollection
    ) -> MonthlyPredictions:
        """
        Generate comprehensive month-by-month predictions.
        
        Synthesizes:
        - Mudda Dasha periods
        - Saham influences
        - Tajik Yoga effects
        
        Returns complete monthly highlights for all 12 months.
        """
        logger.info(f"Generating monthly predictions for {year}...")
        
        months = {}
        month_names = [
            'January', 'February', 'March', 'April', 'May', 'June',
            'July', 'August', 'September', 'October', 'November', 'December'
        ]
        
        # Generate prediction for each month
        for month_num, month_name in enumerate(month_names, 1):
            full_month_name = f"{month_name} {year}"
            
            highlight = self._generate_month_highlight(
                month_name,
                month_num,
                year,
                mudda_periods,
                sahams,
                yogas
            )
            
            months[month_name.lower()] = highlight
        
        # Identify best and challenging months
        best = self._identify_best_months(months)
        challenging = self._identify_challenging_months(months)
        
        # Extract key dates
        key_dates = self._extract_key_dates(mudda_periods, year)
        
        logger.info(f"Monthly predictions generated. Best months: {len(best)}, Challenging: {len(challenging)}")
        
        return MonthlyPredictions(
            year=year,
            months=months,
            best_months=best,
            challenging_months=challenging,
            key_dates=key_dates
        )
    
    def _generate_month_highlight(
        self,
        month_name: str,
        month_num: int,
        year: int,
        mudda_periods: List[MuddaDashaPeriod],
        sahams: SahamCollection,
        yogas: TajikaYogaCollection
    ) -> MonthlyHighlight:
        """Generate highlight for one month."""
        
        # Find which Mudda period covers this month
        target_month = f"{month_name} {year}"
        ruling_period = None
        
        for period in mudda_periods:
            if target_month in period.months_covered:
                ruling_period = period
                break
        
        if not ruling_period:
            ruling_period = mudda_periods[0]  # Fallback
        
        # Extract themes
        primary_theme = ruling_period.key_themes[0] if ruling_period.key_themes else "General progress"
        focus_areas = ruling_period.life_focus[:3]
        
        # Activities and cautions
        activities = ruling_period.favorable_activities[:4]
        cautions = ruling_period.things_to_avoid[:3]
        
        # Check which Sahams are active this month
        active_sahams = self._get_active_sahams_for_month(
            month_num,
            sahams,
            ruling_period
        )
        
        # Check active yogas
        active_yogas = self._get_active_yogas_for_month(
            month_num,
            yogas,
            ruling_period
        )
        
        # Generate outlook
        outlook = self._generate_month_outlook(
            ruling_period,
            active_sahams,
            active_yogas
        )
        
        # Assess success probability
        success_prob = self._assess_month_success(
            ruling_period,
            active_sahams,
            active_yogas
        )
        
        return MonthlyHighlight(
            month=target_month,
            month_number=month_num,
            mudda_planet=ruling_period.planet,
            mudda_start=ruling_period.start_date,
            mudda_end=ruling_period.end_date,
            primary_theme=primary_theme,
            key_focus_areas=focus_areas,
            favorable_activities=activities,
            caution_areas=cautions,
            active_sahams=active_sahams,
            active_yogas=active_yogas,
            overall_outlook=outlook,
            success_probability=success_prob
        )
    
    def _get_active_sahams_for_month(
        self,
        month_num: int,
        sahams: SahamCollection,
        period: MuddaDashaPeriod
    ) -> List[Dict]:
        """Get Sahams influencing this month."""
        active = []
        
        # Check if any Saham is in same house as Mudda planet or is favorable
        planet_house = period.planet_house
        
        all_sahams = [
            ('punya', sahams.punya_saham),
            ('mrityu', sahams.mrityu_saham),
            ('vidya', sahams.vidya_saham),
            ('vivaha', sahams.vivaha_saham),
            ('rajya', sahams.rajya_saham)
        ]
        
        for saham_name, saham in all_sahams:
            if saham.house == planet_house or (saham.favorable and saham.strength in ['Strong', 'Moderate']):
                active.append({
                    'name': saham.name,
                    'influence': saham.meaning,
                    'strength': saham.strength
                })
        
        return active[:2]  # Top 2
    
    def _get_active_yogas_for_month(
        self,
        month_num: int,
        yogas: TajikaYogaCollection,
        period: MuddaDashaPeriod
    ) -> List[str]:
        """Get Yogas active this month."""
        active = []
        
        # Collect all yogas
        all_yogas = (
            yogas.ishraf_yogas +
            yogas.itthasala_yogas +
            yogas.ikabala_yogas +
            yogas.yamaya_yogas
        )
        
        # Check if yoga involves Mudda planet
        for yoga in all_yogas:
            if period.planet in yoga.planets_involved:
                active.append(yoga.name)
        
        return active[:2]  # Top 2
    
    def _generate_month_outlook(
        self,
        period: MuddaDashaPeriod,
        sahams: List[Dict],
        yogas: List[str]
    ) -> str:
        """Generate overall outlook for month."""
        base = period.overall_outlook
        
        # Add Saham influence
        if sahams:
            saham_names = [s['name'] for s in sahams]
            saham_boost = f"Enhanced by {', '.join(saham_names)}. "
            base = saham_boost + base
        
        # Add Yoga influence
        if yogas:
            yoga_boost = f"{yogas[0]} is active, strengthening results. "
            base = yoga_boost + base
        
        return base
    
    def _assess_month_success(
        self,
        period: MuddaDashaPeriod,
        sahams: List[Dict],
        yogas: List[str]
    ) -> str:
        """Assess success probability for month."""
        score = 0
        
        # Period strength
        if period.period_strength == "Strong":
            score += 3
        elif period.period_strength == "Moderate":
            score += 2
        else:
            score += 1
        
        # Saham boost
        strong_sahams = [s for s in sahams if s.get('strength') == 'Strong']
        score += len(strong_sahams)
        
        # Yoga boost
        score += len(yogas)
        
        # Assess
        if score >= 5:
            return "High"
        elif score >= 3:
            return "Medium"
        else:
            return "Low"
    
    def _identify_best_months(self, months: Dict[str, MonthlyHighlight]) -> List[str]:
        """Identify best months of the year."""
        best = []
        
        for month_name, highlight in months.items():
            if highlight.success_probability == "High":
                best.append(highlight.month)
        
        return best[:3]  # Top 3
    
    def _identify_challenging_months(self, months: Dict[str, MonthlyHighlight]) -> List[str]:
        """Identify challenging months."""
        challenging = []
        
        for month_name, highlight in months.items():
            if highlight.success_probability == "Low":
                challenging.append(highlight.month)
        
        return challenging[:3]  # Top 3
    
    def _extract_key_dates(
        self,
        mudda_periods: List[MuddaDashaPeriod],
        year: int
    ) -> List[Dict]:
        """Extract important dates from year."""
        key_dates = []
        
        # Mudda period starts
        for period in mudda_periods:
            key_dates.append({
                'date': period.start_date,
                'event': f'{period.planet} Mudda period begins',
                'significance': period.key_themes[0] if period.key_themes else 'Period transition',
                'type': 'mudda_start'
            })
        
        return key_dates
