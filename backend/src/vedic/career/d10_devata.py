"""
D10 Devata System - Career Analysis

Each 3°20' (3.333°) of a sign in D10 chart is ruled by one of 9 Devatas.
Provides 3-layer career analysis combining birth and D10 chart lords.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
from enum import Enum


class Devata(Enum):
    """Nine divine energies ruling career sectors"""
    INDRA = "Indra"
    AGNI = "Agni"
    YAMA = "Yama"
    RAKSHAS = "Rakshas"
    VARUNA = "Varuna"
    VAYU = "Vayu"
    KUBER = "Kuber"
    ISHAAN = "Ishaan"
    BRAHMA = "Brahma"


# Order for odd signs (Aries, Gemini, Leo, etc.)
DEVATA_ORDER_ODD = [
    Devata.INDRA, Devata.AGNI, Devata.YAMA, Devata.RAKSHAS,
    Devata.VARUNA, Devata.VAYU, Devata.KUBER, Devata.ISHAAN, Devata.BRAHMA
]

# Order for even signs (reversed)
DEVATA_ORDER_EVEN = list(reversed(DEVATA_ORDER_ODD))

DEVATA_MEANINGS = {
    Devata.INDRA: {
        "deity": "King of Gods",
        "themes": ["High position", "Leadership", "Competition", "Fear of losing position", "Cleverness"],
        "professions": ["CEO", "Politics", "Administration", "Authority roles", "Government head"],
        "controlling_planet": "Sun"
    },
    Devata.AGNI: {
        "deity": "God of Fire",
        "themes": ["Prosperity", "Creativity", "Light", "Beginning", "Lakshmi"],
        "professions": ["Government", "Law enforcement", "Photography", "Filmmaking", "Cooking", "Firefighting"],
        "controlling_planet": "Venus"
    },
    Devata.YAMA: {
        "deity": "God of Death",
        "themes": ["Rules", "Regulations", "Darkness", "Transformation", "Policies"],
        "professions": ["Law", "Judges", "Technical work", "Electrical", "Confidentiality", "Mafia"],
        "controlling_planet": "Mars"
    },
    Devata.RAKSHAS: {
        "deity": "Asura Energy",
        "themes": ["Ambition", "Against social norms", "Hidden work", "Own rules", "Curse of God"],
        "professions": ["Astrology", "Hacking", "Entrepreneurship", "Smuggling", "Non-traditional"],
        "controlling_planet": "Rahu"
    },
    Devata.VARUNA: {
        "deity": "God of Ocean",
        "themes": ["Depth", "Hidden things", "Surveillance", "Healing", "Creativity"],
        "professions": ["Security", "Cyber security", "Medicine", "Research", "Spying", "Fishing"],
        "controlling_planet": "Saturn"
    },
    Devata.VAYU: {
        "deity": "God of Wind",
        "themes": ["Intelligence", "Change", "Movement", "Communication", "Flexibility"],
        "professions": ["Marketing", "Sales", "Psychology", "Writing", "Healing", "Philosophy"],
        "controlling_planet": "Moon"
    },
    Devata.KUBER: {
        "deity": "God of Wealth",
        "themes": ["Money", "Finance", "Cash flow", "Banking", "Loans"],
        "professions": ["Banking", "Accounting", "Finance", "Investment", "Financial advisory"],
        "controlling_planet": "Mercury"
    },
    Devata.ISHAAN: {
        "deity": "Divine Guide",
        "themes": ["Guidance", "Teaching", "Solutions", "Spirituality", "Northeast direction"],
        "professions": ["Teacher", "Astrologer", "Counselor", "Priest", "Philosopher", "Lawyer"],
        "controlling_planet": "Jupiter"
    },
    Devata.BRAHMA: {
        "deity": "Creator",
        "themes": ["Behind scenes", "Creation from roots", "No credit", "Foundation", "Ancestors"],
        "professions": ["Background work", "Research", "Ancestry work", "Spying", "Root-level creation"],
        "controlling_planet": None  # No controlling planet
    }
}

ODD_SIGNS = ["Aries", "Gemini", "Leo", "Libra", "Sagittarius", "Aquarius"]
EVEN_SIGNS = ["Taurus", "Cancer", "Virgo", "Scorpio", "Capricorn", "Pisces"]


@dataclass
class DevataResult:
    """Result of Devata calculation for a planet in D10"""
    planet: str
    d10_sign: str
    d10_degree: float
    devata: Devata
    degree_range: str
    career_themes: List[str]
    suggested_professions: List[str]
    controlling_planet: Optional[str]


def calculate_devata(planet: str, d10_sign: str, d10_degree: float) -> DevataResult:
    """
    Calculate the Devata (divine energy) ruling a planet's D10 position.
    
    Each 3°20' (3.333...) of a sign is ruled by one of 9 Devatas.
    Odd signs: Indra -> Brahma
    Even signs: Brahma -> Indra (reversed)
    
    Args:
        planet: Planet name
        d10_sign: Sign in D10 chart
        d10_degree: Degree within sign (0-30)
    
    Returns:
        DevataResult with career analysis
    
    Example:
        >>> result = calculate_devata("Sun", "Aries", 5.5)
        >>> result.devata
        <Devata.AGNI: 'Agni'>
    """
    is_odd = d10_sign in ODD_SIGNS
    devata_order = DEVATA_ORDER_ODD if is_odd else DEVATA_ORDER_EVEN
    
    # Each devata rules 3.333... degrees
    devata_span = 30 / 9  # = 3.333...
    devata_index = min(int(d10_degree / devata_span), 8)
    devata = devata_order[devata_index]
    
    meanings = DEVATA_MEANINGS[devata]
    
    return DevataResult(
        planet=planet,
        d10_sign=d10_sign,
        d10_degree=round(d10_degree, 2),
        devata=devata,
        degree_range=f"{devata_index * devata_span:.2f}° - {(devata_index + 1) * devata_span:.2f}°",
        career_themes=meanings["themes"],
        suggested_professions=meanings["professions"],
        controlling_planet=meanings["controlling_planet"]
    )


@dataclass 
class D10CareerAnalysis:
    """Complete 3-layer D10 career analysis"""
    layer_1: Dict  # Birth Asc Lord + D10 10th Lord
    layer_2: Dict  # Add D10 Ascendant Lord
    layer_3: Dict  # Complete synthesis
    career_synthesis: Dict


def analyze_d10_career(
    birth_asc_lord: str,
    birth_asc_lord_d10: Dict,  # {sign, degree}
    d10_10th_lord: str,
    d10_10th_lord_position: Dict,  # {sign, degree}
    d10_asc_lord: str,
    d10_asc_lord_position: Dict  # {sign, degree}
) -> D10CareerAnalysis:
    """
    Perform three-layer D10 career analysis.
    
    Layer 1: Birth Ascendant Lord + D10 10th Lord
    Layer 2: Add D10 Ascendant Lord
    Layer 3: Synthesize all
    
    Args:
        birth_asc_lord: Lord of birth chart ascendant
        birth_asc_lord_d10: Birth Asc Lord position in D10 {sign, degree}
        d10_10th_lord: Lord of D10 10th house
        d10_10th_lord_position: D10 10th Lord position {sign, degree}
        d10_asc_lord: Lord of D10 ascendant
        d10_asc_lord_position: D10 Asc Lord position {sign, degree}
    
    Returns:
        D10CareerAnalysis with 3-layer analysis and synthesis
    
    Example:
        >>> analysis = analyze_d10_career(
        ...     "Mars", {"sign": "Leo", "degree": 15.5},
        ...     "Saturn", {"sign": "Capricorn", "degree": 20.3},
        ...     "Venus", {"sign": "Libra", "degree": 10.2}
        ... )
    """
    # Layer 1
    birth_asc_devata = calculate_devata(
        birth_asc_lord, 
        birth_asc_lord_d10['sign'],
        birth_asc_lord_d10['degree']
    )
    d10_10th_devata = calculate_devata(
        d10_10th_lord,
        d10_10th_lord_position['sign'],
        d10_10th_lord_position['degree']
    )
    
    layer_1 = {
        "birth_asc_lord": birth_asc_lord,
        "birth_asc_devata": {
            "devata": birth_asc_devata.devata.value,
            "themes": birth_asc_devata.career_themes,
            "professions": birth_asc_devata.suggested_professions,
            "controlling_planet": birth_asc_devata.controlling_planet
        },
        "d10_10th_lord": d10_10th_lord,
        "d10_10th_devata": {
            "devata": d10_10th_devata.devata.value,
            "themes": d10_10th_devata.career_themes,
            "professions": d10_10th_devata.suggested_professions,
            "controlling_planet": d10_10th_devata.controlling_planet
        },
        "interpretation": f"Career combines {birth_asc_devata.devata.value} and {d10_10th_devata.devata.value} energies"
    }
    
    # Layer 2
    d10_asc_devata = calculate_devata(
        d10_asc_lord,
        d10_asc_lord_position['sign'],
        d10_asc_lord_position['degree']
    )
    
    layer_2 = {
        "d10_asc_lord": d10_asc_lord,
        "d10_asc_devata": {
            "devata": d10_asc_devata.devata.value,
            "themes": d10_asc_devata.career_themes,
            "professions": d10_asc_devata.suggested_professions,
            "controlling_planet": d10_asc_devata.controlling_planet
        },
        "interpretation": f"D10 Ascendant adds {d10_asc_devata.devata.value} qualities to career"
    }
    
    # Layer 3 - Synthesis
    all_themes = (
        birth_asc_devata.career_themes + 
        d10_10th_devata.career_themes + 
        d10_asc_devata.career_themes
    )
    all_professions = (
        birth_asc_devata.suggested_professions +
        d10_10th_devata.suggested_professions +
        d10_asc_devata.suggested_professions
    )
    
    # Find common/overlapping themes
    theme_counts = {}
    for theme in all_themes:
        theme_counts[theme] = theme_counts.get(theme, 0) + 1
    
    primary_themes = [t for t, c in theme_counts.items() if c >= 2]
    
    layer_3 = {
        "all_devatas": [
            birth_asc_devata.devata.value,
            d10_10th_devata.devata.value,
            d10_asc_devata.devata.value
        ],
        "primary_themes": primary_themes if primary_themes else list(theme_counts.keys())[:3],
        "career_synthesis": synthesize_career(
            birth_asc_devata, d10_10th_devata, d10_asc_devata
        )
    }
    
    return D10CareerAnalysis(
        layer_1=layer_1,
        layer_2=layer_2,
        layer_3=layer_3,
        career_synthesis={
            "primary_career_direction": layer_3["career_synthesis"],
            "all_themes": list(set(all_themes)),
            "suggested_professions": list(set(all_professions))[:10]
        }
    )


def synthesize_career(d1: DevataResult, d2: DevataResult, d3: DevataResult) -> str:
    """
    Generate career synthesis from three devatas.
    
    Args:
        d1: Birth Asc Lord devata result
        d2: D10 10th Lord devata result
        d3: D10 Asc Lord devata result
    
    Returns:
        Career synthesis interpretation
    """
    devatas = [d1.devata, d2.devata, d3.devata]
    
    # Check for patterns
    if Devata.KUBER in devatas:
        if Devata.ISHAAN in devatas:
            return "Financial guidance/advisory with teaching component"
        if Devata.VARUNA in devatas:
            return "Financial research, investment analysis, hidden money dealings"
    
    if Devata.ISHAAN in devatas and Devata.VARUNA in devatas:
        return "Guide to hidden knowledge - astrology, occult, psychology"
    
    if Devata.AGNI in devatas and Devata.VARUNA in devatas:
        return "Creative work with depth - filmmaking, research-based creativity"
    
    if Devata.RAKSHAS in devatas:
        return "Non-traditional career, entrepreneurship, breaking norms"
    
    if Devata.INDRA in devatas and Devata.YAMA in devatas:
        return "Leadership in regulated/technical fields - government, law, engineering"
    
    if Devata.VAYU in devatas and Devata.KUBER in devatas:
        return "Communication-based business, sales, marketing, financial consulting"
    
    if Devata.BRAHMA in devatas:
        return "Behind-the-scenes work, research, foundation building, ancestral knowledge"
    
    # Default
    return f"Career combining {', '.join([d.value for d in devatas])} energies"
