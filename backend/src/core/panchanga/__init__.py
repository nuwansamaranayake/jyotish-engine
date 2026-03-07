"""
Panchanga Computation Package

Pure computation module for Vedic daily almanac (panchanga) calculations.
No database, no API framework — just math.

Usage:
    from src.core.panchanga import PanchangaCalculator

    calc = PanchangaCalculator()
    result = calc.compute_panchanga(dt, lat, lon, tz_str)
"""

from src.core.panchanga.calculator import PanchangaCalculator

__all__ = ["PanchangaCalculator"]
