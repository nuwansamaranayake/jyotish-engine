"""
Birth Time Sensitivity Analyzer

Assesses reliability of timing predictions based on birth time accuracy.

Key Factors:
- Lagna degree proximity to sign boundaries
- D9 Navamsa sensitivity (3°20' divisions)
- D60 Shastiamsa sensitivity (0.5° = 48 seconds)

Integration with rectification module for recommendations.
"""

import logging
from typing import Dict, Optional, List
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class TimingConfidence(Enum):
    """Timing prediction confidence levels."""
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


@dataclass
class BirthTimeSensitivityResult:
    """Birth time sensitivity analysis result."""
    # Lagna Analysis
    lagna_degree: float
    sign_boundary_risk: str
    sign_boundary_note: str
    
    # D9 Sensitivity
    d9_sensitivity: str
    planets_near_d9_boundaries: List[str]
    
    # D60 Sensitivity
    d60_sensitivity: str
    
    # Overall Assessment
    timing_confidence: TimingConfidence
    confidence_note: str
    rectification_recommended: bool
    rectification_score: Optional[float]


class BirthTimeSensitivityAnalyzer:
    """
    Analyzer for birth time sensitivity.
    
    Determines how reliable timing predictions are based on
    birth time accuracy and chart sensitivity.
    """
    
    def __init__(self, chart_data: Dict):
        """Initialize with chart data."""
        self.chart_data = chart_data
        self.d1_chart = chart_data.get('charts', {}).get('d1_lagna', {})
        self.d9_chart = chart_data.get('charts', {}).get('d9_navamsa', {})
        self.d60_chart = chart_data.get('charts', {}).get('d60_shashtiamsa', {})
        self.rectification_data = chart_data.get('rectification', {})
    
    def analyze_sensitivity(self) -> BirthTimeSensitivityResult:
        """Perform complete sensitivity analysis."""
        logger.info("Analyzing birth time sensitivity")
        
        # Analyze Lagna degree
        lagna_degree, sign_boundary_risk, sign_boundary_note = self._analyze_lagna_degree()
        
        # Analyze D9 sensitivity
        d9_sensitivity, planets_near_d9 = self._analyze_d9_sensitivity()
        
        # Analyze D60 sensitivity
        d60_sensitivity = self._analyze_d60_sensitivity()
        
        # Determine overall timing confidence
        timing_confidence = self._determine_timing_confidence(
            sign_boundary_risk, d9_sensitivity
        )
        
        # Generate confidence note
        confidence_note = self._generate_confidence_note(timing_confidence)
        
        # Check if rectification recommended
        rectification_recommended = timing_confidence != TimingConfidence.HIGH
        
        # Get rectification score if available
        rectification_score = self.rectification_data.get('confidence_score')
        
        return BirthTimeSensitivityResult(
            lagna_degree=lagna_degree,
            sign_boundary_risk=sign_boundary_risk,
            sign_boundary_note=sign_boundary_note,
            d9_sensitivity=d9_sensitivity,
            planets_near_d9_boundaries=planets_near_d9,
            d60_sensitivity=d60_sensitivity,
            timing_confidence=timing_confidence,
            confidence_note=confidence_note,
            rectification_recommended=rectification_recommended,
            rectification_score=rectification_score
        )
    
    def _analyze_lagna_degree(self) -> tuple:
        """Analyze Lagna degree proximity to sign boundaries."""
        ascendant = self.d1_chart.get('ascendant', 0.0)
        if isinstance(ascendant, dict):
            lagna_longitude = ascendant.get('longitude', 0.0)
        else:
            lagna_longitude = float(ascendant)
        
        # Calculate degree within sign (0-30)
        lagna_degree = lagna_longitude % 30
        
        # Assess boundary risk
        if lagna_degree < 1.0:
            risk = "High"
            note = "Lagna within 1° of sign boundary - even 4 minutes error changes sign"
        elif lagna_degree > 29.0:
            risk = "High"
            note = "Lagna within 1° of sign boundary - even 4 minutes error changes sign"
        elif lagna_degree < 2.0 or lagna_degree > 28.0:
            risk = "Medium"
            note = "Lagna within 2° of sign boundary - 8 minute error changes sign"
        else:
            risk = "Low"
            note = "Lagna safely within sign boundaries"
        
        return lagna_degree, risk, note
    
    def _analyze_d9_sensitivity(self) -> tuple:
        """Analyze D9 Navamsa sensitivity."""
        # Each navamsa is 3°20' (3.333...) wide
        # Planets within 20 arcminutes (0.333°) of boundary are sensitive
        
        sensitive_planets = []
        
        # Check marriage-related planets
        planets_to_check = ['Venus', 'Jupiter', 'Mars']  # Key for marriage
        
        planets = self.d1_chart.get('planets', [])
        for planet_data in planets:
            planet_name = planet_data.get('name') or planet_data.get('planet')
            if planet_name not in planets_to_check:
                continue
            
            longitude = planet_data.get('longitude', 0.0)
            navamsa_position = (longitude * 9) % 30  # Position in navamsa
            
            # Check if within 20' (0.333°) of navamsa boundary
            boundary_distance = min(navamsa_position % 3.333, 3.333 - (navamsa_position % 3.333))
            
            if boundary_distance < 0.333:
                sensitive_planets.append(planet_name)
        
        # Determine overall sensitivity
        if len(sensitive_planets) >= 2:
            sensitivity = "High"
        elif len(sensitive_planets) == 1:
            sensitivity = "Medium"
        else:
            sensitivity = "Low"
        
        return sensitivity, sensitive_planets
    
    def _analyze_d60_sensitivity(self) -> str:
        """Analyze D60 Shastiamsa sensitivity."""
        # D60 divisions are 0.5° (30 arcminutes) each
        # Even 48 seconds of birth time error changes D60 division
        
        # If D60 chart is being used heavily for timing, sensitivity is high
        if self.d60_chart:
            return "High - D60 requires very accurate birth time (±48 seconds)"
        else:
            return "Not applicable - D60 not used in analysis"
    
    def _determine_timing_confidence(
        self, sign_boundary_risk: str, d9_sensitivity: str
    ) -> TimingConfidence:
        """Determine overall timing confidence."""
        if sign_boundary_risk == "High" or d9_sensitivity == "High":
            return TimingConfidence.LOW
        elif sign_boundary_risk == "Medium" or d9_sensitivity == "Medium":
            return TimingConfidence.MEDIUM
        else:
            return TimingConfidence.HIGH
    
    def _generate_confidence_note(self, confidence: TimingConfidence) -> str:
        """Generate confidence note."""
        notes = {
            TimingConfidence.HIGH: "Birth time appears reliable for timing predictions",
            TimingConfidence.MEDIUM: "Timing predictions reasonably reliable, but rectification would improve accuracy",
            TimingConfidence.LOW: "Birth time rectification strongly recommended before relying on timing predictions"
        }
        return notes[confidence]


def analyze_birth_time_sensitivity(chart_data: Dict) -> BirthTimeSensitivityResult:
    """Convenience function to analyze birth time sensitivity."""
    analyzer = BirthTimeSensitivityAnalyzer(chart_data)
    return analyzer.analyze_sensitivity()
