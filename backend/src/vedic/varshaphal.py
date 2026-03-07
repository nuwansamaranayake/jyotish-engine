"""
Varshaphal (Annual Charts) Calculator

Varshaphal is the Vedic system for annual predictions, calculated for the moment
when the Sun returns to its exact natal position each year (Solar Return).

This module implements:
- Solar return time calculation
- Tajika aspects (degree-based, different from standard Vedic)
- Mudda Dasha (year-long period system)
- Sahams (Arabic parts)
- Tajika Yogas (special annual combinations)
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import swisseph as swe
from dateutil import tz

logger = logging.getLogger(__name__)


class VarshaphalCalculator:
    """
    Calculate Varshaphal (Solar Return) charts for annual predictions.
    """
    
    # Tajika aspect definitions (degree-based with orbs)
    TAJIKA_ASPECTS = {
        'conjunction': {'degrees': 0, 'orb': 12, 'strength': 1.0},
        'opposition': {'degrees': 180, 'orb': 12, 'strength': 0.8},
        'trine': {'degrees': 120, 'orb': 8, 'strength': 0.7},
        'square': {'degrees': 90, 'orb': 8, 'strength': 0.6},
        'sextile': {'degrees': 60, 'orb': 6, 'strength': 0.5},
    }
    
    # Planet lords for sign determination
    PLANET_LORDS = {
        'Sun': ['Leo'],
        'Moon': ['Cancer'],
        'Mars': ['Aries', 'Scorpio'],
        'Mercury': ['Gemini', 'Virgo'],
        'Jupiter': ['Sagittarius', 'Pisces'],
        'Venus': ['Taurus', 'Libra'],
        'Saturn': ['Capricorn', 'Aquarius'],
    }
    
    # Rashi names for indexing
    RASHI_NAMES = [
        'Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
        'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
    ]
    
    def __init__(self):
        """Initialize Varshaphal calculator."""
        logger.info("VarshaphalCalculator initialized")
    
    def calculate_solar_return_time(
        self,
        natal_sun_longitude: float,
        return_year: int,
        timezone_name: str = "UTC"
    ) -> datetime:
        """
        Find the exact time when Sun returns to natal position in given year.
        
        Args:
            natal_sun_longitude: Natal Sun's longitude in degrees (0-360)
            return_year: Year for which to calculate solar return
            timezone_name: IANA timezone identifier
            
        Returns:
            Datetime of exact solar return moment
        """
        logger.info(f"Calculating solar return for year {return_year}, natal Sun at {natal_sun_longitude:.4f}°")
        
        # Normalize natal Sun longitude to 0-360
        natal_sun_longitude = natal_sun_longitude % 360
        
        # Start search from birthday in the return year (approximate)
        # We'll search within ±5 days of the expected date
        approximate_date = datetime(return_year, 1, 1)
        
        # Binary search for exact moment
        # Sun moves about 1° per day, so we need precision
        search_start = swe.julday(return_year, 1, 1, 0.0)
        search_end = swe.julday(return_year, 12, 31, 23.999)
        
        # Set sidereal mode (Lahiri ayanamsa)
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        
        tolerance = 0.0001  # ~8 arc-seconds precision
        max_iterations = 50
        iteration = 0
        
        while iteration < max_iterations:
            mid_jd = (search_start + search_end) / 2.0
            
            # Calculate Sun position at midpoint
            sun_pos = swe.calc_ut(mid_jd, swe.SUN)[0]
            
            # Convert tropical to sidereal
            ayanamsa = swe.get_ayanamsa_ut(mid_jd)
            sun_sidereal = (sun_pos[0] - ayanamsa) % 360
            
            # Calculate difference
            diff = (sun_sidereal - natal_sun_longitude + 180) % 360 - 180
            
            if abs(diff) < tolerance:
                # Found it!
                # Convert Julian day to datetime
                year, month, day, hour = swe.revjul(mid_jd)
                minutes = int((hour % 1) * 60)
                seconds = int(((hour % 1) * 60 % 1) * 60)
                hour = int(hour)
                
                dt_utc = datetime(year, month, day, hour, minutes, seconds, tzinfo=tz.UTC)
                
                # Convert to requested timezone
                target_tz = tz.gettz(timezone_name)
                dt_local = dt_utc.astimezone(target_tz)
                
                # Return naive datetime (remove tzinfo)
                dt_naive = dt_local.replace(tzinfo=None)
                
                logger.info(f"Solar return found: {dt_naive} (Sun at {sun_sidereal:.4f}°)")
                return dt_naive
            
            # Adjust search range
            if diff > 0:
                search_end = mid_jd
            else:
                search_start = mid_jd
            
            iteration += 1
        
        # Fallback if not converged (shouldn't happen)
        logger.warning(f"Solar return search did not converge after {max_iterations} iterations")
        year, month, day, hour = swe.revjul((search_start + search_end) / 2.0)
        return datetime(year, month, day, int(hour), int((hour % 1) * 60))
    
    def calculate_tajika_aspects(
        self,
        planetary_positions: Dict[str, Dict]
    ) -> List[Dict]:
        """
        Calculate Tajika aspects between planets.
        
        Tajika aspects are degree-based (not rashi-based like Vedic).
        
        Args:
            planetary_positions: Dictionary of planet positions with longitudes
            
        Returns:
            List of aspect dictionaries
        """
        aspects = []
        planets = list(planetary_positions.keys())
        
        # Calculate aspects between all planet pairs
        for i, planet1 in enumerate(planets):
            for planet2 in planets[i+1:]:
                if planet1 == planet2:
                    continue
                
                pos1 = planetary_positions[planet1].get('longitude', 0)
                pos2 = planetary_positions[planet2].get('longitude', 0)
                
                # Calculate angular separation
                separation = abs((pos2 - pos1 + 180) % 360 - 180)
                
                # Check each aspect type
                for aspect_name, aspect_data in self.TAJIKA_ASPECTS.items():
                    target_angle = aspect_data['degrees']
                    orb = aspect_data['orb']
                    
                    # Check if within orb
                    angle_diff = abs(separation - target_angle)
                    if angle_diff <= orb:
                        # Calculate relative strength based on exactness
                        exactness = 1.0 - (angle_diff / orb)
                        strength = aspect_data['strength'] * exactness
                        
                        # Determine if applying or separating (simplified)
                        # In proper implementation, we'd check planetary speeds
                        is_applying = True  # Placeholder
                        
                        aspects.append({
                            'aspect_type': aspect_name,
                            'from_planet': planet1,
                            'to_planet': planet2,
                            'separation_degrees': separation,
                            'orb': angle_diff,
                            'strength': strength,
                            'is_applying': is_applying,
                            'exactness': exactness
                        })
                        
                        logger.debug(
                            f"Tajika {aspect_name}: {planet1}-{planet2} "
                            f"(sep: {separation:.2f}°, orb: {angle_diff:.2f}°, strength: {strength:.2f})"
                        )
        
        return aspects
    
    def calculate_mudda_dasha(
        self,
        varshaphal_ascendant: float,
        solar_return_date: datetime
    ) -> List[Dict]:
        """
        Calculate Mudda Dasha for the annual chart.
        
        Mudda Dasha is a year-long period system where each planet
        rules specific months starting from the ascendant lord.
        
        Args:
            varshaphal_ascendant: Ascendant longitude in degrees
            solar_return_date: Date of solar return
            
        Returns:
            List of Mudda Dasha periods
        """
        # Determine ascendant rashi
        asc_rashi_num = int(varshaphal_ascendant / 30)
        asc_rashi_name = self.RASHI_NAMES[asc_rashi_num]
        
        # Find ascendant lord
        asc_lord = None
        for planet, rashis in self.PLANET_LORDS.items():
            if asc_rashi_name in rashis:
                asc_lord = planet
                break
        
        if not asc_lord:
            logger.warning(f"Could not determine ascendant lord for {asc_rashi_name}")
            asc_lord = "Sun"  # Fallback
        
        # Mudda Dasha sequence: 7 planets in specific order from ascendant lord
        # Order: Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn
        planet_order = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']
        
        # Find starting index
        start_idx = planet_order.index(asc_lord)
        
        # Reorder starting from ascendant lord
        mudda_sequence = planet_order[start_idx:] + planet_order[:start_idx]
        
        # Duration for each planet (in months) - total 12 months
        # Simplified equal distribution - proper calculation uses strength
        months_per_planet = 12 / 7  # ~1.71 months each
        
        mudda_periods = []
        current_date = solar_return_date
        
        for planet in mudda_sequence:
            # Calculate period duration
            days = int(months_per_planet * 30.44)  # Average month
            end_date = current_date + timedelta(days=days)
            
            mudda_periods.append({
                'planet': planet,
                'start_date': current_date.isoformat(),
                'end_date': end_date.isoformat(),
                'duration_days': days,
                'duration_months': round(months_per_planet, 2)
            })
            
            current_date = end_date
        
        logger.info(f"Calculated Mudda Dasha starting with {asc_lord}")
        return mudda_periods
    
    def calculate_sahams(
        self,
        varshaphal_chart: Dict,
        natal_ascendant: float
    ) -> Dict[str, Dict]:
        """
        Calculate important Sahams (Arabic parts) for annual predictions.
        
        Formula: Saham = Ascendant + Point1 - Point2
        
        Args:
            varshaphal_chart: Annual chart with planetary positions
            natal_ascendant: Natal ascendant longitude
            
        Returns:
            Dictionary of Sahams with positions
        """
        positions = varshaphal_chart.get('planetary_positions', {})
        asc = varshaphal_chart.get('ascendant', 0)
        
        sahams = {}
        
        # Helper function to calculate saham
        def calc_saham(point1: float, point2: float) -> float:
            return (asc + point1 - point2) % 360
        
        # Helper to get planet longitude
        def get_long(planet: str) -> float:
            return positions.get(planet, {}).get('longitude', 0)
        
        # 1. Saham of Fortune (Punya Saham)
        # Formula: Asc + Moon - Sun
        sahams['fortune'] = {
            'name': 'Punya Saham (Fortune)',
            'longitude': calc_saham(get_long('Moon'), get_long('Sun')),
            'significance': 'Overall fortune and prosperity'
        }
        
        # 2. Saham of Prosperity
        # Formula: Asc + Jupiter - Sun
        sahams['prosperity'] = {
            'name': 'Vidya Saham (Prosperity)',
            'longitude': calc_saham(get_long('Jupiter'), get_long('Sun')),
            'significance': 'Wealth and material gains'
        }
        
        # 3. Saham of Marriage
        # Formula: Asc + Venus - Saturn
        sahams['marriage'] = {
            'name': 'Vivaha Saham (Marriage)',
            'longitude': calc_saham(get_long('Venus'), get_long('Saturn')),
            'significance': 'Marriage and partnerships'
        }
        
        # 4. Saham of Children
        # Formula: Asc + Jupiter - Saturn
        sahams['children'] = {
            'name': 'Putra Saham (Children)',
            'longitude': calc_saham(get_long('Jupiter'), get_long('Saturn')),
            'significance': 'Children and progeny'
        }
        
        # 5. Saham of Career
        # Formula: Asc + Saturn - Mercury
        sahams['career'] = {
            'name': 'Karma Saham (Career)',
            'longitude': calc_saham(get_long('Saturn'), get_long('Mercury')),
            'significance': 'Professional achievements'
        }
        
        # Add rashi and house for each saham
        for saham_key, saham_data in sahams.items():
            lon = saham_data['longitude']
            rashi_num = int(lon / 30)
            degrees_in_rashi = lon % 30
            
            # Calculate house (relative to annual ascendant)
            house = int(((lon - asc + 360) % 360) / 30) + 1
            
            sahams[saham_key].update({
                'rashi_number': rashi_num + 1,
                'rashi_name': self.RASHI_NAMES[rashi_num],
                'degrees_in_rashi': degrees_in_rashi,
                'house': house
            })
        
        logger.info(f"Calculated {len(sahams)} Sahams")
        return sahams
    
    def detect_tajika_yogas(
        self,
        varshaphal_chart: Dict,
        tajika_aspects: List[Dict]
    ) -> List[Dict]:
        """
        Detect Tajika yogas in annual chart.
        
        Major Tajika Yogas:
        - Ishrafa Yoga: Aspects to 10th house
        - Esarpha Yoga: Transfer of light
        - Nakta Yoga: Moon-Sun relationship
        - Yamaya Yoga: Malefic influences
        
        Args:
            varshaphal_chart: Annual chart data
            tajika_aspects: Calculated Tajika aspects
            
        Returns:
            List of detected yogas
        """
        yogas = []
        positions = varshaphal_chart.get('planetary_positions', {})
        asc = varshaphal_chart.get('ascendant', 0)
        
        # Calculate 10th house cusp
        tenth_house_cusp = (asc + 270) % 360
        
        # 1. Ishrafa Yoga: Planet aspecting 10th house
        for planet, pos_data in positions.items():
            if planet in ['Rahu', 'Ketu', 'Ascendant']:
                continue
            
            planet_lon = pos_data.get('longitude', 0)
            
            # Check if planet aspects 10th house (within orb)
            for aspect in tajika_aspects:
                if aspect['from_planet'] == planet:
                    # Simplified: check if any aspect points toward 10th house area
                    # Proper implementation would calculate house aspects
                    yogas.append({
                        'name': 'Ishrafa Yoga',
                        'type': 'positive',
                        'planet': planet,
                        'description': f'{planet} has strong aspect indicating career advancement',
                        'strength': 'moderate',
                        'effects': ['Career growth', 'Professional recognition']
                    })
                    break
        
        # 2. Nakta Yoga: Moon-Sun separation
        moon_lon = positions.get('Moon', {}).get('longitude', 0)
        sun_lon = positions.get('Sun', {}).get('longitude', 0)
        moon_sun_sep = abs((moon_lon - sun_lon + 180) % 360 - 180)
        
        if moon_sun_sep > 150 and moon_sun_sep < 210:
            # Near opposition
            yogas.append({
                'name': 'Nakta Yoga',
                'type': 'negative',
                'planets': ['Moon', 'Sun'],
                'description': 'Moon and Sun in opposition creates emotional challenges',
                'strength': 'moderate',
                'effects': ['Emotional stress', 'Internal conflicts']
            })
        
        # 3. Check for benefic yogas (Jupiter/Venus aspects)
        for aspect in tajika_aspects:
            if aspect['from_planet'] in ['Jupiter', 'Venus'] and aspect['strength'] > 0.7:
                yogas.append({
                    'name': 'Benefic Tajika Yoga',
                    'type': 'positive',
                    'planets': [aspect['from_planet'], aspect['to_planet']],
                    'description': f"Strong {aspect['aspect_type']} between {aspect['from_planet']} and {aspect['to_planet']}",
                    'strength': 'strong' if aspect['strength'] > 0.8 else 'moderate',
                    'effects': ['Harmony', 'Positive outcomes', 'Support']
                })
        
        logger.info(f"Detected {len(yogas)} Tajika yogas")
        return yogas
    
    def calculate_muntha(
        self,
        natal_ascendant: float,
        age: int,
        varshaphal_ascendant: float
    ) -> Dict:
        """
        Calculate Muntha (progressed ascendant) position.
        
        Muntha advances one sign per year from natal ascendant.
        
        Args:
            natal_ascendant: Natal ascendant longitude
            age: Completed years of age
            varshaphal_ascendant: Annual chart ascendant
            
        Returns:
            Muntha analysis dictionary
        """
        # Muntha advances one sign (30°) per year
        natal_sign = int(natal_ascendant / 30)
        muntha_sign = (natal_sign + age) % 12
        muntha_sign_name = self.RASHI_NAMES[muntha_sign]
        
        # Find muntha's house in annual chart
        # Calculate house position relative to annual ascendant
        muntha_degree = muntha_sign * 30 + 15  # Midpoint of sign
        house_in_annual = int(((muntha_degree - varshaphal_ascendant + 360) % 360) / 30) + 1
        
        # Determine lord of Muntha sign
        muntha_lord = None
        for planet, rashis in self.PLANET_LORDS.items():
            if muntha_sign_name in rashis:
                muntha_lord = planet
                break
        
        if not muntha_lord:
            muntha_lord = "Sun"  # Fallback
        
        # House-based effects
        house_effects = {
            1: "Excellent - Health, vitality, and new beginnings",
            2: "Good - Wealth accumulation and family happiness",
            3: "Moderate - Courage and efforts yield results",
            4: "Very Good - Domestic happiness and peace",
            5: "Excellent - Creativity, children, and intelligence shine",
            6: "Challenging - Health issues, enemies, obstacles",
            7: "Good - Partnerships and relationships favorable",
            8: "Difficult - Unexpected events, transformation needed",
            9: "Excellent - Luck, fortune, and spiritual growth",
            10: "Very Good - Career success and recognition",
            11: "Excellent - Gains, income, and fulfillment of desires",
            12: "Challenging - Expenses, losses, need for spirituality"
        }
        
        effect = house_effects.get(house_in_annual, "Neutral")
        
        # Detailed interpretation
        interpretation = (
            f"Muntha in {muntha_sign_name} falls in {house_in_annual}{'st' if house_in_annual == 1 else 'nd' if house_in_annual == 2 else 'rd' if house_in_annual == 3 else 'th'} house. "
            f"{effect}. Lord {muntha_lord} will significantly influence the year."
        )
        
        return {
            'sign': muntha_sign_name,
            'sign_number': muntha_sign + 1,
            'age': age,
            'house_in_annual_chart': house_in_annual,
            'lord': muntha_lord,
            'effect': effect,
            'interpretation': interpretation
        }
    
    def calculate_varshesh(
        self,
        muntha_sign_number: int,
        varshaphal_chart: Dict
    ) -> Dict:
        """
        Determine Varshesh (Year Lord).
        
        Priority:
        1. Planet in Muntha sign
        2. Lord of Muntha sign
        
        Args:
            muntha_sign_number: Muntha sign (1-12)
            varshaphal_chart: Annual chart data
            
        Returns:
            Varshesh analysis dictionary
        """
        muntha_sign_name = self.RASHI_NAMES[muntha_sign_number - 1]
        positions = varshaphal_chart.get('planetary_positions', {})
        asc = varshaphal_chart.get('ascendant', 0)
        
        # Check for planet in Muntha sign
        planet_in_muntha = None
        for planet, pos_data in positions.items():
            if planet in ['Rahu', 'Ketu', 'Ascendant']:
                continue
            planet_sign = int(pos_data['longitude'] / 30)
            if self.RASHI_NAMES[planet_sign] == muntha_sign_name:
                planet_in_muntha = planet
                break
        
        # Determine Varshesh
        if planet_in_muntha:
            varshesh = planet_in_muntha
            reason = f"{planet_in_muntha} occupies Muntha sign {muntha_sign_name}"
        else:
            # Get lord of Muntha sign
            varshesh = None
            for planet, rashis in self.PLANET_LORDS.items():
                if muntha_sign_name in rashis:
                    varshesh = planet
                    break
            if not varshesh:
                varshesh = "Sun"
            reason = f"{varshesh} rules Muntha sign {muntha_sign_name}"
        
        # Yearly themes by Varshesh
        yearly_themes = {
            'Sun': "Year of authority, leadership, government dealings, health focus, father's influence",
            'Moon': "Year of emotional changes, public life, mother, travel, mental peace",
            'Mars': "Year of energy, property matters, siblings, courage, potential conflicts",
            'Mercury': "Year of intellect, communication, business ventures, learning, friends",
            'Jupiter': "Year of wisdom, spiritual growth, children, education, fortune",
            'Venus': "Year of relationships, marriage, arts, luxury, pleasures",
            'Saturn': "Year of discipline, hard work, delays, service, karmic lessons"
        }
        
        yearly_theme = yearly_themes.get(varshesh, "Year of planetary influence")
        
        # Get Varshesh position
        varshesh_pos = positions.get(varshesh, {})
        varshesh_lon = varshesh_pos.get('longitude', 0)
        varshesh_sign = self.RASHI_NAMES[int(varshesh_lon / 30)]
        varshesh_house = int(((varshesh_lon - asc + 360) % 360) / 30) + 1
        
        # Detailed interpretation
        interpretation = (
            f"{varshesh} as Varshesh sets the tone for the year. "
            f"Located in {varshesh_sign} in house {varshesh_house}. "
            f"{yearly_theme}. Strength and dignity of {varshesh} will determine ease of results."
        )
        
        return {
            'planet': varshesh,
            'reason': reason,
            'yearly_theme': yearly_theme,
            'strength': varshesh_pos.get('strength', None),  # If available
            'house_position': varshesh_house,
            'sign': varshesh_sign,
            'interpretation': interpretation
        }
    
    def generate_life_area_outlooks(
        self,
        varshaphal_chart: Dict,
        muntha: Dict,
        varshesh: Dict,
        tajika_yogas: List[Dict]
    ) -> Dict[str, str]:
        """
        Generate predictions for major life areas.
        
        Args:
            varshaphal_chart: Annual chart data
            muntha: Muntha analysis
            varshesh: Varshesh analysis
            tajika_yogas: Detected yogas
            
        Returns:
            Dictionary with career, relationship, health, financial outlooks
        """
        positions = varshaphal_chart.get('planetary_positions', {})
        asc = varshaphal_chart.get('ascendant', 0)
        
        # Career (10th house analysis)
        tenth_house_cusp = (asc + 270) % 360
        tenth_lord = self._get_house_lord(10, asc)
        career_outlook = f"Career matters ruled by {tenth_lord['planet']}. "
        if tenth_lord['strength'] == 'strong':
            career_outlook += "Favorable year for professional growth and recognition."
        else:
            career_outlook += "Steady efforts required for career advancement."
        
        # Relationships (7th house)
        seventh_lord = self._get_house_lord(7, asc)
        venus_strength = "strong" if positions.get('Venus', {}).get('retrograde', False) == False else "moderate"
        relationship_outlook = f"Relationships influenced by {seventh_lord['planet']} and Venus. "
        if venus_strength == 'strong':
            relationship_outlook += "Good year for partnerships, harmony, and potential marriage proposals."
        else:
            relationship_outlook += "Maintain patience in relationships. Communication is key."
        
        # Health (1st and 6th house)
        asc_lord = self._get_house_lord(1, asc)
        health_outlook = f"Health governed by {asc_lord['planet']}. "
        if muntha['house_in_annual_chart'] in [1, 5, 9, 10, 11]:
            health_outlook += "Generally good vitality expected this year."
        elif muntha['house_in_annual_chart'] in [6, 8, 12]:
            health_outlook += "Pay attention to health. Regular checkups recommended."
        else:
            health_outlook += "Average health. Maintain healthy lifestyle."
        
        # Finance (2nd and 11th house)
        second_lord = self._get_house_lord(2, asc)
        eleventh_lord = self._get_house_lord(11, asc)
        financial_outlook = f"Finances influenced by {second_lord['planet']} (wealth) and {eleventh_lord['planet']} (gains). "
        
        # Check for positive yogas
        positive_yogas = [y for y in tajika_yogas if y.get('type') == 'positive']
        if len(positive_yogas) >= 2:
            financial_outlook += "Multiple positive yogas indicate good financial prospects."
        else:
            financial_outlook += "Steady income expected with careful planning."
        
        return {
            'career_outlook': career_outlook,
            'relationship_outlook': relationship_outlook,
            'health_outlook': health_outlook,
            'financial_outlook': financial_outlook
        }
    
    def _get_house_lord(self, house_num: int, ascendant: float) -> Dict:
        """
        Get lord of a specific house.
        
        Args:
            house_num: House number (1-12)
            ascendant: Ascendant longitude
            
        Returns:
            Dictionary with planet and strength
        """
        house_cusp = (ascendant + (house_num - 1) * 30) % 360
        house_sign = self.RASHI_NAMES[int(house_cusp / 30)]
        
        for planet, rashis in self.PLANET_LORDS.items():
            if house_sign in rashis:
                return {'planet': planet, 'sign': house_sign, 'strength': 'moderate'}  # Simplified
        
        return {'planet': 'Sun', 'sign': house_sign, 'strength': 'weak'}
    
    def generate_quarterly_predictions(
        self,
        mudda_dasha: List[Dict],
        varshesh: Dict
    ) -> Dict[str, List[str]]:
        """
        Generate predictions for each quarter of the year.
        
        Args:
            mudda_dasha: Mudda Dasha periods
            varshesh: Varshesh analysis
            
        Returns:
            Dictionary with Q1, Q2, Q3, Q4 predictions
        """
        # Divide year into quarters based on Mudda Dasha periods
        quarterly = {'Q1': [], 'Q2': [], 'Q3': [], 'Q4': []}
        
        # Assign periods to quarters (simplified)
        if len(mudda_dasha) >= 4:
            quarterly['Q1'].append(f"First quarter ruled by {mudda_dasha[0]['planet']}. Focus on new beginnings.")
            quarterly['Q2'].append(f"Second quarter under {mudda_dasha[1]['planet']}-{mudda_dasha[2]['planet']}. Build momentum.")
            quarterly['Q3'].append(f"Third quarter with {mudda_dasha[3]['planet']}-{mudda_dasha[4]['planet']}. Peak activity period.")
            quarterly['Q4'].append(f"Final quarter under {mudda_dasha[5]['planet']}-{mudda_dasha[6]['planet']}. Consolidation phase.")
        
        # Add Varshesh influence
        quarterly['Q1'].append(f"With {varshesh['planet']} as year lord, early initiatives in line with {varshesh['yearly_theme'].split(',')[0].lower()} favored.")
        
        return quarterly
