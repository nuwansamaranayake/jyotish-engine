"""
Cardinal Cross System - Nandi Nadi Foundation

Groups planets by direction (Fire/East, Earth/South, Air/West, Water/North)
and analyzes trinal conjunctions, opposite aspects, and degree-based relationships.
"""

from typing import Dict, List
from dataclasses import dataclass
from enum import Enum


class Direction(Enum):
    """Cardinal directions mapped to elements"""
    EAST = "East"    # Fire: Aries, Leo, Sagittarius
    SOUTH = "South"  # Earth: Taurus, Virgo, Capricorn
    WEST = "West"    # Air: Gemini, Libra, Aquarius
    NORTH = "North"  # Water: Cancer, Scorpio, Pisces


DIRECTION_SIGNS = {
    Direction.EAST: ["Aries", "Leo", "Sagittarius"],
    Direction.SOUTH: ["Taurus", "Virgo", "Capricorn"],
    Direction.WEST: ["Gemini", "Libra", "Aquarius"],
    Direction.NORTH: ["Cancer", "Scorpio", "Pisces"]
}

OPPOSITE_DIRECTIONS = {
    Direction.EAST: Direction.WEST,
    Direction.WEST: Direction.EAST,
    Direction.SOUTH: Direction.NORTH,
    Direction.NORTH: Direction.SOUTH
}

ELEMENT_NAMES = {
    Direction.EAST: "Fire",
    Direction.SOUTH: "Earth",
    Direction.WEST: "Air",
    Direction.NORTH: "Water"
}


@dataclass
class CardinalCrossResult:
    """Result of Cardinal Cross analysis"""
    direction_groups: Dict[str, List[str]]  # Direction -> planet names
    trinal_conjunctions: List[Dict]  # Planets in same direction = conjunction
    opposite_aspects: List[Dict]  # Planets in opposite directions = mutual aspect
    approaching_planets: List[Dict]  # Based on degree analysis


def get_element(direction: Direction) -> str:
    """Get element name for direction"""
    return ELEMENT_NAMES.get(direction, "Unknown")


def calculate_cardinal_cross(planets: List[Dict]) -> CardinalCrossResult:
    """
    Calculate Cardinal Cross relationships.
    
    Args:
        planets: List of planet dicts with 'name', 'sign', 'longitude'
        
    Returns:
        CardinalCrossResult with all relationships
    
    Rules:
    1. Planets in same element (direction) form CONJUNCTION
    2. Planets in opposite directions form MUTUAL ASPECT
    3. Planet with lower degree APPROACHES planet with higher degree
    
    Example:
        >>> planets = [
        ...     {"name": "Sun", "sign": "Aries", "longitude": 15.5},
        ...     {"name": "Jupiter", "sign": "Leo", "longitude": 120.3}
        ... ]
        >>> result = calculate_cardinal_cross(planets)
    """
    # Group planets by direction
    direction_groups = {d: [] for d in Direction}
    
    for planet in planets:
        sign = planet['sign']
        for direction, signs in DIRECTION_SIGNS.items():
            if sign in signs:
                direction_groups[direction].append(planet)
                break
    
    # Find trinal conjunctions (same direction)
    trinal_conjunctions = []
    for direction, group in direction_groups.items():
        if len(group) >= 2:
            # Sort by degree for conjunction order
            sorted_group = sorted(group, key=lambda p: p['longitude'] % 30)
            trinal_conjunctions.append({
                "direction": direction.value,
                "element": get_element(direction),
                "planets": [p['name'] for p in sorted_group],
                "conjunction_order": analyze_degree_order(sorted_group),
                "interpretation": generate_conjunction_interpretation(sorted_group, direction)
            })
    
    # Find opposite aspects
    opposite_aspects = []
    for dir1, dir2 in [(Direction.EAST, Direction.WEST), (Direction.SOUTH, Direction.NORTH)]:
        if direction_groups[dir1] and direction_groups[dir2]:
            for p1 in direction_groups[dir1]:
                for p2 in direction_groups[dir2]:
                    opposite_aspects.append({
                        "planet1": p1['name'],
                        "planet2": p2['name'],
                        "direction1": dir1.value,
                        "direction2": dir2.value,
                        "element1": get_element(dir1),
                        "element2": get_element(dir2),
                        "type": "mutual_aspect",
                        "interpretation": f"{p1['name']} ({get_element(dir1)}) and {p2['name']} ({get_element(dir2)}) influence each other through opposite aspect"
                    })
    
    # Analyze approaching planets (degree-based)
    approaching_planets = calculate_approaching_planets(planets)
    
    return CardinalCrossResult(
        direction_groups={d.value: [p['name'] for p in g] for d, g in direction_groups.items()},
        trinal_conjunctions=trinal_conjunctions,
        opposite_aspects=opposite_aspects,
        approaching_planets=approaching_planets
    )


def analyze_degree_order(planets: List[Dict]) -> List[Dict]:
    """
    Analyze which planet approaches which based on degree.
    Lower degree = approaches higher degree planet
    Higher degree = has already absorbed lower degree planet's qualities
    
    Args:
        planets: List of planet dicts with 'name', 'longitude'
    
    Returns:
        List of degree relationship analyses
    """
    sorted_by_degree = sorted(planets, key=lambda p: p['longitude'] % 30)
    order = []
    
    for i, planet in enumerate(sorted_by_degree):
        degree_in_sign = planet['longitude'] % 30
        
        approaches = []
        absorbed_from = []
        
        # This planet approaches all planets with higher degree
        for higher in sorted_by_degree[i+1:]:
            approaches.append(higher['name'])
        
        # This planet has absorbed qualities of all lower degree planets
        for lower in sorted_by_degree[:i]:
            absorbed_from.append(lower['name'])
        
        order.append({
            "planet": planet['name'],
            "degree": round(degree_in_sign, 2),
            "position_in_conjunction": i + 1,
            "approaches": approaches,
            "absorbed_from": absorbed_from,
            "interpretation": generate_degree_interpretation(planet['name'], approaches, absorbed_from)
        })
    
    return order


def generate_degree_interpretation(planet: str, approaches: List[str], absorbed: List[str]) -> str:
    """Generate human-readable interpretation of degree relationships"""
    parts = []
    
    if absorbed:
        parts.append(f"{planet} has already absorbed qualities of {', '.join(absorbed)}")
    
    if approaches:
        parts.append(f"{planet} is moving towards {', '.join(approaches)} and will experience their influence")
    
    if not approaches and not absorbed:
        parts.append(f"{planet} stands alone in this conjunction")
    
    return ". ".join(parts)


def generate_conjunction_interpretation(planets: List[Dict], direction: Direction) -> str:
    """Generate interpretation for trinal conjunction"""
    element = get_element(direction)
    planet_names = [p['name'] for p in planets]
    
    if len(planet_names) == 2:
        return f"{planet_names[0]} and {planet_names[1]} form a {element} trinal conjunction, combining their energies"
    else:
        names_str = ", ".join(planet_names[:-1]) + f", and {planet_names[-1]}"
        return f"{names_str} form a powerful {element} trinal conjunction"


def calculate_approaching_planets(planets: List[Dict]) -> List[Dict]:
    """
    Calculate which planets are approaching each other across the entire chart.
    
    Args:
        planets: List of all planets with 'name' and 'longitude'
    
    Returns:
        List of approaching relationships
    """
    approaching = []
    orb = 10.0  # 10-degree orb for approaching aspect
    
    for i, p1 in enumerate(planets):
        for p2 in planets[i+1:]:
            # Calculate distance
            distance = abs(p1['longitude'] - p2['longitude'])
            if distance > 180:
                distance = 360 - distance
            
            # Check if within orb
            if distance <= orb:
                # Determine who approaches whom
                if p1['longitude'] < p2['longitude']:
                    approacher = p1['name']
                    approached = p2['name']
                else:
                    approacher = p2['name']
                    approached = p1['name']
                
                approaching.append({
                    "planet1": approacher,
                    "planet2": approached,
                    "distance": round(distance, 2),
                    "relationship": f"{approacher} approaches {approached}",
                    "orb_type": "close" if distance <= 5 else "moderate"
                })
    
    return approaching
