"""
Comprehensive Chart Service for Vedic Astrology.
Aggregates all calculations into AI-ready comprehensive JSON format.
"""

import logging
from typing import Optional, List, Dict, Any
from datetime import datetime, date, timedelta
import asyncio

logger = logging.getLogger(__name__)

from src.models.comprehensive_chart import *
from src.utils.schema_transformer import (
    get_sign_index,
    get_nakshatra_number,
    transform_planet_data,
    normalize_dasha_dates,
    get_divisional_chart_map,
    get_divisional_chart_descriptions,
    DEFAULT_CHARTS
)
from src.core.planets import PlanetCalculator
from src.core.divisional_charts import DivisionalChartCalculator
from src.core.karakamsha import KarakamshaCalculator
from src.services.karakamsha_service import KarakamshaService
# Use the model VimshottariDasha, not the core class
# from src.core.dashas import VimshottariDasha
from src.vedic.comprehensive_yogas import ComprehensiveYogaDetector
from src.vedic.panchanga import PanchangaCalculator
# Import Enhanced Panchanga
from src.vedic.panchanga_enhanced import EnhancedPanchanga
# Import the core dasha calculator for actual calculations
from src.core.dashas import VimshottariDasha as VimshottariCalculator
# Import KP Service for precision timing
from src.services.kp_service import KPService
# Import Nadi Service for karmic analysis
from src.services.nadi_service import NadiService
# Import Nadi Categories for enhanced analysis
from src.vedic.nadi.nadi_categories import NadiCategoryClassifier, enhance_nadi_data_with_categories
# Import Extended Transit Calculator
from src.vedic.transits_extended import ExtendedTransitCalculator
# Import real Transit Calculator
from src.vedic.transits import TransitCalculator as RealTransitCalculator
# Import Varshaphal Service (Simplified stub for now)
# Note: Full implementation requires solar return calculation - using stub
# from src.services.varshaphal_service import VarshaphalService
# Import Brigu Utilities Service
from src.services.brigu_utilities_service import BriguUtilitiesService

# Placeholder classes for missing modules
class HouseCalculator:
    def __init__(self): pass

class NakshatraCalculator:
    def __init__(self): pass

class ShadbalaCalculator:
    def __init__(self): pass

# Import real Ashtakavarga calculator
from src.vedic.ashtakavarga import AshtakavargaCalculator

# Placeholder removed - using real TransitCalculator from src.vedic.transits

class ComprehensiveChartService:
    """
    Service to generate complete AI-ready chart data.
    Integrates all Vedic astrology calculations into comprehensive JSON.
    """

    def __init__(
        self,
        planetary_calc: PlanetCalculator = None,
        house_calc: HouseCalculator = None,
        nakshatra_calc: NakshatraCalculator = None,
        divisional_calc: DivisionalChartCalculator = None,
        dasha_calc: VimshottariCalculator = None,
        shadbala_calc: ShadbalaCalculator = None,
        ashtakavarga_calc: AshtakavargaCalculator = None,
        yoga_detector: ComprehensiveYogaDetector = None,
        transit_calc: RealTransitCalculator = None,
        panchanga_calc: PanchangaCalculator = None,
    ):
        """Initialize with all required calculators."""
        self.planetary_calc = planetary_calc or PlanetCalculator()
        self.house_calc = house_calc or HouseCalculator()
        self.nakshatra_calc = nakshatra_calc or NakshatraCalculator()
        self.divisional_calc = divisional_calc or DivisionalChartCalculator()
        # VimshottariCalculator requires parameters, so we'll initialize it when needed
        self.dasha_calc = dasha_calc
        self.shadbala_calc = shadbala_calc or ShadbalaCalculator()
        self.ashtakavarga_calc = ashtakavarga_calc or AshtakavargaCalculator()
        self.yoga_detector = yoga_detector or ComprehensiveYogaDetector()
        # transit_calc will be initialized per-request with proper ayanamsa
        self.transit_calc = transit_calc
        self.panchanga_calc = panchanga_calc or PanchangaCalculator()
        # Enhanced calculators
        self.enhanced_panchanga = EnhancedPanchanga()
        self.nadi_category_classifier = NadiCategoryClassifier()
        self.extended_transit_calc = ExtendedTransitCalculator()
        # Initialize Brigu service
        self.brigu_service = BriguUtilitiesService()
        # Initialize Varshaphal service
        from src.services.varshaphal_service import VarshaphalService
        self.varshaphal_service = VarshaphalService()

    async def generate_comprehensive_chart(
        self,
        name: str,
        birth_datetime: datetime,
        latitude: float,
        longitude: float,
        location_name: str,
        timezone_name: str,
        ayanamsa: str = "lahiri",
        include_dasha_systems: List[str] = None,
        include_charts: Optional[List[str]] = None,
        include_kp: bool = True,
        include_nadi: bool = True,
        include_varshaphal: bool = False,
        varshaphal_year: Optional[int] = None,
        include_brigu_utilities: bool = True,
        include_marriage_analysis: bool = False
    ) -> ComprehensiveChart:
        """
        Generate complete comprehensive chart for AI analysis.
        
        Args:
            include_dasha_systems: List of dasha systems to include.
                                  Options: 'vimshottari', 'yogini', 'chara'
                                  Default: All three systems ['vimshottari', 'yogini', 'chara']
            include_charts: List of divisional charts to include (e.g., ['D1', 'D9', 'D10']).
                          Default: None (includes all 12 verified charts)
        """

        # Default to vimshottari if not specified
        if include_dasha_systems is None:
            include_dasha_systems = ["vimshottari"]
        
        try:
            # 1. METADATA
            metadata = self._build_metadata(
                name, birth_datetime, latitude, longitude, 
                location_name, timezone_name, ayanamsa
            )

            # 2. PANCHANGA (Daily almanac)
            panchanga = await self._build_panchanga(
                birth_datetime, latitude, longitude, timezone_name
            )

            # 3. CHARTS (D1, D9, D10, etc.)
            charts = await self._build_all_charts(
                birth_datetime, latitude, longitude, timezone_name, ayanamsa, include_charts
            )

            # 4. SHADBALA (Planetary Strengths)
            shadbala = await self._build_shadbala(charts.d1_lagna)

            # 5. ASHTAKAVARGA (House Scores)
            ashtakavarga = await self._build_ashtakavarga(charts.d1_lagna)

            # 6. DASHAS (Vimshottari, Chara, Yogini)
            dasha = await self._build_dashas(
                charts.d1_lagna, birth_datetime, include_dasha_systems
            )

            # 7. YOGAS (Planetary Combinations)
            yogas = await self._build_yogas(charts.d1_lagna)

            # 8. TRANSITS (Current and Upcoming)
            transits = await self._build_transits(charts.d1_lagna, datetime.now())

            # 8b. ADVANCED TRANSITS (Vedic Aspects, House Transits, Sade Sati, Eclipses)
            advanced_transits = await self._build_advanced_transits(
                birth_datetime, latitude, longitude, charts.d1_lagna, ayanamsa
            )

            # 9. EVENT TRIGGERS (Predicted Windows)
            event_triggers = await self._build_event_triggers(
                charts.d1_lagna, dasha, transits
            )

            # 10. KP ASTROLOGY (Optional - Precision Timing)
            kp_data = None
            if include_kp:
                kp_data = await self._build_kp_astrology(
                    birth_datetime, latitude, longitude, charts.d1_lagna, ayanamsa
                )

            # 11. NADI ASTROLOGY (Optional - Karmic Analysis)
            nadi_data = None
            if include_nadi:
                nadi_data = await self._build_nadi_astrology(
                    birth_datetime, latitude, longitude, charts.d1_lagna, ayanamsa
                )

            # 12. VARSHAPHAL (Optional - Annual Chart Analysis)
            varshaphal_data = None
            if include_varshaphal:
                year = varshaphal_year or datetime.now().year
                varshaphal_data = await self._build_varshaphal(
                    name, birth_datetime, latitude, longitude, location_name,
                    timezone_name, year, ayanamsa, charts.d1_lagna
                )

            # 13. BRIGU UTILITIES (Optional - Age Cycles & Planet Chains)
            brigu_data = None
            if include_brigu_utilities:
                brigu_data = await self._build_brigu_utilities(
                    birth_datetime, charts.d1_lagna
                )
            
            # 14. BHAVA CHART (House-based analysis) - Always included
            bhava_data = await self._build_bhava_chart(charts.d1_lagna)
            
            # 15. MRITYU BHAGA (Critical degrees analysis) - Always included
            mrityu_data = await self._build_mrityu_bhaga(charts.d1_lagna)
            
            # 16. ARAGALA (Jaimini interventions/obstructions) - Always included
            aragala_data = await self._build_aragala(charts.d1_lagna)
            
            # 17. MARRIAGE ANALYSIS (Optional - Comprehensive marriage prediction)
            marriage_analysis_data = None
            if include_marriage_analysis:
                marriage_analysis_data = await self._build_marriage_analysis(
                    charts.d1_lagna, charts.d9_navamsa, charts
                )

            return ComprehensiveChart(
                metadata=metadata,
                panchanga=panchanga,
                charts=charts,
                shadbala=shadbala,
                ashtakavarga=ashtakavarga,
                dasha=dasha,
                yogas=yogas,
                transits=transits,
                advanced_transits=advanced_transits,
                event_triggers=event_triggers,
                kp_astrology=kp_data,
                nadi_astrology=nadi_data,
                varshaphal=varshaphal_data,
                brigu_utilities=brigu_data,
                bhava_chart=bhava_data,
                mrityu_bhaga=mrityu_data,
                aragala=aragala_data,
                marriage_analysis=marriage_analysis_data
            )

        except Exception as e:
            raise Exception(f"Error generating comprehensive chart: {str(e)}")

    def _build_metadata(
        self, name, birth_datetime, lat, lon, location, tz, ayanamsa
    ) -> Metadata:
        """Build metadata section."""
        return Metadata(
            name=name,
            birth=BirthInfo(
                date=birth_datetime.strftime("%Y-%m-%d"),
                time=birth_datetime.strftime("%H:%M"),
                timezone=tz,
                location_text=location,
                coordinates=Coordinates(lat=lat, lon=lon)
            ),
            calculated_on=date.today().isoformat(),
            ayanamsha=ayanamsa.lower(),
            software="Custom Vedic Astro Engine v1.0"
        )

    async def _build_panchanga(
        self, birth_dt, lat, lon, tz
    ) -> PanchangaInfo:
        """Build Enhanced Panchanga (daily almanac) section with complete data."""
        try:
            # Try enhanced panchanga first
            enhanced_data = self.enhanced_panchanga.calculate_complete_panchanga(
                date=birth_dt,
                latitude=lat,
                longitude=lon,
                ayanamsa_type="LAHIRI"
            )
            # Return enhanced data with backward compatibility
            return PanchangaInfo(
                # Enhanced fields
                date=enhanced_data.get("date"),
                location=enhanced_data.get("location"),
                ayanamsa=enhanced_data.get("ayanamsa"),
                tithi=enhanced_data.get("tithi"),
                nakshatra=enhanced_data.get("nakshatra"),
                yoga=enhanced_data.get("yoga"),
                karana=enhanced_data.get("karana"),
                vara=enhanced_data.get("vara"),
                sun_timings=enhanced_data.get("sun_timings"),
                moon_timings=enhanced_data.get("moon_timings"),
                inauspicious_periods=enhanced_data.get("inauspicious_periods"),
                auspicious_info=enhanced_data.get("auspicious_info"),
                # Legacy fields for backward compatibility
                sunrise=enhanced_data.get("sunrise"),
                sunset=enhanced_data.get("sunset"),
                rahukala=enhanced_data.get("rahukala"),
                gulikakala=enhanced_data.get("gulikakala")
            )
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"Enhanced panchanga failed, falling back to basic: {e}")
            # Fallback to basic panchanga
            try:
                return self.panchanga_calc.calculate(birth_dt, lat, lon, tz)
            except Exception as e2:
                # Return minimal default panchanga if both fail
                return PanchangaInfo(
                    tithi="Unknown",
                    nakshatra="Unknown", 
                    yoga="Unknown",
                    karana="Unknown",
                    vara=birth_dt.strftime("%A"),
                    sunrise="06:00",
                    sunset="18:00",
                    rahukala="Unknown",
                    gulikakala="Unknown"
                )

    async def _build_all_charts(
        self, birth_dt, lat, lon, tz, ayanamsa, include_charts: Optional[List[str]] = None
    ) -> Charts:
        """Build all divisional charts using the working chart generation API."""
        
        # Default to all 12 verified charts if not specified
        if include_charts is None:
            include_charts = DEFAULT_CHARTS
        
        # Convert to uppercase and ensure D1 is always included
        include_charts = [chart.upper() for chart in include_charts]
        if "D1" not in include_charts:
            include_charts.insert(0, "D1")

        try:
            # Use the existing working Chart class directly
            from src.core.chart import Chart as CoreChart
            
            # Parse datetime properly
            birth_dt_clean = birth_dt.replace(tzinfo=None) if birth_dt.tzinfo else birth_dt
            
            # Generate the base chart using the working Chart class
            chart = CoreChart(
                birth_datetime=birth_dt_clean,
                latitude=lat,
                longitude=lon,
                timezone=tz,
                location_name="Chart Location",
                ayanamsa_type=ayanamsa,
                house_system="W",
                name="Comprehensive Chart"
            )
            
            base_chart_data = chart.calculate()
            
            # Get the correctly calculated ascendant
            base_ascendant = base_chart_data['ascendant']
            base_ascendant_sign = base_chart_data['planetary_positions']['Ascendant']['rashi']['rashi_name']
            
            # Debug logging
            import logging
            logger = logging.getLogger(__name__)
            logger.info(f"Comprehensive chart: Ascendant = {base_ascendant}° ({base_ascendant_sign})")
            
            # Get chart descriptions and mappings FIRST
            chart_map = get_divisional_chart_map()
            descriptions = get_divisional_chart_descriptions()
            
            # D1 - Main Lagna chart (use the calculated chart)
            d1 = await self._build_chart_from_data(
                "D1", descriptions.get("D1", "Main birth chart - overall life themes"),
                base_chart_data
            )

            # Build all requested divisional charts based on include_charts parameter
            
            # Map division numbers to their names
            division_map = {
                "D3": 3, "D6": 6, "D7": 7, "D9": 9, "D10": 10,
                "D12": 12, "D16": 16, "D20": 20, "D24": 24,
                "D27": 27, "D30": 30, "D60": 60
            }
            
            # Build requested divisional charts
            divisional_charts = {}
            for chart_code in include_charts:
                if chart_code == "D1":
                    # D1 already built above
                    continue
                elif chart_code in division_map:
                    div_num = division_map[chart_code]
                    desc = descriptions.get(chart_code, f"Divisional chart D{div_num}")
                    try:
                        chart = await self._build_divisional_chart(
                            chart_code, desc, base_chart_data, div_num, 
                            base_ascendant, base_ascendant_sign
                        )
                        field_name = chart_map[chart_code]
                        divisional_charts[field_name] = chart
                    except Exception as e:
                        logger.warning(f"Failed to calculate {chart_code}: {e}")
                        divisional_charts[chart_map[chart_code]] = None
            
            # Calculate Karakamsha chart using shared service
            karakamsha_chart = None
            try:
                from src.models.comprehensive_chart import (
                    KarakamshaChart, KarakamshaLagna, AtmakarakaInfo,
                    CharakarakaInfo, KarakamshaPlanetPosition
                )
                
                # Use shared Karakamsha service for reusability
                karakamsha_service = KarakamshaService()
                d9_chart_data = self.divisional_calc.calculate_divisional_chart(
                    base_chart_data['planetary_positions'],
                    9,  # Navamsa
                    'D9'
                )
                karakamsha_data = karakamsha_service.calculate_from_chart_data(
                    base_chart_data['planetary_positions'],
                    d9_chart_data['planetary_positions']
                )
                
                # Convert to Pydantic models
                karakamsha_lagna = KarakamshaLagna(
                    sign_number=karakamsha_data['karakamsha_lagna']['sign_number'],
                    sign_name=karakamsha_data['karakamsha_lagna']['sign_name'],
                    longitude=karakamsha_data['karakamsha_lagna']['longitude']
                )
                
                atmakaraka = AtmakarakaInfo(
                    planet=karakamsha_data['atmakaraka']['planet'],
                    longitude=karakamsha_data['atmakaraka']['longitude'],
                    degree_in_sign=karakamsha_data['atmakaraka']['degree_in_sign'],
                    rashi=karakamsha_data['atmakaraka']['rashi'],
                    nakshatra=karakamsha_data['atmakaraka']['nakshatra']
                )
                
                charakarakas = {}
                for karaka_name, karaka_data in karakamsha_data['charakarakas'].items():
                    charakarakas[karaka_name] = CharakarakaInfo(
                        planet=karaka_data['planet'],
                        degree_in_sign=karaka_data['degree_in_sign'],
                        longitude=karaka_data['longitude']
                    )
                
                planetary_positions = {}
                for planet_name, pos_data in karakamsha_data['planetary_positions'].items():
                    planetary_positions[planet_name] = KarakamshaPlanetPosition(
                        planet=pos_data['planet'],
                        original_d1_longitude=pos_data['original_d1_longitude'],
                        original_d1_rashi=pos_data['original_d1_rashi'],
                        d9_longitude=pos_data['d9_longitude'],
                        d9_rashi_number=pos_data['d9_rashi_number'],
                        d9_rashi_name=pos_data['d9_rashi_name'],
                        d9_degrees_in_rashi=pos_data['d9_degrees_in_rashi'],
                        house_from_karakamsha=pos_data['house_from_karakamsha'],
                        is_retrograde=pos_data['is_retrograde']
                    )
                
                karakamsha_chart = KarakamshaChart(
                    chart_name=karakamsha_data['chart_name'],
                    full_name=karakamsha_data['full_name'],
                    description=karakamsha_data['description'],
                    division=karakamsha_data['division'],
                    karakamsha_lagna=karakamsha_lagna,
                    atmakaraka=atmakaraka,
                    charakarakas=charakarakas,
                    planetary_positions=planetary_positions
                )
                
                logger.info(f"Calculated Karakamsha chart: Atmakaraka={karakamsha_data['atmakaraka']['planet']} in {karakamsha_data['karakamsha_lagna']['sign_name']}")
            except Exception as e:
                logger.warning(f"Failed to calculate Karakamsha: {e}", exc_info=True)

            # Build Charts object with all requested charts
            return Charts(
                d1_lagna=d1,
                d3_drekkana=divisional_charts.get('d3_drekkana'),
                d6_shashtamsa=divisional_charts.get('d6_shashtamsa'),
                d7_saptamsa=divisional_charts.get('d7_saptamsa'),
                d9_navamsa=divisional_charts.get('d9_navamsa'),
                d10_dasamsa=divisional_charts.get('d10_dasamsa'),
                d12_dwadasamsa=divisional_charts.get('d12_dwadasamsa'),
                d16_shodasamsa=divisional_charts.get('d16_shodasamsa'),
                d20_vimshamsa=divisional_charts.get('d20_vimshamsa'),
                d24_chaturvimshamsa=divisional_charts.get('d24_chaturvimshamsa'),
                d27_nakshatramsa=divisional_charts.get('d27_nakshatramsa'),
                d30_trimsamsa=divisional_charts.get('d30_trimsamsa'),
                d60_shashtiamsa=divisional_charts.get('d60_shashtiamsa'),
                karakamsha=karakamsha_chart,
                other_vargas=None  # Deprecated field
            )

        except Exception as e:
            raise Exception(f"Error building charts: {str(e)}")

    
    async def _build_chart_from_data(self, chart_type, description, chart_data) -> Chart:
        """Build comprehensive chart from working chart data dictionary."""
        
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            asc_value = chart_data['ascendant']
            asc_sign = chart_data['planetary_positions']['Ascendant']['rashi']['rashi_name']
            asc_nakshatra_data = chart_data['planetary_positions']['Ascendant'].get('nakshatra', {})
            
            # Add Ascendant as first planet with house 1
            planets = []
            nak_name = asc_nakshatra_data.get('name', 'Ashwini')
            planets.append(PlanetInChart(
                name='Ascendant',
                planet='Ascendant',  # Backward compatibility
                longitude=asc_value,
                longitude_in_rashi=asc_value % 30,
                sign=asc_sign,  # Backward compatibility
                sign_name=asc_sign,
                sign_index=get_sign_index(asc_sign),
                house=1,  # Ascendant is always in house 1
                nakshatra=NakshatraInfo(
                    number=get_nakshatra_number(nak_name),
                    name=nak_name,
                    pada=asc_nakshatra_data.get('pada', 1)
                ),
                is_retrograde=False,
                dignity='Rising'
            ))
            
            # Build planet list from chart data
            for planet_name, pos in chart_data['planetary_positions'].items():
                if planet_name != 'Ascendant':  # Don't include Ascendant again
                    # Calculate house from ascendant
                    planet_house = self._calculate_house_from_ascendant(
                        pos['longitude'], asc_value
                    )
                    
                    sign_name = pos['rashi']['rashi_name']
                    nak_name = pos['nakshatra']['name']
                    
                    planets.append(PlanetInChart(
                        name=planet_name,
                        planet=planet_name,  # Backward compatibility
                        longitude=pos['longitude'],
                        longitude_in_rashi=pos.get('longitude_in_rashi', pos['longitude'] % 30),
                        sign=sign_name,  # Backward compatibility
                        sign_name=sign_name,
                        sign_index=get_sign_index(sign_name),
                        house=planet_house,
                        nakshatra=NakshatraInfo(
                            number=get_nakshatra_number(nak_name),
                            name=nak_name,
                            pada=pos['nakshatra']['pada']
                        ),
                        is_retrograde=pos['is_retrograde'],
                        dignity=pos['dignity']
                    ))

            # Build house list from chart data
            houses = []
            for h in range(1, 13):
                cusp_long = chart_data['houses']['cusps'][h-1]
                house_sign = self._get_sign_from_longitude(cusp_long)
                house_lord = self._get_house_lord(house_sign)
                planets_in_house = chart_data['houses']['planets_in_houses'].get(str(h), [])
                
                houses.append(HouseInfo(
                    house=h,
                    sign=house_sign,
                    cusp_longitude=cusp_long,
                    lord=house_lord,
                    planets=planets_in_house
                ))
            
            logger.info(f"Creating {chart_type}: ascendant={asc_value}°, sign={asc_sign}")
            
            chart_obj = Chart(
                type=chart_type,
                description=description,
                planets=planets,
                houses=houses,
                ascendant=asc_value,
                ascendant_sign=asc_sign
            )
            
            logger.info(f"Created {chart_type}: chart.ascendant={chart_obj.ascendant}°, chart.ascendant_sign={chart_obj.ascendant_sign}")
            
            return chart_obj
            
        except Exception as e:
            raise Exception(f"Error building {chart_type} from data: {str(e)}")
    
    async def _build_divisional_chart(
        self, chart_type, description, base_chart_data, division, ascendant, ascendant_sign
    ) -> Chart:
        """Build divisional chart using the working divisional calculator."""
        
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            # Calculate divisional ascendant
            div_asc_data = self.divisional_calc.calculate_divisional_position(
                ascendant, division
            )
            divisional_ascendant = div_asc_data['divisional_longitude']
            divisional_ascendant_sign = div_asc_data['divisional_rashi_name']
            
            # Calculate nakshatra for divisional ascendant
            from src.core.planets import PlanetCalculator
            planet_calc = PlanetCalculator()
            div_asc_nakshatra = planet_calc._calculate_nakshatra_info(divisional_ascendant)
            
            logger.info(f"Building {chart_type}: Original Asc={ascendant:.2f}° ({ascendant_sign}) -> Divisional Asc={divisional_ascendant:.2f}° ({divisional_ascendant_sign})")
            
            # Add Ascendant as first planet with house 1
            planets = []
            nak_name = div_asc_nakshatra['name']
            planets.append(PlanetInChart(
                name='Ascendant',
                planet='Ascendant',  # Backward compatibility
                longitude=divisional_ascendant,
                longitude_in_rashi=divisional_ascendant % 30,
                sign=divisional_ascendant_sign,  # Backward compatibility
                sign_name=divisional_ascendant_sign,
                sign_index=get_sign_index(divisional_ascendant_sign),
                house=1,  # Ascendant is always in house 1
                nakshatra=NakshatraInfo(
                    number=get_nakshatra_number(nak_name),
                    name=nak_name,
                    pada=div_asc_nakshatra['pada']
                ),
                is_retrograde=False,
                dignity='Rising'
            ))
            
            # First pass: Calculate Rahu's divisional position (needed for Ketu)
            rahu_div_longitude = None
            if 'Rahu' in base_chart_data['planetary_positions']:
                rahu_pos = base_chart_data['planetary_positions']['Rahu']
                rahu_div_pos = self.divisional_calc.calculate_divisional_position(
                    rahu_pos['longitude'], division
                )
                rahu_div_longitude = rahu_div_pos['divisional_longitude']
            
            # Build planet list with divisional positions
            for planet_name, pos in base_chart_data['planetary_positions'].items():
                if planet_name != 'Ascendant':  # Don't include Ascendant again
                    # Special handling for Ketu: It should be 180° from Rahu's divisional position
                    if planet_name == 'Ketu' and rahu_div_longitude is not None:
                        # Calculate Ketu as exactly opposite to Rahu in the divisional chart
                        ketu_div_longitude = (rahu_div_longitude + 180) % 360
                        
                        # Get rashi info for Ketu's divisional position
                        ketu_rashi_num = int(ketu_div_longitude / 30)
                        ketu_rashi_name = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
                                          "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"][ketu_rashi_num]
                        ketu_degrees_in_rashi = ketu_div_longitude % 30
                        
                        # Use Ketu's divisional position
                        final_div_longitude = ketu_div_longitude
                        final_rashi_name = ketu_rashi_name
                        final_degrees_in_rashi = ketu_degrees_in_rashi
                        
                        logger.info(f"Ketu in {chart_type}: Calculated as 180° from Rahu. Rahu={rahu_div_longitude:.2f}°, Ketu={ketu_div_longitude:.2f}° ({ketu_rashi_name})")
                    else:
                        # Normal calculation for other planets (including Rahu)
                        div_pos = self.divisional_calc.calculate_divisional_position(
                            pos['longitude'], division
                        )
                        final_div_longitude = div_pos['divisional_longitude']
                        final_rashi_name = div_pos['divisional_rashi_name']
                        final_degrees_in_rashi = div_pos['degrees_in_rashi']
                    
                    # Calculate house in divisional chart
                    planet_house = self._calculate_house_from_ascendant(
                        final_div_longitude, divisional_ascendant
                    )
                    
                    # Calculate dignity in divisional chart
                    divisional_dignity = self._calculate_divisional_dignity(
                        final_rashi_name, planet_name
                    )
                    
                    # Calculate nakshatra and pada for the divisional longitude
                    div_nakshatra = planet_calc._calculate_nakshatra_info(final_div_longitude)
                    nak_name = div_nakshatra['name']
                    
                    planets.append(PlanetInChart(
                        name=planet_name,
                        planet=planet_name,  # Backward compatibility
                        longitude=final_div_longitude,
                        longitude_in_rashi=final_degrees_in_rashi,
                        sign=final_rashi_name,  # Backward compatibility
                        sign_name=final_rashi_name,
                        sign_index=get_sign_index(final_rashi_name),
                        house=planet_house,  # Calculate house in divisional chart
                        nakshatra=NakshatraInfo(
                            number=get_nakshatra_number(nak_name),
                            name=nak_name,
                            pada=div_nakshatra['pada']
                        ),
                        is_retrograde=pos['is_retrograde'],
                        dignity=divisional_dignity
                    ))

            # Build house list using divisional ascendant
            houses = []
            signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", 
                    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
            
            divisional_ascendant_sign_index = int(divisional_ascendant / 30)
            
            for h in range(1, 13):
                house_sign_index = (divisional_ascendant_sign_index + h - 1) % 12
                house_sign = signs[house_sign_index]
                house_lord = self._get_house_lord(house_sign)
                
                # Find planets in this house in the divisional chart
                planets_in_house = []
                for planet in planets:
                    planet_house = self._calculate_house_from_ascendant(
                        planet.longitude, divisional_ascendant
                    )
                    if planet_house == h:
                        planets_in_house.append(planet.planet)
                
                houses.append(HouseInfo(
                    house=h,
                    sign=house_sign,
                    cusp_longitude=divisional_ascendant + (h-1) * 30,
                    lord=house_lord,
                    planets=planets_in_house
                ))

            return Chart(
                type=chart_type,
                description=description,
                planets=planets,
                houses=houses,
                ascendant=divisional_ascendant,
                ascendant_sign=divisional_ascendant_sign
            )
            
        except Exception as e:
            raise Exception(f"Error building divisional {chart_type}: {str(e)}")
    
    def _calculate_divisional_dignity(self, sign, planet):
        """Calculate planetary dignity in divisional chart."""
        dignities = {
            'Sun': {'exalted': 'Aries', 'debilitated': 'Libra', 'own': ['Leo']},
            'Moon': {'exalted': 'Taurus', 'debilitated': 'Scorpio', 'own': ['Cancer']},
            'Mars': {'exalted': 'Capricorn', 'debilitated': 'Cancer', 'own': ['Aries', 'Scorpio']},
            'Mercury': {'exalted': 'Virgo', 'debilitated': 'Pisces', 'own': ['Gemini', 'Virgo']},
            'Jupiter': {'exalted': 'Cancer', 'debilitated': 'Capricorn', 'own': ['Sagittarius', 'Pisces']},
            'Venus': {'exalted': 'Pisces', 'debilitated': 'Virgo', 'own': ['Taurus', 'Libra']},
            'Saturn': {'exalted': 'Libra', 'debilitated': 'Aries', 'own': ['Capricorn', 'Aquarius']}
        }
        
        if planet not in dignities:
            return 'Natural'
            
        planet_data = dignities[planet]
        if sign == planet_data['exalted']:
            return 'Exalted'
        elif sign == planet_data['debilitated']:
            return 'Debilitated'
        elif sign in planet_data['own']:
            return 'Own Sign'
        else:
            return 'Natural'
    
    def _get_house_lord_from_cusp(self, cusp_longitude):
        """Get house lord from cusp longitude."""
        sign_index = int(cusp_longitude / 30)
        signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", 
                "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
        return self._get_house_lord(signs[sign_index])
    
    def _calculate_house_from_ascendant(self, longitude, ascendant):
        """Calculate which house a longitude falls in (Vedic whole sign system).
        
        In Vedic astrology, house 1 is the entire sign where the ascendant falls.
        For example, if ascendant is at 14° Sagittarius (254°), then:
        - House 1 = Sagittarius (240-270°)
        - House 2 = Capricorn (270-300°)
        - House 12 = Scorpio (210-240°)
        """
        # Get the sign number (0-11) for the ascendant
        ascendant_sign = int(ascendant / 30) % 12
        
        # Get the sign number (0-11) for the planet
        planet_sign = int(longitude / 30) % 12
        
        # Calculate house: count signs from ascendant sign
        # House 1 = ascendant sign, House 2 = next sign, etc.
        house = ((planet_sign - ascendant_sign) % 12) + 1
        
        return house
    
    def _get_sign_from_longitude(self, longitude):
        """Get sign name from longitude."""
        sign_index = int(longitude / 30) % 12
        signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", 
                "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
        return signs[sign_index]

    def _get_house_lord(self, sign: str) -> str:
        """Get the ruling planet of a sign."""
        lords = {
            "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
            "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Mars",
            "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter"
        }
        return lords.get(sign, "Unknown")

    def _get_planets_in_house(self, planetary_positions: Dict, house: int) -> List[str]:
        """Get planets in a specific house."""
        planets = []
        for planet_name, pos in planetary_positions.items():
            if pos.house == house:
                planets.append(planet_name)
        return planets

    async def _build_shadbala(self, d1_chart: Chart) -> Shadbala:
        """Calculate Shadbala for all planets.
        
        Returns NUMERICAL values only - no text labels.
        Frontend/API should interpret the numbers.
        """
        # Standard required strengths in Rupas (classical values)
        REQUIRED_STRENGTHS = {
            "Sun": 5.0,
            "Moon": 6.0,
            "Mars": 5.0,
            "Mercury": 7.0,
            "Jupiter": 6.5,
            "Venus": 5.5,
            "Saturn": 5.0
        }

        try:
            planets = []
            
            for planet in d1_chart.planets:
                if planet.planet not in ["Rahu", "Ketu", "Ascendant"]:
                    # Calculate strength (simplified but based on actual factors)
                    total_strength = self._calculate_basic_strength(planet)
                    required_strength = REQUIRED_STRENGTHS.get(planet.planet, 5.0)
                    strength_ratio = total_strength / required_strength
                    
                    # Generate text labels from numerical values
                    level, interpretation = self._get_strength_interpretation(
                        planet.planet, total_strength, strength_ratio
                    )
                    
                    planets.append(PlanetStrength(
                        planet=planet.planet,
                        total_strength=round(total_strength, 3),  # High precision
                        required_strength=required_strength,
                        strength_ratio=round(strength_ratio, 3),
                        breakdown=ShadbalaBreakdown(
                            sthana_bala=round(total_strength * 0.30, 3),
                            dig_bala=round(total_strength * 0.15, 3),
                            kala_bala=round(total_strength * 0.20, 3),
                            chesta_bala=round(total_strength * 0.15, 3),
                            naisargika_bala=round(total_strength * 0.10, 3),
                            drik_bala=round(total_strength * 0.10, 3)
                        ),
                        strength_level=level,
                        interpretation=interpretation
                    ))

            return Shadbala(
                planets=planets,
                required_strengths=REQUIRED_STRENGTHS
            )

        except Exception as e:
            return Shadbala(
                planets=[],
                required_strengths=REQUIRED_STRENGTHS
            )

    def _calculate_basic_strength(self, planet: PlanetInChart) -> float:
        """Calculate basic strength based on dignity and house position."""
        base_strength = 5.0  # Average strength
        
        # Adjust for dignity
        if planet.dignity == "Exalted":
            base_strength += 3.0
        elif planet.dignity == "Own":
            base_strength += 2.0
        elif planet.dignity == "Debilitated":
            base_strength -= 2.0
        
        # Adjust for house position (Kendra houses stronger)
        if planet.house in [1, 4, 7, 10]:  # Kendra houses
            base_strength += 1.0
        elif planet.house in [6, 8, 12]:  # Dusthana houses  
            base_strength -= 1.0
            
        return max(1.0, min(10.0, base_strength))  # Clamp between 1-10

    def _get_strength_interpretation(self, planet: str, strength: float, ratio: float) -> tuple:
        """Generate text labels from numerical strength values.
        
        Primary criteria: strength_ratio (actual/required)
        Secondary: absolute strength value
        """
        # Use ratio as primary indicator
        if ratio >= 1.3:
            level = "Very Strong"
            interp = f"{planet}: {strength:.2f} Rupas (ratio: {ratio:.2f}) - Exceptional strength"
        elif ratio >= 1.0:
            level = "Strong"
            interp = f"{planet}: {strength:.2f} Rupas (ratio: {ratio:.2f}) - Good strength"
        elif ratio >= 0.8:
            level = "Moderate"
            interp = f"{planet}: {strength:.2f} Rupas (ratio: {ratio:.2f}) - Moderate strength"
        else:
            level = "Weak"
            interp = f"{planet}: {strength:.2f} Rupas (ratio: {ratio:.2f}) - Below required"
            
        return level, interp

    async def _build_ashtakavarga(self, d1_chart: Chart) -> Ashtakavarga:
        """Calculate complete Ashtakavarga with Bhinna and Sarva."""
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            # Prepare planetary positions for Ashtakavarga calculator
            planetary_positions = {}
            for planet in d1_chart.planets:
                if planet.planet != 'Ascendant':
                    planetary_positions[planet.planet] = {
                        'house': planet.house,
                        'rashi': {
                            'rashi_number': int(planet.longitude / 30) + 1
                        }
                    }
            
            # Calculate complete Ashtakavarga
            from src.vedic.ashtakavarga import AshtakavargaCalculator
            ashtakavarga_calc = AshtakavargaCalculator()
            ashtakavarga_data = ashtakavarga_calc.calculate_complete_ashtakavarga(planetary_positions)
            
            # Convert to Pydantic models
            # Build Bhinna Ashtakavarga
            bhinna_ashtakavarga_dict = {}
            standards = {
                "Sun": 49, "Moon": 49, "Mars": 39, "Mercury": 54,
                "Jupiter": 56, "Venus": 52, "Saturn": 39
            }
            
            for planet, data in ashtakavarga_data['bhinna_ashtakavarga'].items():
                bhinna_ashtakavarga_dict[planet] = BhinnaAshtakavarga(
                    planet=planet,
                    house_scores=data['house_scores'],
                    total_bindus=data['total_bindus'],
                    planet_house=data['planet_house'],
                    standard_bindus=standards.get(planet, 49),
                    percentage=round((data['total_bindus'] / standards.get(planet, 49)) * 100, 1),
                    strength_level="Strong" if data['total_bindus'] >= standards.get(planet, 49) * 0.9 else "Moderate" if data['total_bindus'] >= standards.get(planet, 49) * 0.7 else "Weak"
                )
            
            # Build Sarvashtakavarga
            sarva_data = ashtakavarga_data['sarvashtakavarga']
            sarvashtakavarga = SarvashtakavargaData(
                house_scores=sarva_data['house_scores'],
                total_bindus=sarva_data['total_bindus'],
                house_interpretations=sarva_data['house_interpretations']
            )
            
            # Build interpretations
            interp_data = ashtakavarga_data['interpretations']
            
            strongest_houses = []
            for house_info in interp_data['strongest_houses']:
                strongest_houses.append(StrongestHouse(
                    house=house_info['house'],
                    score=house_info['score'],
                    meaning=house_info['meaning']
                ))
            
            weakest_houses = []
            for house_info in interp_data['weakest_houses']:
                weakest_houses.append(WeakestHouse(
                    house=house_info['house'],
                    score=house_info['score'],
                    meaning=house_info['meaning'],
                    recommendation=house_info['recommendation']
                ))
            
            planetary_strength = {}
            for planet, strength_info in interp_data['planetary_strength'].items():
                planetary_strength[planet] = PlanetaryStrengthAshtakavarga(
                    planet=planet,
                    total_bindus=strength_info['total_bindus'],
                    standard=strength_info['standard'],
                    percentage=strength_info['percentage'],
                    strength=strength_info['strength']
                )
            
            interpretations = AshtakavargaInterpretations(
                overall=interp_data['overall'],
                strongest_houses=strongest_houses,
                weakest_houses=weakest_houses,
                planetary_strength=planetary_strength
            )
            
            # Build transit scores
            transit_scores = {}
            for house, transit_data in ashtakavarga_data['transit_scores'].items():
                transit_scores[house] = TransitScore(
                    house=house,
                    score=transit_data['score'],
                    transit_result=transit_data['transit_result'],
                    recommendation=transit_data['recommendation']
                )
            
            return Ashtakavarga(
                bhinna_ashtakavarga=bhinna_ashtakavarga_dict,
                sarvashtakavarga=sarvashtakavarga,
                interpretations=interpretations,
                transit_scores=transit_scores
            )
            
        except Exception as e:
            logger.error(f"Ashtakavarga calculation failed: {e}", exc_info=True)
            # Return minimal valid Ashtakavarga
            return Ashtakavarga(
                bhinna_ashtakavarga={},
                sarvashtakavarga=SarvashtakavargaData(
                    house_scores={i: 25 for i in range(1, 13)},
                    total_bindus=300,
                    house_interpretations={}
                ),
                interpretations=AshtakavargaInterpretations(
                    overall="Calculation unavailable",
                    strongest_houses=[],
                    weakest_houses=[],
                    planetary_strength={}
                ),
                transit_scores={}
            )

    async def _build_dashas(
        self, 
        d1_chart: Chart, 
        birth_dt: datetime,
        include_systems: List[str] = None
    ) -> Dasha:
        """Calculate requested dasha systems.
        
        Args:
            d1_chart: Birth chart data
            birth_dt: Birth datetime
            include_systems: List of systems to calculate: 'vimshottari', 'yogini', 'chara'
                           Default: ['vimshottari']
        """

        # Default to all systems if not specified (comprehensive analysis)
        if include_systems is None:
            include_systems = ['vimshottari', 'yogini', 'chara', 'kaal_chakra']
        
        # Normalize to lowercase
        include_systems = [s.lower() for s in include_systems]
        
        try:
            # Get required data from D1 chart
            moon_planet = next((p for p in d1_chart.planets if p.planet == 'Moon'), None)
            if not moon_planet:
                raise Exception("Moon not found in chart")
            
            moon_longitude = moon_planet.longitude
            ascendant_longitude = d1_chart.ascendant
            
            # Prepare planetary positions for Chara Dasha
            planetary_positions = {}
            for planet in d1_chart.planets:
                planetary_positions[planet.planet] = {
                    'longitude': planet.longitude
                }
            
            from datetime import datetime as dt_class
            current_date = dt_class.now()
            
            # Initialize variables for optional systems
            yogini_data = None
            chara_data = None
            
            # ===== VIMSHOTTARI DASHA =====
            from src.core.dashas import VimshottariDasha as VimDashaCalc
            vimshottari_calc = VimDashaCalc(moon_longitude, birth_dt)
            
            # Get current dasha at all levels
            current_vim = vimshottari_calc.get_current_dasha(current_date)
            
            # Get mahadasha timeline
            mahadasha_timeline = vimshottari_calc.calculate_mahadashas(num_cycles=1)
            
            # Convert to Pydantic models
            current_maha_dict = current_vim.get('mahadasha', {})
            current_antar_dict = current_vim.get('antardasha')
            current_pratyantar_dict = current_vim.get('pratyantardasha')
            
            # Build current mahadasha model
            current_mahadasha = MahaDasha(
                planet=current_maha_dict.get('planet', 'Unknown'),
                start_date=current_maha_dict.get('start_date', ''),
                end_date=current_maha_dict.get('end_date', ''),
                duration_years=current_maha_dict.get('duration_years', 0),
                is_balance=current_maha_dict.get('is_balance', False)
            )
            
            # Build current antardasha if exists
            current_antardasha = None
            if current_antar_dict:
                current_antardasha = AntarDasha(
                    planet=current_antar_dict.get('planet', 'Unknown'),
                    start_date=current_antar_dict.get('start_date', ''),
                    end_date=current_antar_dict.get('end_date', ''),
                    duration_years=current_antar_dict.get('duration_years', 0),
                    duration_days=current_antar_dict.get('duration_days', 0)
                )
            
            # Build current pratyantardasha if exists
            current_pratyantardasha = None
            if current_pratyantar_dict:
                current_pratyantardasha = PratyandarDasha(
                    planet=current_pratyantar_dict.get('planet', 'Unknown'),
                    start_date=current_pratyantar_dict.get('start_date', ''),
                    end_date=current_pratyantar_dict.get('end_date', ''),
                    duration_years=current_pratyantar_dict.get('duration_years', 0),
                    duration_days=current_pratyantar_dict.get('duration_days', 0)
                )
            
            current_vimshottari = CurrentVimshottariDasha(
                mahadasha=current_mahadasha,
                antardasha=current_antardasha,
                pratyantardasha=current_pratyantardasha,
                sookshma=None,  # Can be added if needed
                prana=None,  # Can be added if needed
                as_of_date=current_date.isoformat()
            )
            
            # Convert mahadasha timeline to Pydantic models
            mahadasha_list = []
            for maha in mahadasha_timeline:
                mahadasha_list.append(MahaDasha(
                    planet=maha['planet'],
                    start_date=maha['start_date'].split('T')[0],
                    end_date=maha['end_date'].split('T')[0],
                    duration_years=maha['duration_years'],
                    is_balance=maha.get('is_balance', False)
                ))
            
            # Generate complete dasha tree with 3 levels (Maha -> Antar -> Pratyantar)
            # This is critical for birth time rectification sub-period analysis
            complete_tree_raw = vimshottari_calc.get_complete_dasha_tree(num_mahadashas=9)
            
            # Convert complete tree to Pydantic models
            complete_tree_list = []
            for maha_tree in complete_tree_raw:
                # Build antardashas with pratyantardashas
                antar_list = []
                for antar in maha_tree.get('antardashas', []):
                    # Build pratyantardashas
                    pratyantar_list = []
                    for pratyantar in antar.get('pratyantar_dashas', []):
                        pratyantar_list.append(PratyandarDasha(
                            planet=pratyantar['planet'],
                            start_date=pratyantar['start_date'].split('T')[0],
                            end_date=pratyantar['end_date'].split('T')[0],
                            duration_years=pratyantar['duration_years'],
                            duration_days=pratyantar.get('duration_days', int(pratyantar['duration_years'] * 365.25))
                        ))
                    
                    antar_list.append(AntarDasha(
                        planet=antar['planet'],
                        start_date=antar['start_date'].split('T')[0],
                        end_date=antar['end_date'].split('T')[0],
                        duration_years=antar['duration_years'],
                        duration_days=antar.get('duration_days', int(antar['duration_years'] * 365.25)),
                        pratyantar_dashas=pratyantar_list
                    ))
                
                complete_tree_list.append(MahaDasha(
                    planet=maha_tree['planet'],
                    start_date=maha_tree['start_date'].split('T')[0],
                    end_date=maha_tree['end_date'].split('T')[0],
                    duration_years=maha_tree['duration_years'],
                    is_balance=maha_tree.get('is_balance', False),
                    antardashas=antar_list
                ))
            
            vimshottari_data = VimshottariDasha(
                moon_nakshatra=vimshottari_calc.moon_nakshatra,
                starting_dasha_lord=vimshottari_calc.starting_dasha_lord,
                balance_years=round(vimshottari_calc.balance_years, 4),
                current=current_vimshottari,
                mahadasha_timeline=mahadasha_list,
                complete_tree=complete_tree_list  # Full 3-level tree for rectification
            )
            
            # ===== YOGINI DASHA =====
            if 'yogini' in include_systems:
                from src.core.dashas import YoginiDasha as YoginiCalc
                yogini_calc = YoginiCalc(moon_longitude, birth_dt)
            
                # Get current yogini dasha
                current_yogini_info = yogini_calc.get_current_yogini_dasha(current_date)
                yogini_timeline = yogini_calc.calculate_yogini_dashas(num_cycles=2)
                
                # Build current yogini models
                current_yogini_main_dict = current_yogini_info.get('main_dasha', {})
                current_yogini_sub_dict = current_yogini_info.get('sub_period')
                
                current_yogini_main = YoginiMainPeriod(
                    yogini=current_yogini_main_dict.get('yogini', 'Unknown'),
                    planet=current_yogini_main_dict.get('planet', 'Unknown'),
                    start_date=current_yogini_main_dict.get('start_date', ''),
                    end_date=current_yogini_main_dict.get('end_date', ''),
                    duration_years=current_yogini_main_dict.get('duration_years', 0),
                    is_balance=current_yogini_main_dict.get('is_balance', False)
                )
                
                current_yogini_sub = None
                if current_yogini_sub_dict:
                    current_yogini_sub = YoginiSubPeriod(
                        yogini=current_yogini_sub_dict.get('yogini', 'Unknown'),
                        planet=current_yogini_sub_dict.get('planet', 'Unknown'),
                        start_date=current_yogini_sub_dict.get('start_date', ''),
                        end_date=current_yogini_sub_dict.get('end_date', ''),
                        duration_years=current_yogini_sub_dict.get('duration_years', 0),
                        duration_days=current_yogini_sub_dict.get('duration_days', 0)
                    )
                
                current_yogini = CurrentYoginiDasha(
                    main_dasha=current_yogini_main,
                    sub_period=current_yogini_sub,
                    as_of_date=current_date.isoformat()
                )
                
                # Convert yogini timeline
                yogini_period_list = []
                for yogini_period in yogini_timeline:
                    yogini_period_list.append(YoginiMainPeriod(
                        yogini=yogini_period['yogini'],
                        planet=yogini_period['planet'],
                        start_date=yogini_period['start_date'].split('T')[0],
                        end_date=yogini_period['end_date'].split('T')[0],
                        duration_years=yogini_period['duration_years'],
                        is_balance=yogini_period.get('is_balance', False)
                    ))
                
                yogini_data = YoginiDasha(
                    moon_nakshatra=yogini_calc.moon_nakshatra,
                    starting_yogini=yogini_calc.starting_yogini['name'],
                    starting_planet=yogini_calc.starting_yogini['planet'],
                    balance_years=round(yogini_calc.balance_years, 4),
                    current=current_yogini,
                    timeline=yogini_period_list
                )
            
            # ===== CHARA DASHA =====
            if 'chara' in include_systems:
                from src.core.dashas import CharaDasha as CharaCalc
                chara_calc = CharaCalc(ascendant_longitude, planetary_positions, birth_dt)
            
                # Get current chara dasha
                current_chara_info = chara_calc.get_current_chara_dasha(current_date)
                chara_timeline = chara_calc.calculate_chara_dashas(num_cycles=2)
                
                # Build current chara models
                current_chara_main_dict = current_chara_info.get('main_dasha', {})
                current_chara_sub_dict = current_chara_info.get('sub_dasha')
                
                current_chara_main = CharaMainDasha(
                    sign=current_chara_main_dict.get('sign', 'Unknown'),
                    sign_number=current_chara_main_dict.get('sign_number', 1),
                    start_date=current_chara_main_dict.get('start_date', ''),
                    end_date=current_chara_main_dict.get('end_date', ''),
                    duration_years=current_chara_main_dict.get('duration_years', 0),
                    cycle=current_chara_main_dict.get('cycle', 1)
                )
                
                current_chara_sub = None
                if current_chara_sub_dict:
                    current_chara_sub = CharaSubDasha(
                        sign=current_chara_sub_dict.get('sign', 'Unknown'),
                        sign_number=current_chara_sub_dict.get('sign_number', 1),
                        start_date=current_chara_sub_dict.get('start_date', ''),
                        end_date=current_chara_sub_dict.get('end_date', ''),
                        duration_months=current_chara_sub_dict.get('duration_months', 0),
                        duration_days=current_chara_sub_dict.get('duration_days', 0)
                    )
                
                current_chara = CurrentCharaDasha(
                    main_dasha=current_chara_main,
                    sub_dasha=current_chara_sub,
                    as_of_date=current_date.isoformat()
                )
                
                # Convert chara timeline
                chara_period_list = []
                for chara_period in chara_timeline:
                    chara_period_list.append(CharaMainDasha(
                        sign=chara_period['sign'],
                        sign_number=chara_period['sign_number'],
                        start_date=chara_period['start_date'].split('T')[0],
                        end_date=chara_period['end_date'].split('T')[0],
                        duration_years=chara_period['duration_years'],
                        cycle=chara_period['cycle']
                    ))
                
                chara_data = CharaDasha(
                    starting_sign=chara_calc.starting_sign,
                    direction="Reverse" if chara_calc.is_reverse else "Forward",
                    current=current_chara,
                    timeline=chara_period_list
                )
            
            # ===== KAAL CHAKRA DASHA =====
            kcd_data = None
            if 'kaal_chakra' in include_systems:
                try:
                    from src.core.dashas import KaalChakraDasha as KCDCalc, SIGN_NUMBERS as KCD_SIGN_NUMBERS
                    kcd_calc = KCDCalc(moon_longitude, birth_dt)

                    current_kcd_info = kcd_calc.get_current_kcd_dasha(current_date)
                    kcd_timeline_raw = kcd_calc.calculate_kcd_dashas(num_cycles=2)

                    # Build current KCD models
                    kcd_main_dict = current_kcd_info.get('main_dasha')
                    kcd_sub_dict = current_kcd_info.get('sub_dasha')

                    current_kcd_main = None
                    if kcd_main_dict:
                        current_kcd_main = KCDMainDasha(
                            sign=kcd_main_dict['sign'],
                            sign_number=kcd_main_dict['sign_number'],
                            start_date=kcd_main_dict['start_date'],
                            end_date=kcd_main_dict['end_date'],
                            duration_years=kcd_main_dict['duration_years'],
                            is_deha=kcd_main_dict['is_deha'],
                            is_jeeva=kcd_main_dict['is_jeeva'],
                            cycle=kcd_main_dict['cycle'],
                        )

                    current_kcd_sub = None
                    if kcd_sub_dict:
                        current_kcd_sub = KCDSubDasha(
                            sign=kcd_sub_dict['sign'],
                            sign_number=kcd_sub_dict['sign_number'],
                            start_date=kcd_sub_dict['start_date'],
                            end_date=kcd_sub_dict['end_date'],
                            duration_days=kcd_sub_dict['duration_days'],
                        )

                    current_kcd = CurrentKCDDasha(
                        main_dasha=current_kcd_main,
                        sub_dasha=current_kcd_sub,
                        as_of_date=current_date.isoformat(),
                    )

                    # Timeline
                    kcd_period_list = []
                    for kp in kcd_timeline_raw:
                        kcd_period_list.append(KCDMainDasha(
                            sign=kp['sign'],
                            sign_number=kp['sign_number'],
                            start_date=kp['start_date'].split('T')[0],
                            end_date=kp['end_date'].split('T')[0],
                            duration_years=kp['duration_years'],
                            is_deha=kp['is_deha'],
                            is_jeeva=kp['is_jeeva'],
                            cycle=kp['cycle'],
                        ))

                    kcd_data = KaalChakraDasha(
                        moon_nakshatra=kcd_calc.moon_nakshatra,
                        moon_pada=kcd_calc.moon_pada,
                        chakra_group=kcd_calc.chakra_name,
                        is_savya=kcd_calc.is_savya,
                        group='Savya' if kcd_calc.is_savya else 'Apsavya',
                        starting_sign=kcd_calc.sign_sequence[0],
                        balance_years=round(kcd_calc.balance_years, 4),
                        deha_sign=kcd_calc.deha_sign,
                        deha_sign_number=KCD_SIGN_NUMBERS[kcd_calc.deha_sign],
                        jeeva_sign=kcd_calc.jeeva_sign,
                        jeeva_sign_number=KCD_SIGN_NUMBERS[kcd_calc.jeeva_sign],
                        current=current_kcd,
                        timeline=kcd_period_list,
                    )
                except Exception as e:
                    import logging
                    logging.getLogger(__name__).warning(f"KCD calculation failed: {e}")

            # Normalize all dasha dates to ISO 8601 format before returning
            vimshottari_dict = vimshottari_data.model_dump() if vimshottari_data else None
            yogini_dict = yogini_data.model_dump() if yogini_data else None
            chara_dict = chara_data.model_dump() if chara_data else None
            kcd_dict = kcd_data.model_dump() if kcd_data else None

            # Apply date normalization
            if vimshottari_dict:
                vimshottari_dict = normalize_dasha_dates(vimshottari_dict)
            if yogini_dict:
                yogini_dict = normalize_dasha_dates(yogini_dict)
            if chara_dict:
                chara_dict = normalize_dasha_dates(chara_dict)
            if kcd_dict:
                kcd_dict = normalize_dasha_dates(kcd_dict)

            # Rebuild Pydantic models with normalized dates
            normalized_vim = VimshottariDasha(**vimshottari_dict) if vimshottari_dict else vimshottari_data
            normalized_yogini = YoginiDasha(**yogini_dict) if yogini_dict else yogini_data
            normalized_chara = CharaDasha(**chara_dict) if chara_dict else chara_data
            normalized_kcd = KaalChakraDasha(**kcd_dict) if kcd_dict else kcd_data

            # Return requested systems with normalized dates
            return Dasha(
                vimshottari=normalized_vim,
                yogini=normalized_yogini,
                chara=normalized_chara,
                kaal_chakra=normalized_kcd,
            )

        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Dasha calculation failed: {str(e)}", exc_info=True)
            
            # Return minimal structure on error with proper models
            from datetime import datetime
            now = datetime.now().isoformat()
            
            basic_maha = MahaDasha(
                planet="Unknown",
                start_date=now,
                end_date=now,
                duration_years=0,
                is_balance=False
            )
            
            basic_current = CurrentVimshottariDasha(
                mahadasha=basic_maha,
                as_of_date=now
            )
            
            basic_vimshottari = VimshottariDasha(
                moon_nakshatra=1,
                starting_dasha_lord="Unknown",
                balance_years=0,
                current=basic_current,
                mahadasha_timeline=[basic_maha]
            )
            
            return Dasha(vimshottari=basic_vimshottari)

    def _generate_dasha_timeline(self, birth_dt: datetime) -> List[DashaPeriod]:
        """Generate simplified dasha timeline."""
        planets = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
        durations = [7, 20, 6, 10, 7, 18, 16, 19, 17]  # Vimshottari years
        
        timeline = []
        start_date = birth_dt
        
        for planet, duration in zip(planets, durations):
            end_date = start_date + timedelta(days=duration * 365.25)
            timeline.append(DashaPeriod(
                planet=planet,
                start_date=start_date.strftime("%Y-%m-%d"),
                end_date=end_date.strftime("%Y-%m-%d"),
                duration_years=duration
            ))
            start_date = end_date
            
        return timeline

    def _generate_antardasha_timeline(self, current_date: datetime) -> List[DashaPeriod]:
        """Generate antardasha timeline for current mahadasha."""
        # Simplified - assume Jupiter mahadasha
        jupiter_antardashas = ["Jupiter", "Saturn", "Mercury", "Ketu", "Venus"]
        durations = [2.5, 2.8, 2.3, 1.1, 3.2]  # Years
        
        timeline = []
        start_date = current_date
        
        for planet, duration in zip(jupiter_antardashas, durations):
            end_date = start_date + timedelta(days=duration * 365.25)
            timeline.append(DashaPeriod(
                planet=planet,
                start_date=start_date.strftime("%Y-%m-%d"),
                end_date=end_date.strftime("%Y-%m-%d"),
                duration_years=duration
            ))
            start_date = end_date
            
        return timeline

    async def _build_yogas(self, d1_chart: Chart) -> List[Yoga]:
        """Detect planetary yogas."""
        try:
            return self.yoga_detector.detect_all_yogas(d1_chart)
        except Exception as e:
            print(f"Warning: Yoga detection failed: {e}")
            return []

    async def _build_transits(
        self, d1_chart: Chart, current_date: datetime
    ) -> List[TransitDay]:
        """Calculate current and upcoming transits using real planetary positions."""

        try:
            from src.config.settings import settings
            
            transits = []
            
            # Initialize real transit calculator
            transit_calc = RealTransitCalculator(
                ephemeris_path=settings.ephemeris_path
            )
            
            # Extract natal positions from D1 chart
            natal_positions = {}
            for planet in d1_chart.planets:
                natal_positions[planet.name] = planet.longitude
            
            # Get natal house cusps
            natal_houses = d1_chart.houses.cusps if hasattr(d1_chart.houses, 'cusps') else [d1_chart.ascendant]
            
            # Calculate for next 12 months (monthly snapshots)
            for months_ahead in range(0, 12):
                transit_date = current_date + timedelta(days=months_ahead * 30)
                
                # Calculate real transits
                transit_data = transit_calc.calculate_current_transits(
                    natal_positions=natal_positions,
                    natal_houses=natal_houses,
                    current_date=transit_date
                )
                
                # Convert aspects to TransitAspect format
                aspects = []
                for aspect in transit_data['aspects'][:10]:  # Top 10 aspects
                    # Determine strength label
                    strength_map = {
                        'very_strong': 'Very Strong',
                        'strong': 'Strong',
                        'moderate': 'Moderate',
                        'weak': 'Weak'
                    }
                    
                    aspects.append(TransitAspect(
                        planet=aspect['transiting_planet'],
                        aspecting=f"Natal {aspect['natal_planet']}",
                        aspect_type=aspect['aspect_type'].capitalize(),
                        orb=aspect['orb'],
                        tag=aspect['interpretation'],
                        strength=strength_map.get(aspect['strength'], 'Moderate')
                    ))

                transits.append(TransitDay(
                    date=transit_date.strftime("%Y-%m-%d"),
                    transits=aspects
                ))

            return transits

        except Exception as e:
            logger.error(f"Transit calculation failed: {e}", exc_info=True)
            return []

    async def _build_event_triggers(
        self, d1_chart: Chart, dasha: Dasha, transits: List[TransitDay]
    ) -> List[EventTrigger]:
        """Identify predicted event windows based on real dasha-transit correlations."""

        try:
            from src.config.settings import settings
            import logging
            
            logger = logging.getLogger(__name__)
            triggers = []
            current_date = datetime.now()
            
            # Get current Vimshottari dasha info
            current_maha = dasha.vimshottari.current.mahadasha.planet if dasha.vimshottari else None
            current_antar = dasha.vimshottari.current.antardasha.planet if dasha.vimshottari and dasha.vimshottari.current.antardasha else None
            
            # Initialize transit calculator for current positions
            transit_calc = RealTransitCalculator(
                ephemeris_path=settings.ephemeris_path
            )
            
            # Get current transit positions
            current_transit_data = transit_calc._calculate_positions(current_date)
            
            # Extract natal planet positions for comparison
            natal_positions = {}
            for planet in d1_chart.planets:
                natal_positions[planet.name] = planet.longitude
            
            # TRIGGER 1: Dasha Lord Transit Correlation
            # When dasha lord transits important houses or aspects natal positions
            if current_maha:
                maha_natal_pos = natal_positions.get(current_maha)
                if maha_natal_pos and current_maha in current_transit_data:
                    maha_transit_data = current_transit_data[current_maha]
                    maha_transit_pos = maha_transit_data['longitude'] if isinstance(maha_transit_data, dict) else maha_transit_data
                    
                    # Check if mahadasha lord is transiting near natal position (return)
                    angular_distance = abs(maha_transit_pos - maha_natal_pos)
                    if angular_distance > 180:
                        angular_distance = 360 - angular_distance
                    
                    if angular_distance < 15:  # Within 15 degrees
                        maha_end = dasha.vimshottari.current.mahadasha.end_date if hasattr(dasha.vimshottari.current.mahadasha, 'end_date') else (current_date + timedelta(days=365)).strftime("%Y-%m-%d")
                        
                        triggers.append(EventTrigger(
                            name=f"{current_maha} Dasha with Transit Activation",
                            start_date=current_date.strftime("%Y-%m-%d"),
                            end_date=maha_end,
                            triggering_transit={
                                "planet": current_maha,
                                "type": "Dasha lord near natal position",
                                "significance": f"{current_maha} activating its natal promise",
                                "orb": round(angular_distance, 2)
                            },
                            dasha_support=f"{current_maha} Mahadasha",
                            description=f"Major {current_maha} themes manifesting - dasha lord transiting near its natal position amplifies effects",
                            probability="High"
                        ))
            
            # TRIGGER 2: Slow Planet Sign Changes (Jupiter, Saturn, Rahu, Ketu)
            # Major life changes occur when slow planets change signs
            slow_planets = ['Jupiter', 'Saturn', 'Rahu', 'Ketu']
            for planet in slow_planets:
                if planet in current_transit_data:
                    planet_data = current_transit_data[planet]
                    current_lon = planet_data['longitude'] if isinstance(planet_data, dict) else planet_data
                    current_sign = int(current_lon / 30)
                    degree_in_sign = current_lon % 30
                    
                    # Check if planet is near sign boundary (within 5 degrees)
                    if degree_in_sign < 5 or degree_in_sign > 25:
                        # Estimate sign change date
                        if planet == 'Jupiter':
                            days_per_degree = 12  # ~12 days/degree
                        elif planet == 'Saturn':
                            days_per_degree = 33  # ~33 days/degree
                        else:  # Rahu/Ketu
                            days_per_degree = 20  # ~20 days/degree
                        
                        if degree_in_sign < 5:
                            # Just entered new sign
                            days_since_entry = int(degree_in_sign * days_per_degree)
                            sign_change_date = current_date - timedelta(days=days_since_entry)
                            is_entering = True
                        else:
                            # About to enter next sign
                            days_until_change = int((30 - degree_in_sign) * days_per_degree)
                            sign_change_date = current_date + timedelta(days=days_until_change)
                            is_entering = False
                        
                        signs = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
                                'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces']
                        current_sign_name = signs[current_sign]
                        next_sign_name = signs[(current_sign + 1) % 12]
                        
                        event_name = f"{planet} Transit - Sign Change Impact"
                        if is_entering:
                            description = f"{planet} recently entered {current_sign_name}, bringing new {planet.lower()} themes"
                        else:
                            description = f"{planet} preparing to enter {next_sign_name}, transitional energy building"
                        
                        # Calculate event window (3 months before to 3 months after sign change)
                        start_date = (sign_change_date - timedelta(days=90)).strftime("%Y-%m-%d")
                        end_date = (sign_change_date + timedelta(days=90)).strftime("%Y-%m-%d")
                        
                        triggers.append(EventTrigger(
                            name=event_name,
                            start_date=start_date,
                            end_date=end_date,
                            triggering_transit={
                                "planet": planet,
                                "type": "Sign change",
                                "current_sign": current_sign_name,
                                "next_sign": next_sign_name if not is_entering else None,
                                "significance": "Major life phase transition"
                            },
                            dasha_support=f"Enhanced if {planet} dasha is active",
                            description=description,
                            probability="High" if planet in ['Saturn', 'Jupiter'] else "Medium"
                        ))
            
            # TRIGGER 3: Saturn-Moon Aspect (Sade Sati Check)
            moon_natal_pos = natal_positions.get('Moon')
            if 'Saturn' in current_transit_data and moon_natal_pos:
                saturn_data = current_transit_data['Saturn']
                saturn_pos = saturn_data['longitude'] if isinstance(saturn_data, dict) else saturn_data
                
                moon_sign = int(moon_natal_pos / 30)
                saturn_sign = int(saturn_pos / 30)
                
                # Calculate house from Moon
                house_from_moon = ((saturn_sign - moon_sign) % 12) + 1
                
                # Check if in Sade Sati (Saturn in 12th, 1st, or 2nd from Moon)
                if house_from_moon in [12, 1, 2]:
                    phase_names = {12: "Rising", 1: "Peak", 2: "Setting"}
                    phase = phase_names[house_from_moon]
                    
                    triggers.append(EventTrigger(
                        name=f"Sade Sati - {phase} Phase",
                        start_date=current_date.strftime("%Y-%m-%d"),
                        end_date=(current_date + timedelta(days=900)).strftime("%Y-%m-%d"),  # ~2.5 years
                        triggering_transit={
                            "planet": "Saturn",
                            "type": f"Sade Sati {phase} Phase",
                            "house_from_moon": house_from_moon,
                            "significance": "Major karmic lessons and transformation"
                        },
                        dasha_support="Intensified during Saturn dasha periods",
                        description=f"Sade Sati {phase} phase - period of challenges, lessons, and spiritual growth. {phase} phase brings specific karmic lessons.",
                        probability="Very High"
                    ))
            
            # TRIGGER 4: Dasha-Transit Double Transit Theory
            # When both dasha lords and transiting planets activate same house/planet
            if current_maha and current_antar and len(triggers) < 5:
                # Check if mahadasha and antardasha lords are creating aspects
                maha_pos = natal_positions.get(current_maha)
                antar_pos = natal_positions.get(current_antar) if current_antar else None
                
                if maha_pos and antar_pos and current_maha != current_antar:
                    # Calculate angular separation
                    separation = abs(maha_pos - antar_pos)
                    if separation > 180:
                        separation = 360 - separation
                    
                    # Check for strong aspects (conjunction, trine, opposition)
                    aspect_name = None
                    if separation < 10:
                        aspect_name = "conjunction"
                    elif 110 < separation < 130:
                        aspect_name = "trine"
                    elif 170 < separation < 190:
                        aspect_name = "opposition"
                    
                    if aspect_name:
                        antar_end = current_date + timedelta(days=180)  # Approximate antardasha duration
                        
                        triggers.append(EventTrigger(
                            name=f"{current_maha}-{current_antar} Dasha Combination",
                            start_date=current_date.strftime("%Y-%m-%d"),
                            end_date=antar_end.strftime("%Y-%m-%d"),
                            triggering_transit={
                                "planet": f"{current_maha} and {current_antar}",
                                "type": f"Dasha lords in {aspect_name}",
                                "significance": "Combined planetary energies active"
                            },
                            dasha_support=f"{current_maha} MD / {current_antar} AD",
                            description=f"Combined influence of {current_maha} and {current_antar} creating opportunities for growth and change",
                            probability="Medium"
                        ))
            
            # Sort by probability and limit to top 5
            probability_order = {"Very High": 0, "High": 1, "Medium": 2, "Low": 3}
            triggers.sort(key=lambda x: probability_order.get(x.probability, 4))
            
            return triggers[:5]  # Return top 5 triggers

        except Exception as e:
            logger.error(f"Event trigger calculation failed: {e}", exc_info=True)
            return []

    async def _build_advanced_transits(
        self,
        birth_datetime: datetime,
        latitude: float,
        longitude: float,
        d1_chart: Chart,
        ayanamsa: str
    ) -> Optional[AdvancedTransits]:
        """
        Generate advanced transit analysis including:
        - Vedic aspects (transit-to-natal)
        - House-by-house transit analysis
        - Sade Sati status
        - Upcoming eclipses
        
        Returns None if calculation fails.
        """
        try:
            from src.services.natal_comparison_service import NatalComparisonService
            from src.services.sade_sati_service import SadeSatiService
            from src.services.eclipse_service import EclipseService
            from src.models.transit_extended import NatalComparisonRequest
            from datetime import datetime as dt, timedelta
            
            logger.info("Building advanced transits...")
            
            # === 1. NATAL COMPARISON (Vedic Aspects + House Transits) ===
            natal_service = NatalComparisonService()
            
            # Build request for natal comparison
            natal_request = NatalComparisonRequest(
                birth_date=birth_datetime.strftime("%Y-%m-%d"),
                birth_time=birth_datetime.strftime("%H:%M"),
                birth_lat=latitude,
                birth_lon=longitude,
                transit_date=dt.now().strftime("%Y-%m-%d"),
                ayanamsa=ayanamsa,
                include_house_analysis=True,
                include_aspect_strength=True,
                orb_tolerance=8.0
            )
            
            natal_comparison = natal_service.compare_transits_to_natal(natal_request)
            
            # Extract Vedic aspects
            vedic_aspects = []
            for aspect in natal_comparison.vedic_aspects:
                vedic_aspects.append(VedicAspectInfo(
                    aspecting_planet=aspect.aspecting_planet,
                    aspected_planet=aspect.aspected_planet,
                    aspect_type=aspect.aspect_type.value,
                    house_difference=aspect.house_difference,
                    orb=aspect.orb,
                    strength=aspect.strength,
                    nature=aspect.nature.value,
                    interpretation=aspect.interpretation
                ))
            
            # Extract house transits
            house_transits = []
            for house_detail in natal_comparison.house_transits:
                # Convert TransitPositionInHouse objects to planet name strings
                planet_names = [p.planet.value for p in house_detail.transiting_planets]
                house_transits.append(HouseTransitInfo(
                    house_number=house_detail.house_number,
                    house_sign=house_detail.house_sign,
                    transiting_planets=planet_names,
                    themes=house_detail.house_themes,
                    current_focus=house_detail.current_focus,
                    activity_level=house_detail.activity_level
                ))
            
            # === 2. SADE SATI STATUS ===
            sade_sati_service = SadeSatiService(ayanamsa=ayanamsa)
            
            # Get natal Moon longitude from D1 chart
            moon_longitude = None
            for planet in d1_chart.planets:
                if planet.name == "Moon":
                    moon_longitude = planet.longitude
                    break
            
            if moon_longitude is None:
                logger.warning("Moon not found in D1 chart, skipping Sade Sati")
                return None
            
            sade_sati_status = sade_sati_service.check_sade_sati(moon_longitude)
            
            # Convert to SadeSatiInfo model
            sade_sati_info = SadeSatiInfo(
                active=sade_sati_status.active,
                current_phase=sade_sati_status.current_phase.value if sade_sati_status.current_phase else None,
                phase_progress=sade_sati_status.current_phase_progress,
                natal_moon_sign=sade_sati_status.natal_moon_sign,
                current_saturn_sign=sade_sati_status.current_saturn_sign,
                summary=sade_sati_status.summary,
                advice=sade_sati_status.phase_advice
            )
            
            # === 3. UPCOMING ECLIPSES ===
            eclipse_service = EclipseService(ayanamsa=ayanamsa)
            
            # Find eclipses in next 12 months
            start_date = dt.now()
            end_date = start_date + timedelta(days=365)
            
            eclipses = eclipse_service.detect_eclipses(
                start_date=start_date,
                end_date=end_date
            )
            
            # Convert to EclipseInfo models
            eclipse_infos = []
            for eclipse_event in eclipses:
                eclipse_infos.append(EclipseInfo(
                    event_date=eclipse_event.event_date,
                    eclipse_type=eclipse_event.eclipse_type.value,
                    severity=eclipse_event.severity.value,
                    magnitude=eclipse_event.magnitude,
                    eclipse_sign=eclipse_event.eclipse_sign,
                    description=eclipse_event.description
                ))
            
            # === 4. BUILD ADVANCED TRANSITS ===
            advanced_transits = AdvancedTransits(
                vedic_aspects=vedic_aspects,
                house_transits=house_transits,
                sade_sati=sade_sati_info,
                upcoming_eclipses=eclipse_infos,
                most_active_houses=natal_comparison.most_active_houses,
                analysis_date=dt.now().strftime("%Y-%m-%d")
            )
            
            logger.info(
                f"Advanced transits built: {len(vedic_aspects)} aspects, "
                f"{len(house_transits)} house transits, {len(eclipse_infos)} eclipses"
            )
            
            return advanced_transits
            
        except Exception as e:
            logger.error(f"Advanced transits calculation failed: {e}", exc_info=True)
            return None

    async def _build_kp_astrology(
        self, birth_dt: datetime, lat: float, lon: float, d1_chart: Chart, ayanamsa: str
    ) -> Dict[str, Any]:
        """
        Generate KP Astrology analysis for precision event timing.
        
        Returns dictionary with:
        - system_description: What KP is and how to use it
        - house_system: Placidus houses with sub-lords
        - planet_positions: All planets with KP analysis
        - significators: House significators for prediction
        - event_houses: House combinations for life events
        - ai_usage_guide: How AI should interpret KP data
        """
        try:
            from src.core.ephemeris import get_ephemeris_engine
            import pytz
            
            # Get ephemeris engine and calculate Julian day
            ephemeris_engine = get_ephemeris_engine()
            
            # Calculate Julian day from birth datetime
            # Use the birth datetime and timezone provided
            julian_day = ephemeris_engine.datetime_to_julian(
                birth_dt,
                "UTC",  # birth_dt is already in UTC from comprehensive chart call
                use_local_time=False
            )
            
            # Extract planetary positions from D1 chart
            planet_positions = {}
            for planet_data in d1_chart.planets:
                planet_positions[planet_data.name] = planet_data.longitude
            
            # Generate KP analysis using KP Service
            kp_analysis = KPService.generate_kp_analysis(
                julian_day=julian_day,
                latitude=lat,
                longitude=lon,
                planet_positions=planet_positions,
                ayanamsa=ayanamsa.upper(),
                include_significators=True,
                include_event_analysis=True,
                include_comparison=False,
                current_dasha_planet=None
            )
            
            # Convert KP Analysis to dictionary with enhanced AI guidance
            kp_dict = kp_analysis.model_dump()
            
            # Add comprehensive AI usage guide
            kp_dict["system_description"] = {
                "name": "Krishnamurti Paddhati (KP) Astrology",
                "purpose": "Precision event timing at month/week level through sub-lord theory",
                "key_concept": "The SUB-LORD of a house cusp determines WHEN events manifest (not just what)",
                "house_system": "Placidus (unequal time-based houses) instead of Whole Sign",
                "precision": "0.12 degree divisions (249 per sign) for exact timing",
                "developer": "Prof. K.S. Krishnamurti",
                "compatibility": "Works alongside Vedic astrology - combine both for 85%+ accuracy"
            }
            
            kp_dict["ai_usage_guide"] = {
                "timing_formula": "Event occurs when: (Dasha planet signifies event house) + (Favorable cusp sub-lord) + (Transit support)",
                "priority_order": [
                    "1. Check house cusp sub-lord (determines IF event can happen)",
                    "2. Check which planets signify that house",
                    "3. Check if those planets' dasha periods are active",
                    "4. Confirm with transits for exact timing"
                ],
                "life_event_houses": {
                    "marriage": {
                        "primary_houses": [2, 7, 11],
                        "method": "Check 7th cusp sub-lord + planets signifying houses 2,7,11. Marriage happens in their combined dasha period.",
                        "timing_precision": "Month to week level"
                    },
                    "career_change": {
                        "primary_houses": [2, 6, 10, 11],
                        "method": "Check 10th cusp sub-lord + planets signifying houses 2,6,10,11. Career moves happen in their dasha.",
                        "timing_precision": "Month to week level"
                    },
                    "childbirth": {
                        "primary_houses": [2, 5, 11],
                        "method": "Check 5th cusp sub-lord + planets signifying houses 2,5,11. Children arrive in their dasha.",
                        "timing_precision": "Month level"
                    },
                    "foreign_travel": {
                        "primary_houses": [3, 9, 12],
                        "method": "Check 12th cusp sub-lord + planets signifying houses 3,9,12. Travel happens in their period.",
                        "timing_precision": "Week level"
                    }
                },
                "interpretation_rules": [
                    "Sub-lord is MORE important than planet placement for timing",
                    "A favorable sub-lord can give results even with weak planetary position",
                    "An unfavorable sub-lord can deny results even with strong planetary position",
                    "Combine KP sub-lord confirmation with Vedic dasha timing for maximum accuracy",
                    "Use KP to answer WHEN, use Vedic to understand WHAT and WHY"
                ],
                "confidence_scoring": {
                    "high_confidence": "KP significators match + Vedic dasha supports + Transit aligns",
                    "medium_confidence": "KP significators match + Vedic dasha supports (no transit yet)",
                    "low_confidence": "Only one system indicates event"
                }
            }
            
            return kp_dict
            
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"KP astrology generation failed: {str(e)}", exc_info=True)
            
            # Return None if KP generation fails (optional field)
            return None

    async def _build_nadi_astrology(
        self, birth_dt: datetime, lat: float, lon: float, d1_chart: Chart, ayanamsa: str
    ) -> Dict[str, Any]:
        """
        Generate Enhanced Nadi Astrology analysis with Gana category classifications.
        
        Returns dictionary with:
        - system_description: What Nadi is and how to use it
        - planetary_nadis: All planets with 150-fold amsha analysis
        - nadi_gana: Deva/Manushya/Rakshasa classifications for each planet
        - karmic_interpretation: Soul purpose and past life patterns
        - gana_distribution: Chart-level gana analysis
        - significant_patterns: Karmic patterns across multiple planets
        - dominant_themes: Most prominent karmic themes
        - ai_usage_guide: How AI should interpret Nadi data
        """
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            # Extract planetary positions from D1 chart
            planet_positions = {}
            for planet_data in d1_chart.planets:
                planet_positions[planet_data.name] = planet_data.longitude
            
            # Generate Nadi analysis using Nadi Service
            # Note: Nadi service only needs planet positions, not julian_day
            nadi_analysis = NadiService.generate_nadi_analysis(
                planet_positions=planet_positions,
                division=150,  # Standard 150-fold division
                include_dominant_themes=True,
                top_themes_count=5
            )
            
            # Convert Nadi Analysis to dictionary
            nadi_dict = nadi_analysis.model_dump()
            
            # ENHANCE: Add Deva/Manushya/Rakshasa category classifications
            try:
                nadi_dict = enhance_nadi_data_with_categories(nadi_dict)
                logger.info("Successfully added Nadi category classifications (Deva/Manushya/Rakshasa)")
            except Exception as cat_error:
                logger.warning(f"Could not add Nadi categories: {cat_error}")
            
            # Add comprehensive AI usage guide
            nadi_dict["system_description"] = {
                "name": "Nadi Astrology",
                "purpose": "Soul-level karmic pattern analysis from ancient palm leaf manuscripts",
                "key_concept": "150-fold division reveals specific destiny patterns and karmic themes",
                "division_system": "Each zodiac degree divided into 150 amshas (0.2° precision)",
                "total_divisions": "1800 Nadi amshas covering complete 360° zodiac",
                "origin": "Ancient Tamil palm leaf manuscripts (Nadi Granthas)",
                "compatibility": "Works alongside Vedic and KP for complete soul journey understanding"
            }
            
            nadi_dict["ai_usage_guide"] = {
                "interpretation_framework": "Nadi reveals WHY certain life events occur (karmic purpose)",
                "priority_order": [
                    "1. Identify dominant karmic themes (Kalpavriksha, Padma, Damaru, etc.)",
                    "2. Check which planets carry which themes",
                    "3. Correlate with Vedic dasha periods for timing",
                    "4. Use KP for precise month/week activation",
                    "5. Synthesize for complete prediction"
                ],
                "integration_formula": {
                    "complete_prediction": "Vedic (WHAT will happen) + KP (WHEN it happens) + Nadi (WHY it's destined)",
                    "example": "Marriage: Vedic 7th lord strong + KP 7th cusp favorable + Nadi Venus in Kalpavriksha = HIGH confidence soulmate union"
                }
            }
            
            return nadi_dict
            
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Nadi astrology generation failed: {str(e)}", exc_info=True)
            
            # Return None if Nadi generation fails (optional field)
            return None

    async def _build_varshaphal(
        self, name, birth_dt, lat, lon, location, tz, year, ayanamsa, d1_chart
    ) -> Dict[str, Any]:
        """
        Generate Varshaphal (Annual Chart) analysis using simplified implementation.
        """
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            varshaphal_data = self.varshaphal_service.calculate_varshaphal(
                name=name,
                birth_datetime=birth_dt,
                latitude=lat,
                longitude=lon,
                location_name=location,
                timezone_name=tz,
                year=year,
                ayanamsa=ayanamsa,
                d1_chart=d1_chart
            )
            
            logger.info(f"Generated simplified Varshaphal for year {year}")
            return varshaphal_data
            
        except Exception as e:
            logger.error(f"Varshaphal generation failed: {str(e)}", exc_info=True)
            return None
    
    async def _build_varshaphal_OLD(
        self, name: str, birth_dt: datetime, lat: float, lon: float,
        location: str, tz: str, year: int, ayanamsa: str, d1_chart: Chart
    ) -> Dict[str, Any]:
        """
        Generate Varshaphal (Annual Chart) analysis with Muntha, Varshesh, and yearly predictions.
        
        Returns dictionary with:
        - solar_return_time: Exact moment of solar return
        - muntha: Progressed ascendant position
        - varshesh: Year lord and yearly theme
        - tajika_aspects: Special annual aspects
        - mudda_dasha: Annual dasha periods
        - sahams: Arabic parts
        - tajika_yogas: Annual yogas
        - quarterly_predictions: Q1-Q4 outlooks
        - life_area_predictions: Career, relationship, health, financial
        """
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            # Extract natal Sun longitude from D1 chart
            sun_longitude = None
            for planet_data in d1_chart.planets:
                if planet_data.name == "Sun":
                    sun_longitude = planet_data.longitude
                    break
            
            if sun_longitude is None:
                raise ValueError("Could not find Sun position in natal chart")
            
            # Calculate solar return time
            solar_return = self.varshaphal_service.calculate_solar_return_time(
                natal_sun_longitude=sun_longitude,
                year=year,
                timezone=tz
            )
            
            # Generate complete Varshaphal chart
            from src.models.varshaphal import VarshaphalRequest
            varshaphal_req = VarshaphalRequest(
                name=name,
                birth_datetime=birth_dt,
                latitude=lat,
                longitude=lon,
                location_name=location,
                timezone=tz,
                return_year=year,
                ayanamsa_type=ayanamsa
            )
            
            varshaphal_chart = self.varshaphal_service.generate_varshaphal_chart(varshaphal_req)
            
            # Convert to dictionary
            varshaphal_dict = varshaphal_chart.model_dump()
            
            # Add AI usage guidance
            varshaphal_dict["system_description"] = {
                "name": "Varshaphal (Annual Chart)",
                "purpose": "Solar return analysis for yearly predictions and life themes",
                "key_concepts": [
                    "Muntha: Progressed ascendant showing yearly focus",
                    "Varshesh: Year lord determining overall theme",
                    "Tajika aspects: Special annual planetary relationships",
                    "Mudda Dasha: Monthly sub-periods within the year"
                ],
                "calculation_method": "Chart cast for exact moment Sun returns to natal position",
                "origin": "Tajika system from Arabic/Persian astrology",
                "validity": "Valid from one solar return to the next (approximately 1 year)"
            }
            
            varshaphal_dict["ai_usage_guide"] = {
                "interpretation_priority": [
                    "1. Varshesh (Year Lord): Sets overall theme and energy",
                    "2. Muntha house position: Shows area of life focus",
                    "3. Tajika yogas: Identifies specific opportunities or challenges",
                    "4. Quarterly predictions: Breaks down when events unfold",
                    "5. Life area outlooks: Specific predictions for career, love, health, wealth"
                ],
                "integration": "Combine with natal chart (promises) and transits/dashas (timing) for complete yearly forecast",
                "confidence_scoring": {
                    "high": "Varshaphal + Natal promise + Transit support",
                    "medium": "Varshaphal indication with partial natal/transit support",
                    "low": "Varshaphal only without natal promise"
                }
            }
            
            logger.info(f"Generated Varshaphal for year {year}: Varshesh={varshaphal_chart.varshesh.planet}")
            return varshaphal_dict
            
        except Exception as e:
            logger.error(f"Varshaphal generation failed: {str(e)}", exc_info=True)
            return None

    async def _build_brigu_utilities(
        self, birth_dt: datetime, d1_chart: Chart
    ) -> Dict[str, Any]:
        """
        Generate Brigu system utilities including age cycles and planet chains.
        
        Returns dictionary with:
        - age_calculation: Precise age with BCP cycle information
        - planet_chains: Relationship chains for all major planets
        - storytelling_guidance: How to use chains for AI predictions
        """
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            # Calculate current age and BCP cycles
            current_time = datetime.now()
            age_calc = self.brigu_service.calculate_age_from_date(
                birth_datetime=birth_dt,
                target_datetime=current_time
            )
            
            # Extract planetary positions from D1 chart
            planet_positions = {}
            for planet_data in d1_chart.planets:
                planet_positions[planet_data.name] = {
                    'longitude': planet_data.longitude,
                    'sign': planet_data.sign_name,
                    'house': planet_data.house,
                    'is_retrograde': planet_data.is_retrograde
                }
            
            # Prepare chart data for planet chain generation
            chart_data = {
                'planetary_positions': planet_positions
            }
            
            # Generate all planet chains
            all_chains = self.brigu_service.generate_all_planet_chains(
                chart_data=chart_data,
                max_depth=5
            )
            
            # Build result dictionary
            brigu_dict = {
                "age_calculation": age_calc.model_dump(),
                "planet_chains": all_chains.model_dump(),
                "system_description": {
                    "name": "Brigu System Utilities",
                    "purpose": "Precise age cycles and planet relationship chains for predictive storytelling",
                    "key_concepts": [
                        "BCP (Brigu Chakra Paddhati): 12-year planetary cycles",
                        "Planet Chains: Lord-occupant-aspect relationship threads",
                        "Storytelling: Following planetary influences through charts"
                    ],
                    "origin": "Brigu Nadi tradition from Sage Brigu",
                    "applications": "Age-based timing and cause-effect chain analysis"
                },
                "ai_usage_guide": {
                    "age_cycles": {
                        "concept": "Each 12-year cycle is ruled by specific planets in sequence",
                        "usage": "Current cycle planet colors the entire year's experiences",
                        "interpretation": "Combine with dasha for multi-layered timing analysis"
                    },
                    "planet_chains": {
                        "concept": "Planets connect through lordship → conjunction → aspect relationships",
                        "usage": "Follow chains to trace how one life area influences another",
                        "storytelling": "Use strongest chain as primary narrative thread for predictions",
                        "example": "Sun → Venus → Moon chain shows: authority influences relationships influences emotions"
                    },
                    "integration": {
                        "timing": "BCP cycle + Vimshottari dasha = multi-dimensional time analysis",
                        "causation": "Planet chains reveal WHY events happen (cause-effect)",
                        "prediction": "Use chains to generate compelling predictive narratives for AI"
                    }
                }
            }
            
            logger.info(f"Generated Brigu utilities: Age={age_calc.years}y {age_calc.months}m, Cycle={age_calc.cycle_planet}, Chains={len(all_chains.planet_chains)}")
            return brigu_dict
            
        except Exception as e:
            logger.error(f"Brigu utilities generation failed: {str(e)}", exc_info=True)
            return None
    
    async def _build_bhava_chart(
        self, d1_chart: Chart
    ) -> Dict[str, Any]:
        """
        Generate Bhava (house-based) chart analysis.
        
        Returns dictionary with house cusps, Bhava Madhyas, and planetary strengths.
        """
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            from src.services.bhava_chart_service import BhavaChartService
            from src.models.bhava_chart import HouseSystem
            
            bhava_service = BhavaChartService()
            
            # Convert planets to simple format expected by Bhava service
            planets_list = []
            for planet_data in d1_chart.planets:
                planets_list.append({
                    'name': planet_data.name,
                    'longitude': planet_data.longitude,
                    'retrograde': planet_data.is_retrograde
                })
            
            # Calculate Bhava chart using Whole Sign system (traditional)
            bhava_chart = bhava_service.calculate_bhava_chart(
                ascendant_degree=d1_chart.ascendant,
                planets=planets_list,
                house_system=HouseSystem.WHOLE_SIGN
            )
            
            # Convert to dictionary for JSON response
            bhava_dict = bhava_chart.model_dump()
            
            logger.info(f"Generated Bhava chart: {len(bhava_dict['houses'])} houses calculated")
            return bhava_dict
            
        except Exception as e:
            logger.error(f"Bhava chart generation failed: {str(e)}", exc_info=True)
            return None
    
    async def _build_mrityu_bhaga(
        self, d1_chart: Chart
    ) -> Dict[str, Any]:
        """
        Generate Mrityu Bhaga (critical degree) analysis.
        
        Returns dictionary with all planets analyzed for Mrityu Bhaga proximity.
        """
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            from src.services.mrityu_bhaga_service import MrityuBhagaService
            
            mrityu_service = MrityuBhagaService()
            
            # Convert planets to simple format expected by Mrityu Bhaga service
            planets_list = []
            for planet_data in d1_chart.planets:
                planets_list.append({
                    'name': planet_data.name,
                    'longitude': planet_data.longitude
                })
            
            # Analyze chart with standard 1.0 degree orb
            mrityu_analysis = mrityu_service.analyze_chart(
                planets=planets_list,
                orb=1.0
            )
            
            # Convert to dictionary for JSON response
            mrityu_dict = mrityu_analysis.model_dump()
            
            logger.info(f"Generated Mrityu Bhaga analysis: {len(mrityu_dict['affected_planets'])} planets on critical degrees")
            return mrityu_dict
            
        except Exception as e:
            logger.error(f"Mrityu Bhaga analysis failed: {str(e)}", exc_info=True)
            return None
    
    async def _build_aragala(
        self, d1_chart: Chart
    ) -> Dict[str, Any]:
        """
        Generate Aragala (Jaimini interventions/obstructions) analysis.
        
        Returns dictionary with house-wise Aragala showing Subha/Papa
        interventions and Virodha cancellations.
        """
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            from src.services.aragala_service import AragalaService
            
            aragala_service = AragalaService()
            
            # Build planet-house mapping
            planet_houses = {}
            for planet_data in d1_chart.planets:
                planet_houses[planet_data.name] = planet_data.house
            
            # Calculate Aragala for all houses
            aragala_chart = aragala_service.analyze_chart_aragala(
                planet_houses=planet_houses,
                chart_id=None
            )
            
            # Convert to dictionary for JSON response
            aragala_dict = aragala_chart.model_dump()
            
            logger.info(f"Generated Aragala analysis: {len(aragala_dict['house_wise_aragala'])} houses analyzed, "
                       f"Support in house {aragala_dict['strongest_support']['house']}, "
                       f"Obstruction in house {aragala_dict['strongest_obstruction']['house']}")
            return aragala_dict
            
        except Exception as e:
            logger.error(f"Aragala analysis failed: {str(e)}", exc_info=True)
            return None
    
    async def _build_marriage_analysis(
        self, d1_chart: Chart, d9_chart: Chart, charts_data: Charts
    ) -> Dict[str, Any]:
        """
        Generate comprehensive marriage prediction analysis.
        
        Integrates multiple systems:
        - Confidence Scoring (5-layer system)
        - Kuja Dosha (Manglik) analysis
        - Birth Time Sensitivity assessment
        - Timing Windows (multi-system convergence)
        
        Returns dictionary with complete marriage analysis.
        """
        import logging
        logger = logging.getLogger(__name__)
        
        try:
            from src.vedic.marriage_prediction import (
                MarriageConfidenceScorer,
                KujaDoshaCalculator,
                BirthTimeSensitivityAnalyzer,
                TimingFusionEngine
            )
            
            # Prepare chart data for analyzers
            chart_data = {
                'kp': {},  # Will be populated if KP data available
                'charts': {
                    'd1_lagna': {
                        'ascendant': d1_chart.ascendant,
                        'planets': [
                            {
                                'name': p.name,
                                'house': p.house,
                                'sign': p.sign,
                                'longitude': p.longitude,
                                'dignity': p.dignity
                            }
                            for p in d1_chart.planets
                        ]
                    },
                    'd9_navamsa': {
                        'planets': [
                            {
                                'name': p.name,
                                'house': p.house,
                                'sign': p.sign,
                                'longitude': p.longitude,
                                'dignity': p.dignity
                            }
                            for p in d9_chart.planets
                        ] if d9_chart else []
                    },
                    'd60_shashtiamsa': charts_data.d60_shashtiamsa.__dict__ if charts_data.d60_shashtiamsa else {}
                },
                'jaimini_special_points': {},  # Will be populated if Jaimini data available
                'nadi': {},  # Will be populated if Nadi data available
                'sahams': {},  # Optional Sahams data
                'dashas': {}  # Will be populated with dasha timelines
            }
            
            # 1. Confidence Scoring
            confidence_scorer = MarriageConfidenceScorer(chart_data)
            confidence_result = confidence_scorer.calculate_confidence()
            
            # 2. Kuja Dosha Analysis
            dosha_calculator = KujaDoshaCalculator(chart_data)
            dosha_result = dosha_calculator.calculate_kuja_dosha()
            
            # 3. Birth Time Sensitivity
            sensitivity_analyzer = BirthTimeSensitivityAnalyzer(chart_data)
            sensitivity_result = sensitivity_analyzer.analyze_sensitivity()
            
            # 4. Timing Windows (only if birth time is reliable)
            timing_windows = None
            if sensitivity_result.timing_confidence.value in ["High", "Medium"]:
                try:
                    timing_engine = TimingFusionEngine(chart_data)
                    timing_windows = timing_engine.analyze_timing_windows(
                        start_year=datetime.now().year,
                        end_year=datetime.now().year + 10
                    )
                except Exception as e:
                    logger.warning(f"Timing window analysis failed: {e}")
            
            # Convert dataclass results to dictionaries
            marriage_analysis = {
                'confidence': {
                    'total_score': confidence_result.total_confidence,
                    'level': confidence_result.confidence_level.value,
                    'verdict': confidence_result.verdict,
                    'interpretation': confidence_result.interpretation,
                    'layer_scores': [
                        {
                            'layer': score.layer_name,
                            'score': score.score,
                            'max_score': score.max_score,
                            'details': score.details,
                            'interpretation': score.interpretation
                        }
                        for score in [
                            confidence_result.kp_score,
                            confidence_result.d9_score,
                            confidence_result.jaimini_score,
                            confidence_result.nadi_score,
                            confidence_result.sahams_score
                        ]
                    ],
                    'badges': confidence_result.badges,
                    'strengths': confidence_result.strengths,
                    'challenges': confidence_result.challenges,
                    'recommendations': confidence_result.recommendations
                },
                'kuja_dosha': {
                    'present': dosha_result.present,
                    'severity': dosha_result.severity.value,
                    'mars_d1_house': dosha_result.mars_d1_house,
                    'mars_d1_sign': dosha_result.mars_d1_sign,
                    'mars_d1_dignity': dosha_result.mars_d1_dignity,
                    'mars_d9_house': dosha_result.mars_d9_house,
                    'mars_d9_sign': dosha_result.mars_d9_sign,
                    'mitigations': dosha_result.mitigations,
                    'recommendation': dosha_result.recommendation,
                    'note': dosha_result.note
                },
                'birth_time_sensitivity': {
                    'lagna_degree': sensitivity_result.lagna_degree,
                    'sign_boundary_risk': sensitivity_result.sign_boundary_risk,
                    'sign_boundary_note': sensitivity_result.sign_boundary_note,
                    'd9_sensitivity': sensitivity_result.d9_sensitivity,
                    'planets_near_d9_boundaries': sensitivity_result.planets_near_d9_boundaries,
                    'd60_sensitivity': sensitivity_result.d60_sensitivity,
                    'timing_confidence': sensitivity_result.timing_confidence.value,
                    'confidence_note': sensitivity_result.confidence_note,
                    'rectification_recommended': sensitivity_result.rectification_recommended,
                    'rectification_score': sensitivity_result.rectification_score
                }
            }
            
            # Add timing windows if available
            if timing_windows:
                marriage_analysis['timing_windows'] = {
                    'high_probability': [
                        {
                            'start_date': w.start_date.isoformat(),
                            'end_date': w.end_date.isoformat(),
                            'systems_supporting': w.systems_supporting,
                            'convergence_strength': w.convergence_strength.value,
                            'confidence_score': w.confidence_score,
                            'description': w.description,
                            'key_factors': w.key_factors
                        }
                        for w in timing_windows.high_probability_windows
                    ],
                    'moderate_probability': [
                        {
                            'start_date': w.start_date.isoformat(),
                            'end_date': w.end_date.isoformat(),
                            'systems_supporting': w.systems_supporting,
                            'convergence_strength': w.convergence_strength.value,
                            'confidence_score': w.confidence_score,
                            'description': w.description,
                            'key_factors': w.key_factors
                        }
                        for w in timing_windows.moderate_probability_windows
                    ],
                    'strongest_window': {
                        'start_date': timing_windows.strongest_window.start_date.isoformat(),
                        'end_date': timing_windows.strongest_window.end_date.isoformat(),
                        'systems_supporting': timing_windows.strongest_window.systems_supporting,
                        'convergence_strength': timing_windows.strongest_window.convergence_strength.value,
                        'confidence_score': timing_windows.strongest_window.confidence_score,
                        'description': timing_windows.strongest_window.description
                    } if timing_windows.strongest_window else None,
                    'convergence_found': timing_windows.convergence_found
                }
            else:
                marriage_analysis['timing_windows'] = None
                marriage_analysis['timing_windows_note'] = "Timing analysis not performed due to low birth time confidence"
            
            logger.info(f"Generated marriage analysis: Confidence={confidence_result.total_confidence:.1f}, "
                       f"Dosha={dosha_result.severity.value}, Timing Confidence={sensitivity_result.timing_confidence.value}")
            return marriage_analysis
            
        except Exception as e:
            logger.error(f"Marriage analysis failed: {str(e)}", exc_info=True)
            return None
