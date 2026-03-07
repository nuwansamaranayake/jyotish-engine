"""
KP Service - Orchestrator for KP Astrology

This service integrates all KP modules to provide complete
Krishnamurti Paddhati analysis including:
- Sub-lord calculations
- Placidus house system
- 7-rule significator analysis
- Event predictions
"""

import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime

from ..vedic.kp.kp_calculator import KPSubLordCalculator, KPSubLordInfo
from ..vedic.kp.kp_houses import KPHouseCalculator, KPHouseInfo
from ..vedic.kp.kp_significations import (
    KPSignificatorEngine,
    KPSignificatorInfo,
    SIGN_LORDS
)
from ..vedic.kp.kp_config import NakshatraInfo, NAKSHATRAS

from ..models.kp_models import (
    KPAnalysis,
    KPHouseSystem,
    KPHouseCusp,
    KPSubLordPosition,
    KPNakshatraInfo,
    StarLordBalance,
    KPPlanetPosition,
    KPSignificatorAnalysis,
    KPHouseSignificators,
    KPSignificatorRules,
    KPEventHouses,
    KPEventPromise,
    KPDashaPrediction,
)

logger = logging.getLogger(__name__)


# Sign names mapping
SIGN_NAMES = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
]


class KPService:
    """
    Service class for KP Astrology analysis.
    
    This service orchestrates all KP calculations and provides
    a clean API for generating complete KP analysis.
    """
    
    @staticmethod
    def generate_kp_analysis(
        julian_day: float,
        latitude: float,
        longitude: float,
        planet_positions: Dict[str, float],
        ayanamsa: str = "KRISHNAMURTI",
        include_significators: bool = True,
        include_event_analysis: bool = True,
        include_comparison: bool = False,
        current_dasha_planet: Optional[str] = None
    ) -> KPAnalysis:
        """
        Generate complete KP analysis for a chart.
        
        Args:
            julian_day: Julian day number
            latitude: Geographic latitude
            longitude: Geographic longitude
            planet_positions: Dictionary of planet longitudes
            ayanamsa: Ayanamsa to use (KRISHNAMURTI, LAHIRI, etc.)
            include_significators: Include 7-rule analysis
            include_event_analysis: Include event predictions
            include_comparison: Compare with Whole Sign houses
            current_dasha_planet: Current dasha planet for analysis
            
        Returns:
            KPAnalysis model with complete analysis
        """
        logger.info("Starting KP analysis generation")
        
        try:
            # Step 1: Calculate KP houses (Placidus)
            kp_houses = KPHouseCalculator.calculate_kp_houses(
                julian_day, latitude, longitude, ayanamsa
            )
            
            # Step 2: Get ascendant info
            asc_longitude, asc_info = KPHouseCalculator.get_ascendant_info(
                julian_day, latitude, longitude, ayanamsa
            )
            
            # Step 3: Convert to Pydantic models
            house_system = KPService._build_house_system_model(
                kp_houses, asc_info, ayanamsa
            )
            
            # Step 4: Process planet positions with KP analysis
            kp_planet_positions = {}
            significator_analysis = None
            
            if include_significators:
                # Calculate significators
                all_significators = KPSignificatorEngine.calculate_all_house_significators(
                    kp_houses, planet_positions, include_aspects=False
                )
                
                # Build significator analysis model
                significator_analysis = KPService._build_significator_analysis(
                    all_significators
                )
                
                # Add planet positions with significator info
                for planet_name, planet_long in planet_positions.items():
                    kp_planet_positions[planet_name] = KPService._build_planet_position(
                        planet_name, planet_long, kp_houses, all_significators
                    )
            else:
                # Add planet positions without significator info
                for planet_name, planet_long in planet_positions.items():
                    kp_planet_positions[planet_name] = KPService._build_planet_position(
                        planet_name, planet_long, kp_houses, None
                    )
            
            # Step 5: Event houses
            event_houses = KPEventHouses()
            
            # Step 6: Current dasha analysis (if requested)
            dasha_analysis = None
            if current_dasha_planet and include_event_analysis and significator_analysis:
                dasha_analysis = KPService._analyze_dasha_planet(
                    current_dasha_planet,
                    significator_analysis.houses,
                    event_houses
                )
            
            # Step 7: House system comparison (if requested)
            comparison = None
            if include_comparison:
                comparison = KPHouseCalculator.compare_house_systems(
                    julian_day, latitude, longitude, ayanamsa
                )
            
            # Build final analysis
            analysis = KPAnalysis(
                enabled=True,
                house_system=house_system,
                planet_positions=kp_planet_positions,
                significators=significator_analysis if include_significators else KPService._empty_significator_analysis(),
                event_houses=event_houses,
                current_dasha_analysis=dasha_analysis,
                comparison_with_vedic=comparison,
                metadata={
                    "system": "Krishnamurti Paddhati",
                    "version": "1.0",
                    "sub_divisions": 249,
                    "house_system": "Placidus",
                    "ayanamsa": ayanamsa,
                    "calculation_timestamp": datetime.utcnow().isoformat()
                }
            )
            
            logger.info("KP analysis generation completed successfully")
            return analysis
            
        except Exception as e:
            logger.error(f"Error generating KP analysis: {e}")
            raise
    
    @staticmethod
    def _build_house_system_model(
        kp_houses: Dict[int, KPHouseInfo],
        asc_info: KPSubLordInfo,
        ayanamsa: str
    ) -> KPHouseSystem:
        """Build KPHouseSystem Pydantic model from calculation results."""
        cusps = {}
        
        for house_num, house_info in kp_houses.items():
            cusps[house_num] = KPHouseCusp(
                house_number=house_info.house_number,
                cusp_longitude=house_info.cusp_longitude,
                sign=house_info.sign,
                sign_name=SIGN_NAMES[house_info.sign],
                degree_in_sign=house_info.degree_in_sign,
                star_lord=house_info.star_lord,
                sub_lord=house_info.sub_lord,
                sub_sub_lord=house_info.sub_sub_lord,
                nakshatra=KPService._convert_nakshatra_info(house_info.nakshatra),
                kp_number=house_info.kp_number
            )
        
        # Get MC from first house info (stored during calculation)
        mc = kp_houses[10].cusp_longitude  # 10th house cusp is MC
        
        return KPHouseSystem(
            cusps=cusps,
            ascendant=KPService._convert_sub_lord_info(asc_info),
            mc=mc,
            house_system="Placidus",
            ayanamsa=ayanamsa
        )
    
    @staticmethod
    def _convert_sub_lord_info(info: KPSubLordInfo) -> KPSubLordPosition:
        """Convert KPSubLordInfo to Pydantic model."""
        return KPSubLordPosition(
            longitude=info.longitude,
            sign=info.sign,
            sign_name=SIGN_NAMES[info.sign],
            degree_in_sign=info.degree_in_sign,
            nakshatra=KPService._convert_nakshatra_info(info.nakshatra),
            star_lord=info.star_lord,
            sub_lord=info.sub_lord,
            sub_sub_lord=info.sub_sub_lord,
            star_lord_balance=StarLordBalance(**info.star_lord_balance),
            kp_number=info.kp_number
        )
    
    @staticmethod
    def _convert_nakshatra_info(info: NakshatraInfo) -> KPNakshatraInfo:
        """Convert NakshatraInfo to Pydantic model."""
        return KPNakshatraInfo(
            index=info.index,
            name=info.name,
            lord=info.lord,
            pada=info.pada,
            longitude=info.longitude
        )
    
    @staticmethod
    def _build_planet_position(
        planet_name: str,
        planet_longitude: float,
        kp_houses: Dict[int, KPHouseInfo],
        all_significators: Optional[Dict[int, KPSignificatorInfo]] = None
    ) -> KPPlanetPosition:
        """Build KPPlanetPosition model for a planet."""
        # Get KP sub-lord info
        kp_info = KPSubLordCalculator.get_sub_lord(planet_longitude)
        
        # Find which house the planet is in
        house = KPHouseCalculator.find_planet_house(planet_longitude, kp_houses)
        
        # Get significators if available
        significations = []
        strong_significations = []
        
        if all_significators:
            significations = KPSignificatorEngine.get_planet_significations(
                planet_name, all_significators
            )
            strong_significations = KPSignificatorEngine.get_strong_planet_significations(
                planet_name, all_significators
            )
        
        return KPPlanetPosition(
            planet=planet_name,
            kp_position=KPService._convert_sub_lord_info(kp_info),
            house=house,
            significations=significations,
            strong_significations=strong_significations
        )
    
    @staticmethod
    def _build_significator_analysis(
        all_significators: Dict[int, KPSignificatorInfo]
    ) -> KPSignificatorAnalysis:
        """Build KPSignificatorAnalysis Pydantic model."""
        houses = {}
        planet_significations = {}
        planet_strong_significations = {}
        
        # Process each house
        for house_num, sig_info in all_significators.items():
            houses[house_num] = KPHouseSignificators(
                house_number=sig_info.house_number,
                cusp_sub_lord=sig_info.cusp_sub_lord,
                rules_breakdown=KPSignificatorRules(
                    rule1_planets=sig_info.rule1_planets,
                    rule2_planets=sig_info.rule2_planets,
                    rule3_planets=sig_info.rule3_planets,
                    rule4_planets=sig_info.rule4_planets,
                    rule5_planets=sig_info.rule5_planets,
                    rule6_planets=sig_info.rule6_planets,
                    rule7_planets=sig_info.rule7_planets
                ),
                all_significators=sig_info.all_significators,
                strong_significators=sig_info.strong_significators
            )
        
        # Build planet significations mapping
        planet_names = set()
        for sig_info in all_significators.values():
            planet_names.update(sig_info.all_significators)
        
        for planet in planet_names:
            planet_significations[planet] = KPSignificatorEngine.get_planet_significations(
                planet, all_significators
            )
            planet_strong_significations[planet] = (
                KPSignificatorEngine.get_strong_planet_significations(
                    planet, all_significators
                )
            )
        
        return KPSignificatorAnalysis(
            houses=houses,
            planet_significations=planet_significations,
            planet_strong_significations=planet_strong_significations
        )
    
    @staticmethod
    def _empty_significator_analysis() -> KPSignificatorAnalysis:
        """Create empty significator analysis."""
        return KPSignificatorAnalysis(
            houses={},
            planet_significations={},
            planet_strong_significations={}
        )
    
    @staticmethod
    def _analyze_dasha_planet(
        dasha_planet: str,
        house_significators: Dict[int, KPHouseSignificators],
        event_houses: KPEventHouses
    ) -> KPDashaPrediction:
        """Analyze current dasha planet for event promises."""
        event_promises = []
        favorable = []
        possible = []
        unlikely = []
        
        # Convert to format expected by engine
        sig_info_dict = {}
        for house_num, sig in house_significators.items():
            # Create a simple object with needed attributes
            class SigInfo:
                def __init__(self, all_sigs, strong_sigs):
                    self.all_significators = all_sigs
                    self.strong_significators = strong_sigs
            
            sig_info_dict[house_num] = SigInfo(
                sig.all_significators,
                sig.strong_significators
            )
        
        # Analyze each event type
        event_types = {
            'marriage': event_houses.marriage,
            'career': event_houses.career,
            'education': event_houses.education,
            'wealth': event_houses.wealth,
            'children': event_houses.children,
            'travel': event_houses.travel,
            'health': event_houses.health,
            'spirituality': event_houses.spirituality
        }
        
        for event_type, houses in event_types.items():
            analysis = KPSignificatorEngine.analyze_event_promise(
                houses, sig_info_dict, dasha_planet
            )
            
            promise = KPEventPromise(
                planet=dasha_planet,
                event_type=event_type,
                event_houses=analysis['event_houses'],
                signified_houses=analysis['signified_houses'],
                strong_signified_houses=analysis['strong_signified_houses'],
                promises_event=analysis['promises_event'],
                promises_strongly=analysis['promises_strongly'],
                signification_percentage=analysis['signification_percentage'],
                strong_signification_percentage=analysis['strong_signification_percentage'],
                reasoning=analysis['reasoning']
            )
            
            event_promises.append(promise)
            
            if analysis['promises_strongly']:
                favorable.append(event_type)
            elif analysis['promises_event']:
                possible.append(event_type)
            else:
                unlikely.append(event_type)
        
        return KPDashaPrediction(
            dasha_planet=dasha_planet,
            bhukti_planet=None,
            period_start=None,
            period_end=None,
            event_promises=event_promises,
            favorable_events=favorable,
            possible_events=possible,
            unlikely_events=unlikely
        )
    
    @staticmethod
    def query_sub_lord(longitude: float) -> KPSubLordPosition:
        """
        Query sub-lord information for a specific longitude.
        
        Args:
            longitude: Longitude in degrees (0-360)
            
        Returns:
            KPSubLordPosition with complete sub-lord details
        """
        info = KPSubLordCalculator.get_sub_lord(longitude)
        return KPService._convert_sub_lord_info(info)
    
    @staticmethod
    def analyze_event_for_planet(
        planet: str,
        event_type: str,
        significator_analysis: KPSignificatorAnalysis,
        event_houses: KPEventHouses
    ) -> KPEventPromise:
        """
        Analyze if a planet promises a specific event.
        
        Args:
            planet: Planet name
            event_type: Type of event
            significator_analysis: Complete significator analysis
            event_houses: Event house definitions
            
        Returns:
            KPEventPromise with analysis
        """
        # Get event houses for the event type
        houses = getattr(event_houses, event_type, [])
        
        # Convert to format expected by engine
        sig_info_dict = {}
        for house_num, sig in significator_analysis.houses.items():
            class SigInfo:
                def __init__(self, all_sigs, strong_sigs):
                    self.all_significators = all_sigs
                    self.strong_significators = strong_sigs
            
            sig_info_dict[house_num] = SigInfo(
                sig.all_significators,
                sig.strong_significators
            )
        
        analysis = KPSignificatorEngine.analyze_event_promise(
            houses, sig_info_dict, planet
        )
        
        return KPEventPromise(
            planet=planet,
            event_type=event_type,
            event_houses=analysis['event_houses'],
            signified_houses=analysis['signified_houses'],
            strong_signified_houses=analysis['strong_signified_houses'],
            promises_event=analysis['promises_event'],
            promises_strongly=analysis['promises_strongly'],
            signification_percentage=analysis['signification_percentage'],
            strong_signification_percentage=analysis['strong_signification_percentage'],
            reasoning=analysis['reasoning']
        )
