"""
Jaimini Astrology Module

Implements Jaimini techniques including:
- Upapada Lagna (UL) - Marriage lagna
- A7 Arudha - Perceived marriage image
- Argala (Intervention)
- Special aspects and connections
"""

from .upapada_calculator import (
    UpapadaCalculator,
    calculate_upapada_lagna,
    calculate_a7_arudha,
    UpapadaLagnaResult,
    A7ArudhaResult
)

__all__ = [
    'UpapadaCalculator',
    'calculate_upapada_lagna',
    'calculate_a7_arudha',
    'UpapadaLagnaResult',
    'A7ArudhaResult'
]
