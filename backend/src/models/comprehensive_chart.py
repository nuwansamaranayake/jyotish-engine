from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime, date

# =============  METADATA  =============
class Coordinates(BaseModel):
    lat: float = Field(description="Latitude in decimal degrees")
    lon: float = Field(description="Longitude in decimal degrees")

class BirthInfo(BaseModel):
    date: str = Field(description="Birth date in YYYY-MM-DD format")
    time: str = Field(description="Birth time in HH:MM format")
    timezone: str = Field(description="Timezone offset like +05:30 or IANA name")
    location_text: str = Field(description="Human-readable location name")
    coordinates: Coordinates

class Metadata(BaseModel):
    name: str = Field(description="Full name of the person")
    birth: BirthInfo
    calculated_on: str = Field(description="Date when chart was calculated")
    ayanamsha: str = Field(default="lahiri", description="Ayanamsha system used")
    software: str = Field(default="Custom Vedic Astro Engine")

# =============  CHARTS  =============
class NakshatraInfo(BaseModel):
    """Nakshatra (lunar mansion) information."""
    number: int = Field(ge=1, le=27, description="Nakshatra number 1-27")
    name: str = Field(description="Nakshatra name")
    pada: int = Field(ge=1, le=4, description="Pada 1-4")

class PlanetInChart(BaseModel):
    # NEW FIELDS (Primary)
    name: str = Field(description="Planet name (new standard field)")
    
    # DEPRECATED FIELD (Backward compatibility)
    planet: str = Field(description="DEPRECATED: Use 'name' instead. Kept for backward compatibility.")
    
    longitude: float = Field(description="Absolute longitude 0-360")
    longitude_in_rashi: float = Field(description="Degrees within the sign (0-30)")
    
    # DEPRECATED FIELD (Backward compatibility)
    sign: str = Field(description="DEPRECATED: Use 'sign_name' instead. Kept for backward compatibility.")
    
    # NEW FIELDS
    sign_name: str = Field(description="Zodiac sign name")
    sign_index: int = Field(ge=1, le=12, description="Sign number 1-12 (Aries=1, Pisces=12)")
    
    house: int = Field(description="House number 1-12")
    
    # RESTRUCTURED FIELD
    nakshatra: NakshatraInfo = Field(description="Nakshatra details with number, name, and pada")
    
    is_retrograde: bool
    dignity: str = Field(description="Exalted/Own/Debilitated/Neutral")

class HouseInfo(BaseModel):
    house: int
    sign: str
    cusp_longitude: float
    lord: str = Field(description="Ruling planet of the house")
    planets: List[str] = Field(description="Planets in this house")

class Chart(BaseModel):
    type: str = Field(description="Chart type: D1, D9, etc.")
    description: str = Field(description="What this chart represents")
    planets: List[PlanetInChart]
    houses: List[HouseInfo]
    ascendant: float = Field(description="Ascendant degree")
    ascendant_sign: str

# =============  KARAKAMSHA  =============
class KarakamshaLagna(BaseModel):
    """Karakamsha Lagna (ascendant) information."""
    sign_number: int = Field(description="Sign number 1-12")
    sign_name: str = Field(description="Sign name")
    longitude: float = Field(description="Longitude of the sign start")

class AtmakarakaInfo(BaseModel):
    """Atmakaraka (soul significator) information."""
    planet: str = Field(description="Planet with highest degree")
    longitude: float = Field(description="Absolute longitude in D1")
    degree_in_sign: float = Field(description="Degree within sign (0-30)")
    rashi: str = Field(description="Sign in D1")
    nakshatra: str = Field(description="Nakshatra in D1")

class CharakarakaInfo(BaseModel):
    """Individual Charakaraka (Jaimini significator) information."""
    planet: str
    degree_in_sign: float
    longitude: float

class KarakamshaPlanetPosition(BaseModel):
    """Planet position in Karakamsha chart."""
    planet: str
    original_d1_longitude: float = Field(description="Original D1 longitude")
    original_d1_rashi: str = Field(description="Original D1 sign")
    d9_longitude: float = Field(description="D9 longitude")
    d9_rashi_number: int = Field(description="D9 sign number")
    d9_rashi_name: str = Field(description="D9 sign name")
    d9_degrees_in_rashi: float = Field(description="Degrees within D9 sign")
    house_from_karakamsha: int = Field(description="House from Karakamsha lagna (1-12)")
    is_retrograde: bool

class KarakamshaChart(BaseModel):
    """Complete Karakamsha Chart - Soul's purpose chart."""
    chart_name: str = Field(default="Karakamsha")
    full_name: str = Field(default="Karakamsha Chart")
    description: str = Field(
        default="Soul's purpose chart based on Atmakaraka's D9 position. "
        "Shows deeper karmic patterns and spiritual evolution."
    )
    division: str = Field(default="Special")
    karakamsha_lagna: KarakamshaLagna = Field(description="Karakamsha Lagna (Atmakaraka's D9 sign)")
    atmakaraka: AtmakarakaInfo = Field(description="Atmakaraka (highest degree planet)")
    charakarakas: Dict[str, CharakarakaInfo] = Field(
        description="All Jaimini Charakarakas (Atmakaraka, Amatyakaraka, etc.)"
    )
    planetary_positions: Dict[str, KarakamshaPlanetPosition] = Field(
        description="All planets positioned relative to Karakamsha Lagna"
    )

class Charts(BaseModel):
    # PRIMARY CHARTS (Always included)
    d1_lagna: Chart = Field(description="Main birth chart (D1) - overall life themes, personality, health")
    d3_drekkana: Optional[Chart] = Field(None, description="D3 - Siblings, courage, early efforts")
    d6_shashtamsa: Optional[Chart] = Field(None, description="D6 - Health, enemies, diseases, service")
    d7_saptamsa: Optional[Chart] = Field(None, description="D7 - Children, creativity, progeny")
    d9_navamsa: Chart = Field(description="D9 - Marriage, spouse, spirituality, dharma, fortune")
    d10_dasamsa: Chart = Field(description="D10 - Career, profession, status, authority")
    d12_dwadasamsa: Optional[Chart] = Field(None, description="D12 - Parents, ancestry, past life karma")
    d16_shodasamsa: Optional[Chart] = Field(None, description="D16 - Vehicles, conveyances, comforts, luxuries")
    d20_vimshamsa: Optional[Chart] = Field(None, description="D20 - Spiritual development, religious pursuits, worship")
    d24_chaturvimshamsa: Optional[Chart] = Field(None, description="D24 - Education, learning, knowledge acquisition")
    d27_nakshatramsa: Optional[Chart] = Field(None, description="D27 - Strengths, weaknesses, hidden traits")
    d30_trimsamsa: Optional[Chart] = Field(None, description="D30 - Hidden suffering, diseases, enemies, debts, legal issues")
    d60_shashtiamsa: Optional[Chart] = Field(None, description="D60 - Master chart, past life karma, overall destiny")
    
    # SPECIAL CHARTS
    karakamsha: Optional[KarakamshaChart] = Field(
        None,
        description="Karakamsha chart - Soul's purpose based on Atmakaraka's D9 position"
    )
    
    # DEPRECATED - Use individual fields above
    other_vargas: Optional[Dict[str, Chart]] = Field(
        default=None,
        description="DEPRECATED: Additional divisional charts now have dedicated fields. Use specific d{N} fields instead."
    )

# =============  SHADBALA  =============
class ShadbalaBreakdown(BaseModel):
    sthana_bala: float = Field(description="Positional strength")
    dig_bala: float = Field(description="Directional strength")
    kala_bala: float = Field(description="Temporal strength")
    chesta_bala: float = Field(description="Motional strength")
    naisargika_bala: float = Field(description="Natural strength")
    drik_bala: float = Field(description="Aspectual strength")

class PlanetStrength(BaseModel):
    planet: str
    total_strength: float = Field(description="Total Shadbala in Rupas (0-12 scale)")
    required_strength: float = Field(description="Minimum required strength for this planet in Rupas")
    strength_ratio: float = Field(description="Actual/Required ratio (>1.0 = strong, <1.0 = weak)")
    breakdown: ShadbalaBreakdown
    strength_level: str = Field(description="Text label: Very Strong/Strong/Moderate/Weak")
    interpretation: Optional[str] = Field(
        None,
        deprecated=True,
        description="⚠️ DEPRECATED: Interpretation moved to AMK modules. Use strength_level and strength_ratio for data."
    )

class Shadbala(BaseModel):
    planets: List[PlanetStrength]
    # Required strength values (in Rupas) for reference
    required_strengths: Dict[str, float] = Field(
        default={
            "Sun": 5.0,
            "Moon": 6.0,
            "Mars": 5.0,
            "Mercury": 7.0,
            "Jupiter": 6.5,
            "Venus": 5.5,
            "Saturn": 5.0
        },
        description="Minimum required Shadbala for each planet in Rupas"
    )

# =============  ASHTAKAVARGA  =============
class HouseScore(BaseModel):
    house: int
    score: int = Field(description="Benefic points (bindus) for this house")
    strength: str = Field(description="Strength rating: Excellent/Very Good/Good/Moderate/Weak")
    interpretation: Optional[str] = Field(
        None,
        deprecated=True,
        description="⚠️ DEPRECATED: Interpretation moved to AMK modules. Use score and strength for data."
    )

class BhinnaAshtakavarga(BaseModel):
    """Individual planet's Ashtakavarga contribution."""
    planet: str
    house_scores: Dict[int, int] = Field(description="House number to score mapping (1-12)")
    total_bindus: int = Field(description="Total benefic points for this planet")
    planet_house: int = Field(description="House where planet is placed")
    standard_bindus: int = Field(description="Standard expected bindus for this planet")
    percentage: float = Field(description="Actual/Standard percentage")
    strength_level: str = Field(description="Strong/Moderate/Weak")

class TransitScore(BaseModel):
    """Transit prediction for a house."""
    house: int
    score: int
    transit_result: str = Field(description="Favorable/Moderate/Challenging")
    recommendation: str = Field(description="Guidance for transits through this house")

class StrongestHouse(BaseModel):
    """Information about strongest houses."""
    house: int
    score: int
    meaning: str = Field(description="What this house signifies")

class WeakestHouse(BaseModel):
    """Information about weakest houses."""
    house: int
    score: int
    meaning: str = Field(description="What this house signifies")
    recommendation: str = Field(description="How to strengthen this area")

class PlanetaryStrengthAshtakavarga(BaseModel):
    """Planet strength analysis in Ashtakavarga."""
    planet: str
    total_bindus: int
    standard: int
    percentage: float
    strength: str = Field(description="Strong/Moderate/Weak")

class AshtakavargaInterpretations(BaseModel):
    """Comprehensive interpretations of Ashtakavarga."""
    overall: str = Field(description="Overall chart strength assessment")
    strongest_houses: List[StrongestHouse]
    weakest_houses: List[WeakestHouse]
    planetary_strength: Dict[str, PlanetaryStrengthAshtakavarga]

class SarvashtakavargaData(BaseModel):
    """Complete Sarvashtakavarga (combined points)."""
    house_scores: Dict[int, int] = Field(description="Combined scores for each house (1-12)")
    total_bindus: int = Field(description="Total benefic points in chart")
    house_interpretations: Optional[Dict[int, Dict[str, Any]]] = Field(
        None,
        deprecated=True,
        description="⚠️ DEPRECATED: Interpretations moved to AMK modules. Use house_scores for data."
    )

class Ashtakavarga(BaseModel):
    """Complete Ashtakavarga system with Bhinna and Sarva."""
    bhinna_ashtakavarga: Dict[str, BhinnaAshtakavarga] = Field(
        description="Individual planet contributions (Sun through Saturn)"
    )
    sarvashtakavarga: SarvashtakavargaData = Field(
        description="Combined Sarvashtakavarga - total from all planets"
    )
    interpretations: Optional[AshtakavargaInterpretations] = Field(
        None,
        deprecated=True,
        description="⚠️ DEPRECATED: Interpretations moved to AMK modules. Use bhinna_ashtakavarga and sarvashtakavarga for data."
    )
    transit_scores: Dict[int, TransitScore] = Field(
        description="Transit predictions for each house"
    )

# =============  DASHAS  =============

# Vimshottari Dasha Models
class DashaPeriod(BaseModel):
    """Basic dasha period with planet/sign, start/end dates, and duration."""
    planet: Optional[str] = Field(None, description="Ruling planet for Vimshottari/Yogini")
    sign: Optional[str] = Field(None, description="Ruling sign for Chara Dasha")
    start_date: str = Field(description="Start date in ISO format (YYYY-MM-DD)")
    end_date: str = Field(description="End date in ISO format (YYYY-MM-DD)")
    duration_years: float = Field(description="Duration in years")
    is_balance: Optional[bool] = Field(None, description="Whether this is the balance period at birth")

class PratyandarDasha(BaseModel):
    """Pratyantardasha (sub-sub-period) within Antardasha."""
    planet: str
    start_date: str
    end_date: str
    duration_years: float
    duration_days: int

class SookshmaDasha(BaseModel):
    """Sookshma dasha (4th level) within Pratyantardasha."""
    planet: str
    start_date: str
    end_date: str
    duration_years: float
    duration_days: float
    duration_hours: float

class PranaDasha(BaseModel):
    """Prana dasha (5th level) within Sookshma dasha."""
    planet: str
    start_date: str
    end_date: str
    duration_years: float
    duration_days: float
    duration_hours: float
    duration_minutes: float

class AntarDasha(BaseModel):
    """Antardasha (sub-period) within Mahadasha."""
    planet: str
    start_date: str
    end_date: str
    duration_years: float
    duration_days: int
    pratyantar_dashas: Optional[List[PratyandarDasha]] = Field(
        None, description="Pratyantardasha periods within this Antardasha"
    )

class MahaDasha(BaseModel):
    """Mahadasha (major period) in Vimshottari system."""
    planet: str
    start_date: str
    end_date: str
    duration_years: float
    is_balance: bool = Field(description="Whether this is the balance period at birth")
    antardashas: Optional[List[AntarDasha]] = Field(
        None, description="Antardasha periods within this Mahadasha"
    )

class CurrentVimshottariDasha(BaseModel):
    """Currently running Vimshottari dasha at all levels."""
    mahadasha: MahaDasha = Field(description="Current Mahadasha")
    antardasha: Optional[AntarDasha] = Field(None, description="Current Antardasha")
    pratyantardasha: Optional[PratyandarDasha] = Field(None, description="Current Pratyantardasha")
    sookshma: Optional[SookshmaDasha] = Field(None, description="Current Sookshma dasha")
    prana: Optional[PranaDasha] = Field(None, description="Current Prana dasha")
    as_of_date: str = Field(description="Date for which current dasha was calculated")

class VimshottariDasha(BaseModel):
    """Complete Vimshottari Dasha system - 120-year Moon-based cycle."""
    moon_nakshatra: int = Field(description="Moon's nakshatra number (1-27) at birth")
    starting_dasha_lord: str = Field(description="Planet ruling the dasha at birth")
    balance_years: float = Field(description="Remaining years of starting dasha at birth")
    current: CurrentVimshottariDasha = Field(description="Currently running dashas at all levels")
    mahadasha_timeline: List[MahaDasha] = Field(
        description="Complete timeline of Mahadashas (usually 9 periods for full cycle)"
    )
    complete_tree: Optional[List[MahaDasha]] = Field(
        None, 
        description="Complete nested tree with Maha->Antar->Pratyantar for multiple Mahadashas"
    )
    full_timeline: Optional[List[MahaDasha]] = Field(
        None,
        description="NEW: Complete 120-year timeline with 3 levels (Maha/Antar/Pratyantar) for marriage predictions. "
        "Includes all periods in one continuous timeline. Use this for comprehensive timing analysis."
    )

# Yogini Dasha Models
class YoginiSubPeriod(BaseModel):
    """Sub-period within a Yogini dasha."""
    yogini: str = Field(description="Name of the Yogini")
    planet: str = Field(description="Ruling planet")
    start_date: str
    end_date: str
    duration_years: float
    duration_days: int

class YoginiMainPeriod(BaseModel):
    """Main Yogini dasha period."""
    yogini: str = Field(description="Name of the Yogini")
    planet: str = Field(description="Ruling planet")
    start_date: str
    end_date: str
    duration_years: float
    is_balance: bool = Field(description="Whether this is the balance period at birth")
    sub_periods: Optional[List[YoginiSubPeriod]] = Field(
        None, description="Sub-periods within this Yogini dasha"
    )

class CurrentYoginiDasha(BaseModel):
    """Currently running Yogini dasha."""
    main_dasha: YoginiMainPeriod = Field(description="Current main Yogini dasha")
    sub_period: Optional[YoginiSubPeriod] = Field(None, description="Current sub-period")
    as_of_date: str = Field(description="Date for which current dasha was calculated")

class YoginiDasha(BaseModel):
    """Complete Yogini Dasha system - 36-year cycle with 8 Yoginis."""
    moon_nakshatra: int = Field(description="Moon's nakshatra number (1-27) at birth")
    starting_yogini: str = Field(description="Name of starting Yogini at birth")
    starting_planet: str = Field(description="Planet ruling the starting Yogini")
    balance_years: float = Field(description="Remaining years of starting Yogini dasha at birth")
    current: CurrentYoginiDasha = Field(description="Currently running Yogini dasha")
    timeline: List[YoginiMainPeriod] = Field(
        description="Complete timeline of Yogini dashas (8 periods per cycle)"
    )
    full_timeline: Optional[List[YoginiMainPeriod]] = Field(
        None,
        description="NEW: Complete timeline with sub-periods for marriage timing analysis"
    )

# Chara Dasha Models
class CharaSubDasha(BaseModel):
    """Sub-dasha within a Chara dasha (Antara)."""
    sign: str = Field(description="Zodiac sign")
    sign_number: int = Field(description="Sign number (1-12)")
    start_date: str
    end_date: str
    duration_months: float
    duration_days: int

class CharaMainDasha(BaseModel):
    """Main Chara dasha period (sign-based)."""
    sign: str = Field(description="Zodiac sign ruling this period")
    sign_number: int = Field(description="Sign number (1-12)")
    start_date: str
    end_date: str
    duration_years: int
    cycle: int = Field(description="Cycle number")
    sub_dashas: Optional[List[CharaSubDasha]] = Field(
        None, description="Sub-dashas within this main dasha"
    )

class CurrentCharaDasha(BaseModel):
    """Currently running Chara dasha."""
    main_dasha: CharaMainDasha = Field(description="Current main sign dasha")
    sub_dasha: Optional[CharaSubDasha] = Field(None, description="Current sub-dasha")
    as_of_date: str = Field(description="Date for which current dasha was calculated")

class CharaDasha(BaseModel):
    """Complete Chara (Jaimini) Dasha system - sign-based variable duration."""
    starting_sign: str = Field(description="Starting sign (stronger of Ascendant or 7th house)")
    direction: str = Field(description="Direction: 'Forward' or 'Reverse'")
    current: CurrentCharaDasha = Field(description="Currently running Chara dasha")
    timeline: List[CharaMainDasha] = Field(
        description="Complete timeline of sign dashas (typically 12 signs per cycle)"
    )
    full_timeline: Optional[List[CharaMainDasha]] = Field(
        None,
        description="NEW: Complete timeline with sub-dashas for marriage timing analysis"
    )

# KCD (Kaal Chakra Dasha) Models
class KCDSubDasha(BaseModel):
    """Sub-dasha within a KCD main dasha."""
    sign: str = Field(description="Zodiac sign")
    sign_number: int = Field(description="Sign number (1-12)")
    start_date: str
    end_date: str
    duration_days: int

class KCDMainDasha(BaseModel):
    """Main KCD dasha period (sign-based, 9-sign cycle)."""
    sign: str = Field(description="Zodiac sign ruling this period")
    sign_number: int = Field(description="Sign number (1-12)")
    start_date: str
    end_date: str
    duration_years: float
    is_deha: bool = Field(description="Whether this sign is the Deha (body) sign")
    is_jeeva: bool = Field(description="Whether this sign is the Jeeva (soul) sign")
    cycle: int = Field(description="Cycle number")
    sub_dashas: Optional[List[KCDSubDasha]] = Field(
        None, description="Sub-dashas within this main dasha"
    )

class CurrentKCDDasha(BaseModel):
    """Currently running KCD dasha."""
    main_dasha: Optional[KCDMainDasha] = Field(None, description="Current main sign dasha")
    sub_dasha: Optional[KCDSubDasha] = Field(None, description="Current sub-dasha")
    as_of_date: str = Field(description="Date for which current dasha was calculated")

class KaalChakraDasha(BaseModel):
    """Complete Kaal Chakra Dasha system — nakshatra-navamsa based sign dasha (BPHS Ch.46)."""
    moon_nakshatra: int = Field(description="Moon's nakshatra number (1-27)")
    moon_pada: int = Field(description="Moon's pada (1-4)")
    chakra_group: str = Field(description="Chakra group: aswini, bharani, rohini, mrigasira")
    is_savya: bool = Field(description="True for Savya (forward), False for Apsavya (reverse)")
    group: str = Field(description="'Savya' or 'Apsavya'")
    starting_sign: str = Field(description="First sign in the dasha sequence")
    balance_years: float = Field(description="Remaining years of starting dasha at birth")
    deha_sign: str = Field(description="Deha (body) sign name")
    deha_sign_number: int = Field(description="Deha sign number (1-12)")
    jeeva_sign: str = Field(description="Jeeva (soul) sign name")
    jeeva_sign_number: int = Field(description="Jeeva sign number (1-12)")
    current: CurrentKCDDasha = Field(description="Currently running KCD dasha")
    timeline: List[KCDMainDasha] = Field(description="Complete timeline of sign dashas")

# Combined Dasha Container
class Dasha(BaseModel):
    """Complete dasha systems for the chart."""
    vimshottari: VimshottariDasha = Field(description="Moon-based 120-year Vimshottari cycle with 5 levels")
    yogini: Optional[YoginiDasha] = Field(None, description="36-year Yogini energy pattern dasha")
    chara: Optional[CharaDasha] = Field(None, description="Sign-based Jaimini Chara dasha")
    kaal_chakra: Optional[KaalChakraDasha] = Field(None, description="Nakshatra-navamsa based Kaal Chakra Dasha (BPHS Ch.46)")

# =============  PANCHANGA  =============
class TithiInfo(BaseModel):
    """Detailed Tithi information."""
    number: int = Field(ge=1, le=30, description="Tithi number 1-30")
    name: str = Field(description="Tithi name")
    paksha: str = Field(description="Paksha: Shukla (Bright) or Krishna (Dark)")
    paksha_english: str = Field(description="English: Bright or Dark")
    lord: str = Field(description="Ruling planet of the tithi")
    deity: str = Field(description="Presiding deity")
    balance_percentage: float = Field(description="Percentage remaining of this tithi")
    quality: str = Field(description="Auspicious/Inauspicious/Mixed")
    description: str = Field(description="Brief description of the tithi")

class PanchangaNakshatraInfo(BaseModel):
    """Detailed Nakshatra information with Gana classification."""
    number: int = Field(ge=1, le=27, description="Nakshatra number 1-27")
    name: str = Field(description="Nakshatra name")
    pada: int = Field(ge=1, le=4, description="Pada (quarter) 1-4")
    lord: str = Field(description="Nakshatra lord planet")
    deity: str = Field(description="Presiding deity")
    symbol: str = Field(description="Symbol representing the nakshatra")
    gana: str = Field(description="Gana classification: Deva/Manushya/Rakshasa")
    quality: str = Field(description="Nature: Light/Fixed/Sharp/Soft/etc")
    description: str = Field(description="Gana-based interpretation")

class YogaInfo(BaseModel):
    """Yoga information."""
    number: int = Field(ge=1, le=27, description="Yoga number 1-27")
    name: str = Field(description="Yoga name")
    description: str = Field(description="Brief description")

class KaranaInfo(BaseModel):
    """Karana information."""
    name: str = Field(description="Karana name")
    description: str = Field(description="Brief description")

class VaraInfo(BaseModel):
    """Vara (weekday) information."""
    sanskrit: str = Field(description="Sanskrit name")
    english: str = Field(description="English weekday name")
    lord: str = Field(description="Ruling planet")

class SunTimings(BaseModel):
    """Sunrise and sunset timings."""
    sunrise: str = Field(description="Sunrise time in HH:MM format")
    sunset: str = Field(description="Sunset time in HH:MM format")
    day_duration_hours: float = Field(description="Day duration in hours")

class MoonTimings(BaseModel):
    """Moonrise and moonset timings."""
    moonrise: str = Field(description="Moonrise time in HH:MM format or 'Not visible'")
    moonset: str = Field(description="Moonset time in HH:MM format or 'Not visible'")

class InauspiciousPeriods(BaseModel):
    """Inauspicious time periods."""
    rahukala: str = Field(description="Rahu kala (inauspicious period ruled by Rahu)")
    gulikakala: str = Field(description="Gulika kala (inauspicious period ruled by Gulika)")
    yamaghanta: str = Field(description="Yamaghanta (death period - middle of day)")

class AuspiciousInfo(BaseModel):
    """Overall auspiciousness assessment."""
    level: str = Field(description="Highly Auspicious/Moderately Auspicious/Normal")
    score: float = Field(description="Auspiciousness score (0-3)")
    reasons: List[str] = Field(description="List of reasons contributing to auspiciousness")
    recommendation: str = Field(description="Guidance for the day")

class PanchangaInfo(BaseModel):
    """Enhanced Panchanga with complete daily almanac data."""
    # Allow both old format (strings) and new format (detailed objects) for backward compatibility
    tithi: Any = Field(description="Lunar day information")
    nakshatra: Any = Field(description="Lunar mansion information")
    yoga: Any = Field(description="Sun-Moon combination yoga")
    karana: Any = Field(description="Half-tithi")
    vara: Any = Field(description="Weekday information")
    sunrise: Optional[str] = Field(None, description="Sunrise time (legacy field)")
    sunset: Optional[str] = Field(None, description="Sunset time (legacy field)")
    rahukala: Optional[str] = Field(None, description="Rahukala (legacy field)")
    gulikakala: Optional[str] = Field(None, description="Gulikakala (legacy field)")
    # New enhanced fields
    date: Optional[str] = Field(None, description="Date in YYYY-MM-DD format")
    location: Optional[Dict[str, float]] = Field(None, description="Latitude and longitude")
    ayanamsa: Optional[Dict[str, Any]] = Field(None, description="Ayanamsa information")
    sun_timings: Optional[Any] = Field(None, description="Sunrise and sunset times")
    moon_timings: Optional[MoonTimings] = Field(None, description="Moonrise and moonset times")
    inauspicious_periods: Optional[Any] = Field(None, description="Inauspicious time periods")
    auspicious_info: Optional[AuspiciousInfo] = Field(None, description="Overall auspiciousness assessment")

# =============  YOGAS  =============
class Yoga(BaseModel):
    name: str
    type: str = Field(description="Raj/Dhana/Mahapurusha/etc")
    planets_involved: List[str]
    houses_involved: List[int]
    strength: str = Field(description="Weak/Moderate/Strong/Very Strong")
    description: str
    effects: str = Field(description="What this yoga brings")

# =============  TRANSITS  =============
class TransitAspect(BaseModel):
    planet: str = Field(description="Transiting planet")
    aspecting: str = Field(description="What it's aspecting (natal planet/house)")
    aspect_type: str = Field(description="Conjunction/Opposition/Trine/Square/etc")
    orb: float = Field(description="Degrees of orb")
    tag: str = Field(description="Brief interpretation")
    strength: str = Field(description="Weak/Moderate/Strong/Very Strong")

class TransitDay(BaseModel):
    date: str = Field(description="YYYY-MM-DD")
    transits: List[TransitAspect]

# =============  ADVANCED TRANSITS  =============
class VedicAspectInfo(BaseModel):
    """Vedic aspect between transiting and natal planets."""
    aspecting_planet: str = Field(description="Transiting planet casting aspect")
    aspected_planet: str = Field(description="Natal planet receiving aspect")
    aspect_type: str = Field(description="opposition/trine/special")
    house_difference: int = Field(ge=1, le=12, description="House separation")
    orb: float = Field(description="Orb in degrees")
    strength: float = Field(ge=0, le=100, description="Aspect strength 0-100")
    nature: str = Field(description="benefic/malefic/neutral")
    interpretation: str = Field(description="Brief interpretation")

class HouseTransitInfo(BaseModel):
    """Transit activity in a natal house."""
    house_number: int = Field(ge=1, le=12)
    house_sign: str
    transiting_planets: List[str]
    themes: List[str]
    current_focus: str
    activity_level: str = Field(description="high/medium/low")

class SadeSatiInfo(BaseModel):
    """Sade Sati (Saturn's 7.5 year cycle) status."""
    active: bool
    current_phase: Optional[str] = Field(None, description="rising/peak/setting")
    phase_progress: Optional[float] = Field(None, ge=0, le=1.0)
    natal_moon_sign: str
    current_saturn_sign: str
    summary: str
    advice: List[str]

class EclipseInfo(BaseModel):
    """Upcoming eclipse information."""
    event_date: str
    eclipse_type: str = Field(description="solar/lunar")
    severity: str = Field(description="total/partial/penumbral")
    magnitude: float = Field(ge=0, le=1.0)
    eclipse_sign: str
    description: str

class AdvancedTransits(BaseModel):
    """Enhanced transit analysis with Vedic aspects, house analysis, Sade Sati, and eclipses."""
    vedic_aspects: List[VedicAspectInfo] = Field(description="Vedic aspects transit-to-natal")
    house_transits: List[HouseTransitInfo] = Field(description="House-by-house transit analysis")
    sade_sati: SadeSatiInfo = Field(description="Sade Sati status")
    upcoming_eclipses: List[EclipseInfo] = Field(description="Eclipses in next 12 months")
    most_active_houses: List[int] = Field(description="Houses with highest activity")
    analysis_date: str = Field(description="Date of analysis (YYYY-MM-DD)")

class EventTrigger(BaseModel):
    """Pure data representation of astrological event windows.
    
    This model contains ONLY calculated data (dates, planets, houses).
    Interpretation, probability scores, and reasoning belong in the Prediction Engine.
    """
    name: str = Field(description="Name of the event/period")
    start_date: str = Field(description="Start date in YYYY-MM-DD format")
    end_date: str = Field(description="End date in YYYY-MM-DD format")
    
    # Pure data fields (KEEP)
    triggering_dasha: Optional[Dict[str, str]] = Field(
        None,
        description="Dasha period data: {planet, level, start_date, end_date}"
    )
    triggering_transit: Optional[Dict[str, Any]] = Field(
        None,
        description="Transit data: {planet, sign, house, aspect_type}"
    )
    involved_houses: Optional[List[int]] = Field(
        None,
        description="Houses involved in this event window (pure data)"
    )
    involved_planets: Optional[List[str]] = Field(
        None,
        description="Planets involved in this event window (pure data)"
    )
    
    # DEPRECATED fields - will be removed in v2.0.0
    dasha_support: Optional[str] = Field(
        None,
        deprecated=True,
        description="⚠️ DEPRECATED: Use 'triggering_dasha' dict instead"
    )
    description: Optional[str] = Field(
        None,
        deprecated=True,
        description="⚠️ DEPRECATED: Interpretation moved to Prediction Engine"
    )
    probability: Optional[str] = Field(
        None,
        deprecated=True,
        description="⚠️ DEPRECATED: Probability scores moved to Prediction Engine"
    )

# =============  MAIN COMPREHENSIVE CHART  =============
class ComprehensiveChart(BaseModel):
    metadata: Metadata
    charts: Charts
    panchanga: PanchangaInfo = Field(description="Daily almanac calculations")
    shadbala: Shadbala
    ashtakavarga: Ashtakavarga
    dasha: Dasha
    yogas: List[Yoga] = Field(description="Detected planetary yogas")
    transits: List[TransitDay] = Field(description="Current and upcoming transits")
    advanced_transits: Optional[AdvancedTransits] = Field(
        None,
        description="Advanced transit analysis with Vedic aspects, house transits, Sade Sati, and eclipses"
    )
    event_triggers: List[EventTrigger] = Field(description="Predicted event windows")
    kp_astrology: Optional[Dict[str, Any]] = Field(
        None,
        description="Krishnamurti Paddhati (KP) system for precision timing. Optional field for advanced event prediction."
    )
    nadi_astrology: Optional[Dict[str, Any]] = Field(
        None,
        description="Nadi astrology system for karmic pattern analysis. Optional field for soul-level destiny insights."
    )
    varshaphal: Optional[Dict[str, Any]] = Field(
        None,
        description="Varshaphal (Annual chart) with Muntha, Varshesh, Tajika aspects, and yearly predictions. Optional field for solar return analysis."
    )
    brigu_utilities: Optional[Dict[str, Any]] = Field(
        None,
        description="Brigu system utilities including BCP age cycles and planet relationship chains for AI storytelling. Optional field for Nadi analysis."
    )
    bhava_chart: Optional[Dict[str, Any]] = Field(
        None,
        description="Bhava (house-based) chart with strength analysis. Shows planetary positions based on house cusps and Bhava Madhya."
    )
    mrityu_bhaga: Optional[Dict[str, Any]] = Field(
        None,
        description="Mrityu Bhaga (critical degree) analysis for all planets. Shows vulnerable degrees and protective factors."
    )
    aragala: Optional[Dict[str, Any]] = Field(
        None,
        description="Aragala (Jaimini interventions/obstructions) analysis. Shows Subha (benefic support) and Papa (malefic obstruction) with Virodha cancellations for all houses."
    )
    marriage_analysis: Optional[Dict[str, Any]] = Field(
        None,
        description="Comprehensive marriage prediction analysis. Includes multi-system confidence scoring (KP, D9, Jaimini, Nadi, Sahams), Kuja Dosha assessment, birth time sensitivity, and timing window convergence. Optional field for marriage-specific analysis."
    )
    ai_guidance: Optional[List[str]] = Field(
        default=None,
        deprecated=True,
        description="⚠️ DEPRECATED: This field will be removed in v2.0.0. "
        "Interpretation guidance has moved to AMK (Astrological Meaning Kernel) modules in the Knowledge Management service. "
        "Use the Prediction Engine API (/api/v1/predict) for AI-powered interpretation based on AMK rules."
    )

    class Config:
        json_schema_extra = {
            "example": {
                "metadata": {
                    "name": "John Doe",
                    "birth": {
                        "date": "1990-06-15",
                        "time": "14:30",
                        "timezone": "+05:30",
                        "location_text": "Mumbai, India",
                        "coordinates": {"lat": 19.0760, "lon": 72.8777}
                    },
                    "calculated_on": "2025-01-10",
                    "ayanamsha": "lahiri",
                    "software": "Custom Vedic Astro Engine"
                }
            }
        }