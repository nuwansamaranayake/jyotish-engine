"""
Marriage Prediction Module

Comprehensive marriage analysis using multiple Vedic astrology systems:
- Confidence scoring (5-layer system)
- Timing window fusion
- Kuja Dosha (Manglik) analysis
- Birth time sensitivity assessment
- Nakshatra activation timing
- Transit overlays

Integrates KP, Parashari, Jaimini, Nadi, and Varshaphal systems.
"""

from .confidence_scorer import (
    MarriageConfidenceScorer,
    calculate_marriage_confidence,
    MarriageConfidenceResult
)

from .kuja_dosha import (
    KujaDoshaCalculator,
    calculate_kuja_dosha,
    KujaDoshaResult
)

from .birth_time_sensitivity import (
    BirthTimeSensitivityAnalyzer,
    analyze_birth_time_sensitivity,
    BirthTimeSensitivityResult
)

from .timing_fusion import (
    TimingFusionEngine,
    analyze_marriage_timing,
    TimingFusionResult,
    TimingWindow
)

__all__ = [
    'MarriageConfidenceScorer',
    'calculate_marriage_confidence',
    'MarriageConfidenceResult',
    'KujaDoshaCalculator',
    'calculate_kuja_dosha',
    'KujaDoshaResult',
    'BirthTimeSensitivityAnalyzer',
    'analyze_birth_time_sensitivity',
    'BirthTimeSensitivityResult',
    'TimingFusionEngine',
    'analyze_marriage_timing',
    'TimingFusionResult',
    'TimingWindow'
]
