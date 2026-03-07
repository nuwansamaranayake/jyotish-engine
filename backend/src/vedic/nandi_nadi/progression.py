"""
Planetary Progression System

Calculates progressed positions for Jupiter, Saturn, Rahu, and Ketu
based on their specific cycles and the native's age.
"""

from dataclasses import dataclass
from typing import Dict, Optional
from datetime import date


# Progression cycles
PROGRESSION_CYCLES = {
    "Jupiter": 12,      # 12 years per cycle
    "Saturn": 30,       # 30 years per cycle  
    "Rahu": 18.5,       # 18.5 years, moves BACKWARDS
    "Ketu": 18.5        # 18.5 years, moves BACKWARDS
}

SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
]


@dataclass
class ProgressionResult:
    """Result of planetary progression calculation"""
    planet: str
    natal_house: int
    natal_sign: str
    progressed_house: int
    progressed_sign: str
    current_cycle: int
    years_into_cycle: float
    direction: str  # "forward" or "retrograde"
    interpretation: str


def calculate_progression(
    planet: str,
    natal_house: int,
    natal_sign: str,
    birth_date: date,
    current_date: Optional[date] = None
) -> ProgressionResult:
    """
    Calculate progressed position of slow-moving planets.
    
    Jupiter: 12-year cycle, moves forward
    Saturn: 30-year cycle, moves forward
    Rahu/Ketu: 18.5-year cycle, moves BACKWARD
    
    Args:
        planet: Planet name
        natal_house: House number (1-12) in birth chart
        natal_sign: Sign name in birth chart
        birth_date: Date of birth
        current_date: Date to calculate for (default: today)
    
    Returns:
        ProgressionResult with progressed position
    
    Example:
        >>> from datetime import date
        >>> result = calculate_progression("Jupiter", 5, "Leo", date(1990, 1, 1), date(2020, 1, 1))
        >>> result.progressed_house
        7
    """
    if current_date is None:
        current_date = date.today()
    
    if planet not in PROGRESSION_CYCLES:
        raise ValueError(f"Progression not supported for {planet}")
    
    cycle = PROGRESSION_CYCLES[planet]
    age = (current_date - birth_date).days / 365.25
    
    # Calculate houses progressed (one full cycle = one house)
    full_cycles = int(age / cycle)
    years_into_cycle = age % cycle
    houses_progressed = full_cycles
    
    # Rahu and Ketu move backwards
    if planet in ["Rahu", "Ketu"]:
        direction = "retrograde"
        progressed_house = ((natal_house - houses_progressed - 1) % 12) + 1
    else:
        direction = "forward"
        progressed_house = ((natal_house + houses_progressed - 1) % 12) + 1
    
    # Calculate progressed sign
    progressed_sign = get_sign_from_house_progression(natal_sign, houses_progressed, direction)
    
    return ProgressionResult(
        planet=planet,
        natal_house=natal_house,
        natal_sign=natal_sign,
        progressed_house=progressed_house,
        progressed_sign=progressed_sign,
        current_cycle=full_cycles + 1,
        years_into_cycle=round(years_into_cycle, 2),
        direction=direction,
        interpretation=generate_progression_interpretation(
            planet, natal_house, progressed_house, full_cycles + 1
        )
    )


def generate_progression_interpretation(planet: str, natal: int, progressed: int, cycle: int) -> str:
    """Generate interpretation for progressed planet"""
    house_themes = {
        1: "self, body, personality",
        2: "wealth, family, speech",
        3: "siblings, courage, communication",
        4: "home, mother, happiness",
        5: "children, creativity, romance",
        6: "enemies, health, service",
        7: "marriage, partnerships, business",
        8: "transformation, secrets, inheritance",
        9: "luck, father, higher learning",
        10: "career, status, authority",
        11: "gains, friends, aspirations",
        12: "losses, spirituality, foreign lands"
    }
    
    return (
        f"{planet} (natal {natal}th house) has progressed to {progressed}th house "
        f"in cycle {cycle}. This activates themes of {house_themes.get(progressed, 'unknown')}."
    )


def get_sign_from_house_progression(natal_sign: str, houses_progressed: int, direction: str) -> str:
    """
    Calculate progressed sign based on house progression.
    
    Args:
        natal_sign: Original sign placement
        houses_progressed: Number of houses progressed
        direction: "forward" or "retrograde"
    
    Returns:
        Progressed sign name
    """
    try:
        natal_index = SIGNS.index(natal_sign)
    except ValueError:
        return natal_sign  # Return original if not found
    
    if direction == "retrograde":
        progressed_index = (natal_index - houses_progressed) % 12
    else:
        progressed_index = (natal_index + houses_progressed) % 12
    
    return SIGNS[progressed_index]


def calculate_all_progressions(
    natal_planets: Dict[str, Dict],
    birth_date: date,
    current_date: Optional[date] = None
) -> Dict[str, ProgressionResult]:
    """
    Calculate progressions for all applicable planets.
    
    Args:
        natal_planets: Dictionary with planet data
                      Expected format: {"Jupiter": {"house": 5, "sign": "Leo"}, ...}
        birth_date: Date of birth
        current_date: Date to calculate for (default: today)
    
    Returns:
        Dictionary mapping planet names to ProgressionResult
    
    Example:
        >>> from datetime import date
        >>> planets = {
        ...     "Jupiter": {"house": 5, "sign": "Leo"},
        ...     "Saturn": {"house": 10, "sign": "Capricorn"}
        ... }
        >>> results = calculate_all_progressions(planets, date(1990, 1, 1))
    """
    results = {}
    
    for planet in ["Jupiter", "Saturn", "Rahu", "Ketu"]:
        if planet in natal_planets:
            try:
                results[planet] = calculate_progression(
                    planet=planet,
                    natal_house=natal_planets[planet]['house'],
                    natal_sign=natal_planets[planet]['sign'],
                    birth_date=birth_date,
                    current_date=current_date
                )
            except (KeyError, ValueError) as e:
                # Skip if data is incomplete
                continue
    
    return results
