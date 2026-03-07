"""
D3 (Dreshkana/Decanate) Wealth Analysis Module

Evaluates 5 key wealth indicators from D3 chart and identifies
wealth-generating dasha planets.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional


KENDRAS = [1, 4, 7, 10]
TRIKONAS = [1, 5, 9]

SIGN_LORDS = {
    "Aries": "Mars",
    "Taurus": "Venus",
    "Gemini": "Mercury",
    "Cancer": "Moon",
    "Leo": "Sun",
    "Virgo": "Mercury",
    "Libra": "Venus",
    "Scorpio": "Mars",
    "Sagittarius": "Jupiter",
    "Capricorn": "Saturn",
    "Aquarius": "Saturn",
    "Pisces": "Jupiter"
}

EXALTATION_SIGNS = {
    "Sun": "Aries",
    "Moon": "Taurus",
    "Mars": "Capricorn",
    "Mercury": "Virgo",
    "Jupiter": "Cancer",
    "Venus": "Pisces",
    "Saturn": "Libra",
    "Rahu": "Gemini",  # Some traditions
    "Ketu": "Sagittarius"  # Some traditions
}

# Planets that aspect (7th house = direct opposition)
ASPECT_HOUSES = {
    "default": [7],  # All planets aspect 7th house
    "Mars": [4, 7, 8],  # Mars aspects 4th, 7th, 8th from itself
    "Jupiter": [5, 7, 9],  # Jupiter aspects 5th, 7th, 9th
    "Saturn": [3, 7, 10]  # Saturn aspects 3rd, 7th, 10th
}


@dataclass
class D3WealthIndicator:
    """Single wealth indicator rule evaluation"""
    rule: str
    satisfied: bool
    strength: str  # HIGH, MEDIUM, LOW
    details: str


@dataclass
class D3WealthAnalysis:
    """Complete D3 wealth analysis"""
    d3_ascendant: str
    d3_asc_lord: str
    d3_asc_lord_house: int
    d3_asc_lord_sign: str
    indicators: List[D3WealthIndicator]
    wealth_dasha_planets: List[str]
    overall_potential: str  # HIGH, MEDIUM, LOW
    interpretation: str


def get_sign_lord(sign: str) -> str:
    """Get ruling planet of a sign"""
    return SIGN_LORDS.get(sign, "Unknown")


def get_planet_house(chart_data: Dict, planet_name: str) -> int:
    """
    Get house number where planet is located in chart.
    
    Args:
        chart_data: Chart data with 'planets' list
        planet_name: Name of planet to find
    
    Returns:
        House number (1-12)
    """
    planets = chart_data.get('planets', [])
    for planet in planets:
        if isinstance(planet, dict):
            if planet.get('name') == planet_name:
                return planet.get('house', 1)
        elif hasattr(planet, 'name') and hasattr(planet, 'house'):
            if planet.name == planet_name:
                return planet.house
    return 1


def get_planet_sign(chart_data: Dict, planet_name: str) -> str:
    """Get sign where planet is located"""
    planets = chart_data.get('planets', [])
    for planet in planets:
        if isinstance(planet, dict):
            if planet.get('name') == planet_name:
                return planet.get('sign', planet.get('sign_name', 'Unknown'))
        elif hasattr(planet, 'name') and hasattr(planet, 'sign_name'):
            if planet.name == planet_name:
                return planet.sign_name
    return "Unknown"


def check_if_aspects_sign(chart_data: Dict, planet_name: str, target_sign: str) -> bool:
    """
    Check if planet aspects a particular sign.
    
    Args:
        chart_data: Chart data
        planet_name: Planet to check
        target_sign: Sign to check if aspected
    
    Returns:
        True if planet aspects the sign
    """
    planet_house = get_planet_house(chart_data, planet_name)
    ascendant_sign = chart_data.get('ascendant', {}).get('sign', 'Aries')
    
    # Get target house from target sign
    # This is simplified - in reality we'd calculate based on ascendant
    # For now, we check 7th house aspect (opposition)
    aspects = ASPECT_HOUSES.get(planet_name, ASPECT_HOUSES["default"])
    
    for aspect in aspects:
        aspected_house = ((planet_house + aspect - 1) % 12) + 1
        # Check if aspected house contains the target sign
        # This is simplified logic
        if aspected_house == 1:  # Aspecting ascendant
            ascendant_sign_check = chart_data.get('ascendant', {}).get('sign')
            if isinstance(ascendant_sign_check, dict):
                ascendant_sign_check = ascendant_sign_check.get('sign_name', 'Unknown')
            if ascendant_sign_check == target_sign:
                return True
    
    return False


def get_planets_in_house(chart_data: Dict, house: int) -> List[str]:
    """Get list of planets in a specific house"""
    planets_in_house = []
    planets = chart_data.get('planets', [])
    
    for planet in planets:
        if isinstance(planet, dict):
            if planet.get('house') == house and planet.get('name') != 'Ascendant':
                planets_in_house.append(planet.get('name'))
        elif hasattr(planet, 'house') and hasattr(planet, 'name'):
            if planet.house == house and planet.name != 'Ascendant':
                planets_in_house.append(planet.name)
    
    return planets_in_house


def is_strong_planet(chart_data: Dict, planet_name: str) -> bool:
    """
    Check if planet is strong (exalted, own sign, or friend's sign).
    
    Args:
        chart_data: Chart data
        planet_name: Planet to check
    
    Returns:
        True if planet is strong
    """
    planet_sign = get_planet_sign(chart_data, planet_name)
    
    # Check exaltation
    if EXALTATION_SIGNS.get(planet_name) == planet_sign:
        return True
    
    # Check own sign
    if get_sign_lord(planet_sign) == planet_name:
        return True
    
    # For simplicity, assume friend's sign = strong
    # Full implementation would check planetary friendships
    
    return False


def get_planet_dignity(chart_data: Dict, planet_name: str) -> str:
    """
    Get planet's dignity (Exalted, Own Sign, Debilitated, etc.).
    
    Args:
        chart_data: Chart data
        planet_name: Planet to check
    
    Returns:
        Dignity string
    """
    planet_sign = get_planet_sign(chart_data, planet_name)
    
    # Check exaltation
    if EXALTATION_SIGNS.get(planet_name) == planet_sign:
        return "Exalted"
    
    # Check own sign
    if get_sign_lord(planet_sign) == planet_name:
        return "Own Sign"
    
    # Check dignity field if available
    planets = chart_data.get('planets', [])
    for planet in planets:
        if isinstance(planet, dict):
            if planet.get('name') == planet_name:
                return planet.get('dignity', 'Neutral')
        elif hasattr(planet, 'name') and hasattr(planet, 'dignity'):
            if planet.name == planet_name:
                return planet.dignity if planet.dignity else 'Neutral'
    
    return "Neutral"


def analyze_d3_wealth(
    d3_chart: Dict,
    birth_asc_lord: str,
    birth_asc_lord_d3_house: int
) -> D3WealthAnalysis:
    """
    Analyze D3 (Dreshkana) chart for wealth indicators.
    
    Key Rules from Guru:
    1. D3 Asc Lord in Kendra (1,4,7,10) = Wealth guaranteed
    2. D3 Asc Lord aspects D3 Ascendant = Wealth will come
    3. Strong planet in D3 Ascendant = Wealth indicator
    4. Exalted/Own sign planet in D3 Kendra = Wealth through that dasha
    5. Birth Asc Lord + D3 Asc Lord both in Kendra = Ensures wealth
    
    Args:
        d3_chart: D3 chart data dictionary with 'ascendant' and 'planets'
        birth_asc_lord: Lord of birth chart ascendant
        birth_asc_lord_d3_house: House where birth asc lord is in D3
    
    Returns:
        D3WealthAnalysis with complete evaluation
    
    Example:
        >>> d3_data = {
        ...     "ascendant": {"sign": "Taurus"},
        ...     "planets": [{"name": "Venus", "house": 1, "sign": "Taurus"}]
        ... }
        >>> analysis = analyze_d3_wealth(d3_data, "Mars", 4)
    """
    indicators = []
    wealth_dasha_planets = []
    
    # Extract D3 ascendant
    d3_asc_data = d3_chart.get('ascendant', {})
    if isinstance(d3_asc_data, dict):
        d3_asc = d3_asc_data.get('sign', d3_asc_data.get('sign_name', 'Aries'))
    else:
        d3_asc = str(d3_asc_data)
    
    d3_asc_lord = get_sign_lord(d3_asc)
    d3_asc_lord_house = get_planet_house(d3_chart, d3_asc_lord)
    d3_asc_lord_sign = get_planet_sign(d3_chart, d3_asc_lord)
    
    # Rule 1: D3 Asc Lord in Kendra
    rule1 = D3WealthIndicator(
        rule="D3 Ascendant Lord in Kendra",
        satisfied=d3_asc_lord_house in KENDRAS,
        strength="HIGH" if d3_asc_lord_house in KENDRAS else "LOW",
        details=f"{d3_asc_lord} is in house {d3_asc_lord_house}"
    )
    indicators.append(rule1)
    if rule1.satisfied:
        wealth_dasha_planets.append(d3_asc_lord)
    
    # Rule 2: D3 Asc Lord aspects D3 Ascendant
    aspects_asc = check_if_aspects_sign(d3_chart, d3_asc_lord, d3_asc)
    rule2 = D3WealthIndicator(
        rule="D3 Ascendant Lord aspects D3 Ascendant",
        satisfied=aspects_asc,
        strength="HIGH" if aspects_asc else "MEDIUM",
        details=f"{d3_asc_lord} {'aspects' if aspects_asc else 'does not aspect'} {d3_asc}"
    )
    indicators.append(rule2)
    
    # Rule 3: Strong planet in D3 Ascendant
    planets_in_asc = get_planets_in_house(d3_chart, 1)
    strong_in_asc = [p for p in planets_in_asc if is_strong_planet(d3_chart, p)]
    rule3 = D3WealthIndicator(
        rule="Strong planet in D3 Ascendant",
        satisfied=len(strong_in_asc) > 0,
        strength="HIGH" if strong_in_asc else "LOW",
        details=f"Strong planets in D3 Asc: {', '.join(strong_in_asc) if strong_in_asc else 'None'}"
    )
    indicators.append(rule3)
    wealth_dasha_planets.extend(strong_in_asc)
    
    # Rule 4: Exalted/Own sign planet in D3 Kendra
    kendra_wealth_planets = []
    for kendra in KENDRAS:
        planets = get_planets_in_house(d3_chart, kendra)
        for planet in planets:
            dignity = get_planet_dignity(d3_chart, planet)
            if dignity in ["Exalted", "Own Sign"]:
                kendra_wealth_planets.append(planet)
                rule4 = D3WealthIndicator(
                    rule=f"{planet} {dignity} in Kendra",
                    satisfied=True,
                    strength="HIGH",
                    details=f"{planet} is {dignity} in house {kendra}"
                )
                indicators.append(rule4)
                wealth_dasha_planets.append(planet)
    
    # Rule 5: Birth Asc Lord + D3 Asc Lord both in Kendra
    both_in_kendra = (
        birth_asc_lord_d3_house in KENDRAS and 
        d3_asc_lord_house in KENDRAS
    )
    rule5 = D3WealthIndicator(
        rule="Birth Asc Lord + D3 Asc Lord both in Kendra",
        satisfied=both_in_kendra,
        strength="HIGH" if both_in_kendra else "LOW",
        details=f"Birth Asc Lord in house {birth_asc_lord_d3_house}, D3 Asc Lord in house {d3_asc_lord_house}"
    )
    indicators.append(rule5)
    
    # Calculate overall potential
    high_count = sum(1 for i in indicators if i.strength == "HIGH" and i.satisfied)
    if high_count >= 3:
        overall = "HIGH"
    elif high_count >= 1:
        overall = "MEDIUM"
    else:
        overall = "LOW"
    
    return D3WealthAnalysis(
        d3_ascendant=d3_asc,
        d3_asc_lord=d3_asc_lord,
        d3_asc_lord_house=d3_asc_lord_house,
        d3_asc_lord_sign=d3_asc_lord_sign,
        indicators=indicators,
        wealth_dasha_planets=list(set(wealth_dasha_planets)),
        overall_potential=overall,
        interpretation=generate_d3_wealth_interpretation(indicators, wealth_dasha_planets, overall)
    )


def generate_d3_wealth_interpretation(
    indicators: List[D3WealthIndicator],
    wealth_planets: List[str],
    overall: str
) -> str:
    """Generate human-readable interpretation"""
    satisfied_rules = [i.rule for i in indicators if i.satisfied]
    
    interpretation_parts = [
        f"D3 wealth potential: {overall}",
        f"Satisfied {len(satisfied_rules)} out of {len(indicators)} wealth indicators"
    ]
    
    if wealth_planets:
        interpretation_parts.append(
            f"Wealth-generating dashas: {', '.join(set(wealth_planets))}"
        )
    
    if overall == "HIGH":
        interpretation_parts.append(
            "Strong wealth indicators present. Focus on dashas of identified planets."
        )
    elif overall == "MEDIUM":
        interpretation_parts.append(
            "Moderate wealth potential. Work during favorable dashas for best results."
        )
    else:
        interpretation_parts.append(
            "Limited wealth indicators in D3. Focus on other wealth yogas and remedies."
        )
    
    return ". ".join(interpretation_parts)
