"""
Panchanga Constants — Lookup Tables

All static data for panchanga calculations in one place.
No computation here, just data.
"""

from typing import Dict, List, Tuple

# ─── Tithi ───────────────────────────────────────────────────────────────────

TITHI_NAMES: List[str] = [
    "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
    "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
    "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi", "Purnima",
]

TITHI_LORDS: List[str] = [
    "Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn",
]

TITHI_DEITIES: List[str] = [
    "Agni", "Brahma", "Gauri", "Ganesha", "Naga",
    "Kartikeya", "Indra", "Vasus", "Durga", "Yama",
    "Vishvadevas", "Vishnu", "Kamadeva", "Shiva", "Chandra",
]

# Auspicious = 1, Mixed = 0, Inauspicious = -1
TITHI_QUALITY: Dict[int, int] = {
    1: 0, 2: 1, 3: 1, 4: -1, 5: 1, 6: 0, 7: 1, 8: 0,
    9: -1, 10: 1, 11: 1, 12: 0, 13: 1, 14: -1, 15: 0,
}

# ─── Nakshatra ───────────────────────────────────────────────────────────────

NAKSHATRA_SPAN = 360.0 / 27.0  # 13.33333... degrees

NAKSHATRA_DATA: List[Dict] = [
    {"name": "Ashwini",           "lord": "Ketu",    "deity": "Ashwini Kumaras", "gana": "Deva"},
    {"name": "Bharani",           "lord": "Venus",   "deity": "Yama",            "gana": "Manushya"},
    {"name": "Krittika",          "lord": "Sun",     "deity": "Agni",            "gana": "Rakshasa"},
    {"name": "Rohini",            "lord": "Moon",    "deity": "Brahma",          "gana": "Manushya"},
    {"name": "Mrigashira",        "lord": "Mars",    "deity": "Soma",            "gana": "Deva"},
    {"name": "Ardra",             "lord": "Rahu",    "deity": "Rudra",           "gana": "Manushya"},
    {"name": "Punarvasu",         "lord": "Jupiter", "deity": "Aditi",           "gana": "Deva"},
    {"name": "Pushya",            "lord": "Saturn",  "deity": "Brihaspati",      "gana": "Deva"},
    {"name": "Ashlesha",          "lord": "Mercury", "deity": "Nagas",           "gana": "Rakshasa"},
    {"name": "Magha",             "lord": "Ketu",    "deity": "Pitris",          "gana": "Rakshasa"},
    {"name": "Purva Phalguni",    "lord": "Venus",   "deity": "Bhaga",           "gana": "Manushya"},
    {"name": "Uttara Phalguni",   "lord": "Sun",     "deity": "Aryaman",         "gana": "Manushya"},
    {"name": "Hasta",             "lord": "Moon",    "deity": "Savitar",         "gana": "Deva"},
    {"name": "Chitra",            "lord": "Mars",    "deity": "Tvashtar",        "gana": "Rakshasa"},
    {"name": "Swati",             "lord": "Rahu",    "deity": "Vayu",            "gana": "Deva"},
    {"name": "Vishakha",          "lord": "Jupiter", "deity": "Indra-Agni",      "gana": "Rakshasa"},
    {"name": "Anuradha",          "lord": "Saturn",  "deity": "Mitra",           "gana": "Deva"},
    {"name": "Jyeshtha",          "lord": "Mercury", "deity": "Indra",           "gana": "Rakshasa"},
    {"name": "Mula",              "lord": "Ketu",    "deity": "Nirriti",         "gana": "Rakshasa"},
    {"name": "Purva Ashadha",     "lord": "Venus",   "deity": "Apas",            "gana": "Manushya"},
    {"name": "Uttara Ashadha",    "lord": "Sun",     "deity": "Vishvadevas",     "gana": "Manushya"},
    {"name": "Shravana",          "lord": "Moon",    "deity": "Vishnu",          "gana": "Deva"},
    {"name": "Dhanishta",         "lord": "Mars",    "deity": "Vasus",           "gana": "Rakshasa"},
    {"name": "Shatabhisha",       "lord": "Rahu",    "deity": "Varuna",          "gana": "Rakshasa"},
    {"name": "Purva Bhadrapada",  "lord": "Jupiter", "deity": "Aja Ekapada",     "gana": "Manushya"},
    {"name": "Uttara Bhadrapada", "lord": "Saturn",  "deity": "Ahir Budhnya",    "gana": "Manushya"},
    {"name": "Revati",            "lord": "Mercury", "deity": "Pushan",          "gana": "Deva"},
]

# ─── Yoga ────────────────────────────────────────────────────────────────────

YOGA_SPAN = 360.0 / 27.0  # Same as nakshatra span

YOGA_NAMES: List[str] = [
    "Vishkambha", "Priti", "Ayushman", "Saubhagya", "Shobhana",
    "Atiganda", "Sukarma", "Dhriti", "Shoola", "Ganda",
    "Vriddhi", "Dhruva", "Vyaghata", "Harshana", "Vajra",
    "Siddhi", "Vyatipata", "Variyan", "Parigha", "Shiva",
    "Siddha", "Sadhya", "Shubha", "Shukla", "Brahma",
    "Indra", "Vaidhriti",
]

# Quality: 1=auspicious, 0=mixed, -1=inauspicious
YOGA_QUALITY: Dict[int, int] = {
    1: -1, 2: 1, 3: 1, 4: 1, 5: 1,
    6: -1, 7: 1, 8: 1, 9: -1, 10: -1,
    11: 1, 12: 1, 13: -1, 14: 1, 15: 0,
    16: 1, 17: -1, 18: 0, 19: -1, 20: 1,
    21: 1, 22: 1, 23: 1, 24: 1, 25: 1,
    26: 1, 27: -1,
}

# ─── Karana ──────────────────────────────────────────────────────────────────

# 7 movable karanas (repeat 8 times = 56) + 4 fixed = 60
MOVABLE_KARANAS: List[str] = [
    "Bava", "Balava", "Kaulava", "Taitila", "Garija", "Vanija", "Vishti",
]

FIXED_KARANAS: List[str] = [
    "Shakuni", "Chatushpada", "Naga", "Kimstughna",
]

# Quality for movable karanas (Vishti/Bhadra is inauspicious)
KARANA_QUALITY: Dict[str, int] = {
    "Bava": 1, "Balava": 1, "Kaulava": 1, "Taitila": 1,
    "Garija": 1, "Vanija": 0, "Vishti": -1,
    "Shakuni": -1, "Chatushpada": -1, "Naga": -1, "Kimstughna": 1,
}

# ─── Vara (Weekday) ─────────────────────────────────────────────────────────

VARA_DATA: List[Dict[str, str]] = [
    {"name": "Monday",    "sanskrit": "Soma",    "lord": "Moon"},
    {"name": "Tuesday",   "sanskrit": "Mangala", "lord": "Mars"},
    {"name": "Wednesday", "sanskrit": "Budha",   "lord": "Mercury"},
    {"name": "Thursday",  "sanskrit": "Guru",    "lord": "Jupiter"},
    {"name": "Friday",    "sanskrit": "Shukra",  "lord": "Venus"},
    {"name": "Saturday",  "sanskrit": "Shani",   "lord": "Saturn"},
    {"name": "Sunday",    "sanskrit": "Ravi",    "lord": "Sun"},
]

# ─── Rahu Kaal / Gulika Kaal / Yamaghanda ───────────────────────────────────
# Day divided into 8 equal parts. Segment index (0-based) per weekday.
# weekday: 0=Monday ... 6=Sunday (Python convention)

RAHU_KAAL_SEGMENT: Dict[int, int] = {
    0: 1,  # Monday: 2nd segment
    1: 6,  # Tuesday: 7th segment
    2: 4,  # Wednesday: 5th segment
    3: 5,  # Thursday: 6th segment
    4: 3,  # Friday: 4th segment
    5: 2,  # Saturday: 3rd segment
    6: 7,  # Sunday: 8th segment
}

GULIKA_KAAL_SEGMENT: Dict[int, int] = {
    0: 5,  # Monday: 6th segment
    1: 4,  # Tuesday: 5th segment (Saturn rules 5th)
    2: 3,  # Wednesday: 4th segment
    3: 2,  # Thursday: 3rd segment
    4: 1,  # Friday: 2nd segment
    5: 0,  # Saturday: 1st segment
    6: 6,  # Sunday: 7th segment
}

YAMAGHANDA_SEGMENT: Dict[int, int] = {
    0: 3,  # Monday: 4th segment
    1: 2,  # Tuesday: 3rd segment
    2: 5,  # Wednesday: 6th segment
    3: 0,  # Thursday: 1st segment
    4: 1,  # Friday: 2nd segment
    5: 4,  # Saturday: 5th segment
    6: 7,  # Sunday: 8th segment
}

# ─── Choghadiya ─────────────────────────────────────────────────────────────
# 7 choghadiyas cycle. First daytime choghadiya depends on weekday lord.

CHOGHADIYA_NAMES: List[str] = [
    "Udveg", "Chal", "Labh", "Amrit", "Kaal", "Shubh", "Rog",
]

CHOGHADIYA_QUALITY: Dict[str, str] = {
    "Amrit": "excellent",
    "Shubh": "good",
    "Labh": "good",
    "Chal": "ok",
    "Udveg": "inauspicious",
    "Kaal": "inauspicious",
    "Rog": "inauspicious",
}

# First daytime choghadiya index (into CHOGHADIYA_NAMES) by weekday
# Mon=0, Tue=1, ..., Sun=6
CHOGHADIYA_DAY_START: Dict[int, int] = {
    0: 3,  # Monday: Amrit
    1: 6,  # Tuesday: Rog
    2: 2,  # Wednesday: Labh
    3: 5,  # Thursday: Shubh
    4: 1,  # Friday: Chal
    5: 4,  # Saturday: Kaal
    6: 0,  # Sunday: Udveg
}

CHOGHADIYA_NIGHT_START: Dict[int, int] = {
    0: 1,  # Monday: Chal
    1: 6,  # Tuesday: Rog  (actually night sequence differs; using standard ref)
    2: 0,  # Wednesday: Udveg
    3: 3,  # Thursday: Amrit
    4: 4,  # Friday: Kaal
    5: 5,  # Saturday: Shubh
    6: 2,  # Sunday: Labh
}

# ─── Hora (Planetary Hours) ─────────────────────────────────────────────────
# Chaldean order: Sun, Venus, Mercury, Moon, Saturn, Jupiter, Mars
CHALDEAN_ORDER: List[str] = [
    "Sun", "Venus", "Mercury", "Moon", "Saturn", "Jupiter", "Mars",
]

# First hora lord = weekday lord.  weekday (Mon=0..Sun=6) -> index into CHALDEAN_ORDER
HORA_DAY_LORD_INDEX: Dict[int, int] = {
    0: 3,  # Monday: Moon
    1: 6,  # Tuesday: Mars
    2: 2,  # Wednesday: Mercury
    3: 5,  # Thursday: Jupiter
    4: 1,  # Friday: Venus
    5: 4,  # Saturday: Saturn
    6: 0,  # Sunday: Sun
}

# ─── Zodiac Signs ───────────────────────────────────────────────────────────

SIGN_NAMES: List[str] = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]

SIGN_LORDS: List[str] = [
    "Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury",
    "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter",
]

# ─── Ayanamsa Mapping ───────────────────────────────────────────────────────

AYANAMSA_MAP: Dict[str, int] = {}  # Populated at import from swisseph constants


def _init_ayanamsa_map():
    """Lazy init to avoid import-time swisseph dependency."""
    global AYANAMSA_MAP
    if AYANAMSA_MAP:
        return
    try:
        import swisseph as swe
        AYANAMSA_MAP.update({
            "lahiri": swe.SIDM_LAHIRI,
            "raman": swe.SIDM_RAMAN,
            "krishnamurti": swe.SIDM_KRISHNAMURTI,
            "yukteshwar": swe.SIDM_YUKTESHWAR,
        })
    except ImportError:
        pass


def get_ayanamsa_id(name: str) -> int:
    """Get Swiss Ephemeris ayanamsa ID from name."""
    _init_ayanamsa_map()
    return AYANAMSA_MAP.get(name.lower(), AYANAMSA_MAP.get("lahiri", 1))
