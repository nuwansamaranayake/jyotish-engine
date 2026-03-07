"""
Natal Comparison Service

Enterprise-grade service for analyzing transits through natal houses.
Combines natal chart calculation, current transits, Vedic aspects,
and house-by-house interpretation.

Architecture:
- Single Responsibility: Transit-to-natal comparison only
- Dependency Injection: Accepts calculators as parameters
- Comprehensive logging and error handling
- Type-safe with Pydantic models
"""

import logging
from datetime import datetime
from typing import List, Dict, Tuple, Optional
import swisseph as swe

from ..vedic.aspects_vedic import VedicAspectCalculator
from ..vedic.transits import TransitCalculator
from ..core.chart import Chart
from ..models.transit_extended import (
    NatalComparisonRequest,
    NatalComparisonResponse,
    HouseTransitDetail,
    TransitPositionInHouse,
    VedicAspect,
    PlanetEnum
)


logger = logging.getLogger(__name__)


class NatalComparisonService:
    """
    Service for comparing current transits to natal chart.
    
    Provides comprehensive analysis including:
    - Vedic aspects from transiting to natal planets
    - House-by-house transit analysis
    - Activity level per house
    - Opportunities and challenges
    - Practical recommendations
    """
    
    # House themes and significations (Vedic)
    HOUSE_THEMES = {
        1: {
            "themes": ["Self", "Personality", "Physical body", "Appearance", "Initiative"],
            "keywords": ["identity", "vitality", "beginning", "approach to life"],
            "nature": "self-oriented"
        },
        2: {
            "themes": ["Wealth", "Family", "Speech", "Food", "Values", "Accumulated resources"],
            "keywords": ["money", "possessions", "voice", "nutrition"],
            "nature": "resource-oriented"
        },
        3: {
            "themes": ["Siblings", "Courage", "Communication", "Short travels", "Skills", "Efforts"],
            "keywords": ["siblings", "bravery", "writing", "neighbors"],
            "nature": "effort-oriented"
        },
        4: {
            "themes": ["Mother", "Home", "Property", "Emotions", "Comforts", "Education"],
            "keywords": ["home", "mother", "heart", "vehicles", "land"],
            "nature": "emotional-security"
        },
        5: {
            "themes": ["Children", "Creativity", "Intelligence", "Romance", "Speculation", "Past merit"],
            "keywords": ["children", "romance", "creativity", "investments"],
            "nature": "creative-intelligence"
        },
        6: {
            "themes": ["Enemies", "Disease", "Debt", "Service", "Competition", "Daily work"],
            "keywords": ["health", "enemies", "service", "obstacles"],
            "nature": "challenge-oriented"
        },
        7: {
            "themes": ["Partnership", "Marriage", "Business", "Others", "Public dealings"],
            "keywords": ["spouse", "partnerships", "contracts", "public"],
            "nature": "relationship-oriented"
        },
        8: {
            "themes": ["Longevity", "Transformation", "Hidden wealth", "Occult", "Research"],
            "keywords": ["transformation", "secrets", "inheritance", "mysticism"],
            "nature": "transformative"
        },
        9: {
            "themes": ["Fortune", "Father", "Dharma", "Higher learning", "Long travels", "Spirituality"],
            "keywords": ["luck", "father", "guru", "pilgrimage", "philosophy"],
            "nature": "wisdom-oriented"
        },
        10: {
            "themes": ["Career", "Status", "Authority", "Public image", "Profession", "Achievement"],
            "keywords": ["career", "reputation", "government", "boss"],
            "nature": "achievement-oriented"
        },
        11: {
            "themes": ["Gains", "Friends", "Goals", "Income", "Elder siblings", "Networks"],
            "keywords": ["gains", "friends", "aspirations", "profits"],
            "nature": "gain-oriented"
        },
        12: {
            "themes": ["Loss", "Liberation", "Foreign lands", "Spirituality", "Expenses", "Isolation"],
            "keywords": ["expenses", "loss", "moksha", "foreign", "seclusion"],
            "nature": "transcendence"
        }
    }
    
    # Sign lords (Vedic rulership)
    SIGN_LORDS = {
        "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury",
        "Cancer": "Moon", "Leo": "Sun", "Virgo": "Mercury",
        "Libra": "Venus", "Scorpio": "Mars", "Sagittarius": "Jupiter",
        "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
    }
    
    # Vedic signs
    SIGNS = [
        "Aries", "Taurus", "Gemini", "Cancer",
        "Leo", "Virgo", "Libra", "Scorpio",
        "Sagittarius", "Capricorn", "Aquarius", "Pisces"
    ]
    
    def __init__(
        self,
        aspect_calculator: Optional[VedicAspectCalculator] = None,
        transit_calculator: Optional[TransitCalculator] = None
    ):
        """
        Initialize service with optional dependency injection.
        
        Args:
            aspect_calculator: Vedic aspect calculator instance
            transit_calculator: Transit calculator instance
        """
        self.aspect_calculator = aspect_calculator or VedicAspectCalculator()
        self.transit_calculator = transit_calculator
        
        logger.info("NatalComparisonService initialized")
    
    def compare_transits_to_natal(
        self,
        request: NatalComparisonRequest
    ) -> NatalComparisonResponse:
        """
        Perform comprehensive natal-transit comparison.
        
        Args:
            request: Natal comparison request with birth data
        
        Returns:
            Complete natal comparison analysis
        
        Raises:
            ValueError: If data is invalid
            RuntimeError: If calculation fails
        """
        logger.info(
            f"Comparing transits to natal for {request.birth_date} {request.birth_time}"
        )
        
        try:
            # 1. Calculate natal chart
            natal_chart_data = self._calculate_natal_chart(request)
            
            # 2. Calculate current transits
            transit_date = request.transit_date or datetime.now().strftime("%Y-%m-%d")
            transit_positions = self._calculate_transit_positions(transit_date, request.ayanamsa)
            
            # 3. Calculate Vedic aspects (transit to natal)
            aspects = self._calculate_vedic_aspects(
                transit_positions,
                natal_chart_data['planets'],
                request.orb_tolerance or 8.0
            )
            
            # 4. Analyze house transits
            house_transits = []
            if request.include_house_analysis:
                house_transits = self._analyze_house_transits(
                    transit_positions,
                    natal_chart_data['houses']
                )
            
            # 5. Identify most active houses
            most_active = self._identify_active_houses(house_transits)
            
            # 6. Find strongest aspects
            strongest_aspects = self._get_strongest_aspects(aspects, limit=5)
            
            # 7. Generate overall assessment
            overall = self._generate_overall_assessment(
                house_transits, aspects, transit_positions
            )
            
            response = NatalComparisonResponse(
                analysis_date=transit_date,
                birth_info={
                    "date": request.birth_date,
                    "time": request.birth_time,
                    "location": f"({request.birth_lat}, {request.birth_lon})"
                },
                transit_positions=[],  # Simplified for now
                aspects_to_natal=[],    # Would convert VedicAspect to TransitToNatalAspect
                house_transits=house_transits,
                vedic_aspects=aspects,  # Include raw Vedic aspects
                most_active_houses=most_active,
                strongest_aspects=[],   # Would convert aspects
                overall_assessment=overall
            )
            
            logger.info(
                f"Natal comparison complete: {len(aspects)} aspects, "
                f"{len(house_transits)} houses analyzed"
            )
            
            return response
        
        except Exception as e:
            logger.error(f"Error in natal comparison: {e}", exc_info=True)
            raise RuntimeError(f"Natal comparison failed: {str(e)}")
    
    def _calculate_natal_chart(self, request: NatalComparisonRequest) -> Dict:
        """Calculate natal chart using existing Chart class."""
        birth_datetime = datetime.strptime(
            f"{request.birth_date} {request.birth_time}",
            "%Y-%m-%d %H:%M"
        )
        
        # Map ayanamsa name
        ayanamsa_map = {
            "lahiri": "LAHIRI",
            "kp": "KRISHNAMURTI",
            "raman": "RAMAN",
            "krishnamurti": "KRISHNAMURTI"
        }
        ayanamsa_type = ayanamsa_map.get(request.ayanamsa.lower(), "LAHIRI")
        
        chart = Chart(
            birth_datetime=birth_datetime,
            latitude=request.birth_lat,
            longitude=request.birth_lon,
            timezone="UTC",
            location_name="",
            ayanamsa_type=ayanamsa_type,
            house_system="W"  # Whole Sign houses (Vedic standard)
        )
        
        chart_data = chart.calculate()
        
        return {
            'planets': chart_data['planetary_positions'],
            'houses': chart_data['houses']['cusps']
        }
    
    def _calculate_transit_positions(
        self,
        date_str: str,
        ayanamsa: str
    ) -> Dict[str, Dict[str, float]]:
        """
        Calculate current transit positions.
        
        Returns:
            Dict mapping planet names to {longitude, speed, is_retrograde}
        """
        date = datetime.strptime(date_str, "%Y-%m-%d")
        jd = swe.julday(date.year, date.month, date.day, 12.0)
        
        # Set ayanamsa
        ayanamsa_map = {
            "lahiri": swe.SIDM_LAHIRI,
            "kp": swe.SIDM_KRISHNAMURTI,
            "raman": swe.SIDM_RAMAN,
            "krishnamurti": swe.SIDM_KRISHNAMURTI
        }
        sidm = ayanamsa_map.get(ayanamsa.lower(), swe.SIDM_LAHIRI)
        swe.set_sid_mode(sidm)
        
        planet_ids = {
            "Sun": swe.SUN,
            "Moon": swe.MOON,
            "Mars": swe.MARS,
            "Mercury": swe.MERCURY,
            "Jupiter": swe.JUPITER,
            "Venus": swe.VENUS,
            "Saturn": swe.SATURN,
            "Rahu": swe.MEAN_NODE,
        }
        
        positions = {}
        
        for planet, planet_id in planet_ids.items():
            try:
                result = swe.calc_ut(jd, planet_id, swe.FLG_SIDEREAL | swe.FLG_SPEED)
                longitude = result[0][0]
                speed = result[0][3]
                
                positions[planet] = {
                    'longitude': longitude,
                    'speed': speed,
                    'is_retrograde': speed < 0
                }
            
            except Exception as e:
                logger.warning(f"Error calculating {planet}: {e}")
        
        # Add Ketu (180° from Rahu)
        if "Rahu" in positions:
            rahu_lon = positions["Rahu"]['longitude']
            positions["Ketu"] = {
                'longitude': (rahu_lon + 180) % 360,
                'speed': -positions["Rahu"]['speed'],
                'is_retrograde': True
            }
        
        logger.debug(f"Calculated {len(positions)} transit positions")
        return positions
    
    def _calculate_vedic_aspects(
        self,
        transit_positions: Dict,
        natal_positions: Dict,
        orb_tolerance: float
    ) -> List[VedicAspect]:
        """Calculate Vedic aspects from transiting to natal planets."""
        # Valid planets that can aspect (excludes Ascendant, Midheaven, etc.)
        VALID_PLANETS = {"Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"}
        
        # Combine for aspect calculation
        all_planets = {}
        
        # Add transit planets with prefix (all transit planets are valid)
        for planet, data in transit_positions.items():
            all_planets[f"T_{planet}"] = data
        
        # Add natal planets with prefix - FILTER OUT NON-PLANETS
        for planet, data in natal_positions.items():
            # Skip non-planet points like Ascendant, MC, etc.
            if planet not in VALID_PLANETS:
                continue
            
            if isinstance(data, dict) and 'longitude' in data:
                all_planets[f"N_{planet}"] = {
                    'longitude': data['longitude'],
                    'speed': 0,  # Natal planets don't move
                    'is_retrograde': False
                }
        
        # Calculate all aspects
        calculator = VedicAspectCalculator(orb_tolerance=orb_tolerance)
        all_aspects = calculator.calculate_aspects(all_planets, include_applying=True)
        
        # Filter to only transit-to-natal aspects
        transit_to_natal = [
            aspect for aspect in all_aspects
            if aspect.aspecting_planet.value.startswith("T_") and
               aspect.aspected_planet.value.startswith("N_")
        ]
        
        logger.debug(f"Found {len(transit_to_natal)} transit-to-natal aspects")
        return transit_to_natal
    
    def _analyze_house_transits(
        self,
        transit_positions: Dict,
        house_cusps: List[float]
    ) -> List[HouseTransitDetail]:
        """
        Analyze which transiting planets are in which natal houses.
        
        Args:
            transit_positions: Current transit positions
            house_cusps: Natal house cusps (12 values)
        
        Returns:
            List of house transit details
        """
        house_transits = []
        
        for house_num in range(1, 13):
            cusp = house_cusps[house_num - 1]
            next_cusp = house_cusps[house_num % 12]
            
            # Get sign of house cusp
            sign_index = int(cusp / 30)
            house_sign = self.SIGNS[sign_index]
            house_lord = self.SIGN_LORDS[house_sign]
            
            # Find planets in this house
            planets_in_house = []
            
            for planet, data in transit_positions.items():
                lon = data['longitude']
                
                # Check if planet is in this house
                if self._is_in_house(lon, cusp, next_cusp):
                    degrees_from_cusp = (lon - cusp) % 360
                    if degrees_from_cusp > 180:
                        degrees_from_cusp = degrees_from_cusp - 360
                    
                    # Remove any prefix (T_ or N_) from planet name
                    clean_planet = planet.replace("T_", "").replace("N_", "")
                    
                    planet_in_house = TransitPositionInHouse(
                        planet=PlanetEnum(clean_planet),
                        longitude=lon,
                        house_number=house_num,
                        house_sign=house_sign,
                        degrees_from_cusp=abs(degrees_from_cusp),
                        is_near_cusp=abs(degrees_from_cusp) < 3.0,
                        house_lord=house_lord
                    )
                    planets_in_house.append(planet_in_house)
            
            # Get house themes
            themes_data = self.HOUSE_THEMES[house_num]
            
            # Generate interpretation
            current_focus, opportunities, challenges, recommendations = \
                self._interpret_house_transit(house_num, planets_in_house, themes_data)
            
            # Determine activity level
            activity_level = "high" if len(planets_in_house) >= 2 else \
                            "medium" if len(planets_in_house) == 1 else "low"
            
            house_detail = HouseTransitDetail(
                house_number=house_num,
                house_sign=house_sign,
                house_lord=house_lord,
                cusp_longitude=cusp,
                transiting_planets=planets_in_house,
                house_themes=themes_data['themes'],
                current_focus=current_focus,
                opportunities=opportunities,
                challenges=challenges,
                recommendations=recommendations,
                planet_count=len(planets_in_house),
                activity_level=activity_level
            )
            
            house_transits.append(house_detail)
        
        return house_transits
    
    def _is_in_house(self, longitude: float, cusp: float, next_cusp: float) -> bool:
        """Check if a longitude is within a house."""
        # Handle wrap-around at 360°
        if next_cusp < cusp:
            next_cusp += 360
        if longitude < cusp:
            longitude += 360
        
        return cusp <= longitude < next_cusp
    
    def _interpret_house_transit(
        self,
        house_num: int,
        planets: List[TransitPositionInHouse],
        themes: Dict
    ) -> Tuple[str, List[str], List[str], List[str]]:
        """Generate interpretation for house transit."""
        if not planets:
            return (
                f"Relatively quiet period for {themes['nature']} matters",
                ["Time for planning and preparation"],
                ["May feel lack of activity in this area"],
                ["Use this time to reflect and strategize"]
            )
        
        planet_names = [p.planet.value for p in planets]
        planet_str = ", ".join(planet_names)
        
        current_focus = f"Active focus on {themes['nature']} through {planet_str}"
        
        # Generate opportunities and challenges based on planets
        opportunities = [
            f"{planet.planet.value} brings opportunities in {', '.join(themes['themes'][:2])}"
            for planet in planets[:2]
        ]
        
        challenges = [
            f"Manage {planet.planet.value} energy in {themes['nature']} matters carefully"
            for planet in planets[:2]
        ]
        
        recommendations = [
            f"Utilize {planet.planet.value} transit for growth in {themes['keywords'][0]}"
            for planet in planets[:2]
        ]
        
        return current_focus, opportunities, challenges, recommendations
    
    def _identify_active_houses(self, house_transits: List[HouseTransitDetail]) -> List[int]:
        """Identify houses with highest activity."""
        active = [(h.house_number, h.planet_count) for h in house_transits if h.planet_count > 0]
        active.sort(key=lambda x: x[1], reverse=True)
        return [h[0] for h in active[:5]]
    
    def _get_strongest_aspects(
        self,
        aspects: List[VedicAspect],
        limit: int = 5
    ) -> List[VedicAspect]:
        """Get strongest aspects by strength score."""
        sorted_aspects = sorted(aspects, key=lambda a: a.strength, reverse=True)
        return sorted_aspects[:limit]
    
    def _generate_overall_assessment(
        self,
        house_transits: List[HouseTransitDetail],
        aspects: List[VedicAspect],
        transit_positions: Dict
    ) -> Dict[str, str]:
        """Generate overall energy assessment."""
        total_planets = sum(h.planet_count for h in house_transits)
        high_activity_houses = sum(1 for h in house_transits if h.activity_level == "high")
        
        benefic_aspects = sum(1 for a in aspects if a.nature.value == "benefic")
        malefic_aspects = sum(1 for a in aspects if a.nature.value == "malefic")
        
        if benefic_aspects > malefic_aspects:
            energy = "Predominantly supportive and harmonious"
        elif malefic_aspects > benefic_aspects:
            energy = "Challenging but transformative"
        else:
            energy = "Balanced mix of supportive and challenging influences"
        
        return {
            "energy_level": "High" if total_planets > 6 else "Moderate" if total_planets > 3 else "Low",
            "overall_energy": energy,
            "recommendation": f"Focus on {high_activity_houses} most active houses for best results"
        }
