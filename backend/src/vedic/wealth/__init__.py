"""
Wealth Analysis Module

Contains D3 (Dreshkana/Decanate) wealth analysis techniques:
- 5-rule wealth indicator system
- Wealth dasha planet identification
- Overall wealth potential scoring
"""

from .d3_analysis import (
    D3WealthIndicator,
    D3WealthAnalysis,
    analyze_d3_wealth,
    KENDRAS,
    TRIKONAS
)

__all__ = [
    'D3WealthIndicator',
    'D3WealthAnalysis',
    'analyze_d3_wealth',
    'KENDRAS',
    'TRIKONAS',
]
