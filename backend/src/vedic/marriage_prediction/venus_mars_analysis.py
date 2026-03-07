"""
Venus-Mars Distance Analysis Module

Determines who initiates relationships based on zodiacal distance between Venus and Mars.
"""

from dataclasses import dataclass
from typing import Dict


@dataclass
class VenusMarsDistanceResult:
    """Result of Venus-Mars distance analysis"""
    venus_longitude: float
    mars_longitude: float
    venus_to_mars_distance: float
    mars_to_venus_distance: float
    initiator: str  # "Male/Mars" or "Female/Venus"
    approach_type: str
    arranged_marriage_scenario: str
    interpretation: str


def calculate_venus_mars_distance(
    venus_longitude: float, 
    mars_longitude: float
) -> VenusMarsDistanceResult:
    """
    Calculate who approaches whom in relationship.
    
    Rule: The planet that is CLOSER to the other (shorter distance traveling forward)
    is the one who will initiate/approach.
    
    If Mars is closer to Venus -> Man approaches woman
    If Venus is closer to Mars -> Woman approaches man
    
    Args:
        venus_longitude: Venus absolute longitude (0-360)
        mars_longitude: Mars absolute longitude (0-360)
    
    Returns:
        VenusMarsDistanceResult with analysis
    
    Example:
        >>> result = calculate_venus_mars_distance(45.0, 120.0)
        >>> result.initiator
        'Female/Venus'
    """
    # Calculate both distances (forward motion)
    venus_to_mars = (mars_longitude - venus_longitude) % 360
    mars_to_venus = (venus_longitude - mars_longitude) % 360
    
    if mars_to_venus < venus_to_mars:
        initiator = "Male/Mars"
        approach_type = "Man approaches woman"
        arranged = "Boy's family approaches girl's family"
        interpretation = (
            f"Mars is {mars_to_venus:.1f}° from Venus (closer), "
            f"while Venus is {venus_to_mars:.1f}° from Mars. "
            "The male energy initiates the relationship."
        )
    else:
        initiator = "Female/Venus"
        approach_type = "Woman approaches man"
        arranged = "Girl's family approaches boy's family"
        interpretation = (
            f"Venus is {venus_to_mars:.1f}° from Mars (closer), "
            f"while Mars is {mars_to_venus:.1f}° from Venus. "
            "The female energy initiates the relationship."
        )
    
    return VenusMarsDistanceResult(
        venus_longitude=venus_longitude,
        mars_longitude=mars_longitude,
        venus_to_mars_distance=round(venus_to_mars, 2),
        mars_to_venus_distance=round(mars_to_venus, 2),
        initiator=initiator,
        approach_type=approach_type,
        arranged_marriage_scenario=arranged,
        interpretation=interpretation
    )


def calculate_venus_mars_from_planets(planets: Dict[str, Dict]) -> VenusMarsDistanceResult:
    """
    Calculate Venus-Mars distance from planet dictionary.
    
    Args:
        planets: Dictionary with planet data containing 'longitude' key
                 Expected keys: 'Venus', 'Mars'
    
    Returns:
        VenusMarsDistanceResult
    
    Raises:
        ValueError: If Venus or Mars data not found
    """
    if 'Venus' not in planets or 'Mars' not in planets:
        raise ValueError("Venus and Mars data required for analysis")
    
    venus_long = planets['Venus']['longitude']
    mars_long = planets['Mars']['longitude']
    
    return calculate_venus_mars_distance(venus_long, mars_long)
