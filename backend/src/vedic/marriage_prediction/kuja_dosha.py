"""
Kuja Dosha (Manglik) Calculator

Analyzes Mars position for compatibility concerns. This is informational
and NOT a marriage blocker in modern interpretations.

Mars in houses 2, 4, 7, 8, 12 from Lagna indicates Kuja Dosha.

Mitigating factors:
- D9 cancellation
- Jupiter aspect on Mars
- Mars exalted in 8th
- Mars in own/friend sign
- Partner also has Mars in similar position
"""

import logging
from typing import Dict, List
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class DoshaSeverity(Enum):
    """Kuja Dosha severity levels."""
    NONE = "None"
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


@dataclass
class KujaDoshaResult:
    """Kuja Dosha analysis result."""
    present: bool
    severity: DoshaSeverity
    mars_d1_house: int
    mars_d1_sign: str
    mars_d1_dignity: str
    mars_d9_house: int
    mars_d9_sign: str
    mitigations: List[str]
    recommendation: str
    note: str


class KujaDoshaCalculator:
    """
    Calculator for Kuja Dosha (Manglik) analysis.
    
    Provides informational compatibility assessment, not a blocker.
    """
    
    DOSHA_HOUSES = [2, 4, 7, 8, 12]
    
    def __init__(self, chart_data: Dict):
        """Initialize with chart data."""
        self.d1_chart = chart_data.get('charts', {}).get('d1_lagna', {})
        self.d9_chart = chart_data.get('charts', {}).get('d9_navamsa', {})
        
    def calculate_kuja_dosha(self) -> KujaDoshaResult:
        """Calculate complete Kuja Dosha analysis."""
        logger.info("Calculating Kuja Dosha")
        
        # Find Mars in D1
        mars_d1 = self._find_planet(self.d1_chart, 'Mars')
        if not mars_d1:
            return self._error_result("Mars not found in D1 chart")
        
        mars_d1_house = mars_d1.get('house', 0)
        mars_d1_sign = mars_d1.get('sign', mars_d1.get('sign_name', 'Unknown'))
        mars_d1_dignity = mars_d1.get('dignity', 'Neutral')
        
        # Check if dosha present in D1
        d1_dosha = mars_d1_house in self.DOSHA_HOUSES
        
        # Find Mars in D9
        mars_d9 = self._find_planet(self.d9_chart, 'Mars')
        mars_d9_house = mars_d9.get('house', 0) if mars_d9 else 0
        mars_d9_sign = mars_d9.get('sign', mars_d9.get('sign_name', 'Unknown')) if mars_d9 else 'Unknown'
        
        # Check D9 cancellation
        d9_cancellation = mars_d9_house not in self.DOSHA_HOUSES if mars_d9 else False
        
        # Identify mitigations
        mitigations = self._identify_mitigations(
            mars_d1, mars_d1_house, mars_d1_dignity, d9_cancellation
        )
        
        # Calculate severity
        severity = self._calculate_severity(d1_dosha, len(mitigations))
        
        # Generate recommendation
        recommendation = self._generate_recommendation(severity, mitigations)
        
        return KujaDoshaResult(
            present=d1_dosha,
            severity=severity,
            mars_d1_house=mars_d1_house,
            mars_d1_sign=mars_d1_sign,
            mars_d1_dignity=mars_d1_dignity,
            mars_d9_house=mars_d9_house,
            mars_d9_sign=mars_d9_sign,
            mitigations=mitigations,
            recommendation=recommendation,
            note="This is compatibility information, not a marriage blocker. "\
                 "Modern interpretations emphasize spiritual compatibility over dosha matching."
        )
    
    def _find_planet(self, chart: Dict, planet_name: str) -> Dict:
        """Find planet in chart."""
        planets = chart.get('planets', [])
        for planet in planets:
            if planet.get('name') == planet_name or planet.get('planet') == planet_name:
                return planet
        return {}
    
    def _identify_mitigations(
        self, mars_data: Dict, house: int, dignity: str, d9_cancellation: bool
    ) -> List[str]:
        """Identify mitigating factors."""
        mitigations = []
        
        # D9 cancellation
        if d9_cancellation:
            mitigations.append("D9 cancellation present - major mitigation")
        
        # Mars exalted in 8th
        if house == 8 and dignity == 'Exalted':
            mitigations.append("Mars exalted in 8th - transforms negative to positive")
        
        # Mars in own/friend sign
        if dignity in ['Own', 'Friend']:
            mitigations.append(f"Mars in favorable dignity ({dignity})")
        
        # Jupiter aspect (would need to check)
        # Placeholder: assume Jupiter aspect possible
        mitigations.append("Check Jupiter aspect on Mars for additional mitigation")
        
        # Partner matching
        mitigations.append("Compatibility increases if partner also has similar Mars placement")
        
        return mitigations
    
    def _calculate_severity(self, dosha_present: bool, mitigation_count: int) -> DoshaSeverity:
        """Calculate severity level."""
        if not dosha_present:
            return DoshaSeverity.NONE
        elif mitigation_count >= 3:
            return DoshaSeverity.LOW
        elif mitigation_count >= 1:
            return DoshaSeverity.MEDIUM
        else:
            return DoshaSeverity.HIGH
    
    def _generate_recommendation(self, severity: DoshaSeverity, mitigations: List[str]) -> str:
        """Generate recommendation."""
        if severity == DoshaSeverity.NONE:
            return "No Kuja Dosha present"
        elif severity == DoshaSeverity.LOW:
            return "Informational only - mitigating factors present, not a concern"
        elif severity == DoshaSeverity.MEDIUM:
            return "Moderate dosha - consider in compatibility analysis but not disqualifying"
        else:
            return "Strong dosha - important for compatibility matching but not a marriage blocker"
    
    def _error_result(self, error: str) -> KujaDoshaResult:
        """Return error result."""
        return KujaDoshaResult(
            present=False,
            severity=DoshaSeverity.NONE,
            mars_d1_house=0,
            mars_d1_sign="Unknown",
            mars_d1_dignity="Unknown",
            mars_d9_house=0,
            mars_d9_sign="Unknown",
            mitigations=[],
            recommendation=f"Error: {error}",
            note="Analysis incomplete due to missing data"
        )


def calculate_kuja_dosha(chart_data: Dict) -> KujaDoshaResult:
    """Convenience function to calculate Kuja Dosha."""
    calculator = KujaDoshaCalculator(chart_data)
    return calculator.calculate_kuja_dosha()
