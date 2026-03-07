"""
Karana Computation

Karana = half-tithi = Moon-Sun elongation / 6 degrees.
60 karanas per synodic month: Kimstughna + 7 movable × 8 + Shakuni + Chatushpada + Naga.
"""

import math

import swisseph as swe

from src.core.panchanga.constants import (
    FIXED_KARANAS,
    KARANA_QUALITY,
    MOVABLE_KARANAS,
)
from src.core.panchanga.transition import find_transition_time


def _elongation(jd: float) -> float:
    """Moon - Sun elongation [0, 360)."""
    sun_lon = swe.calc_ut(jd, swe.SUN)[0][0]
    moon_lon = swe.calc_ut(jd, swe.MOON)[0][0]
    return (moon_lon - sun_lon) % 360.0


def _karana_name(karana_index: int) -> str:
    """
    Map karana index (0-59) to name.

    Layout:
      0: Kimstughna (fixed, first half of Shukla Pratipada)
      1-56: 7 movable karanas cycling 8 times
      57: Shakuni
      58: Chatushpada
      59: Naga
    """
    if karana_index == 0:
        return "Kimstughna"
    if karana_index <= 56:
        return MOVABLE_KARANAS[(karana_index - 1) % 7]
    # 57, 58, 59
    return FIXED_KARANAS[karana_index - 57]


def compute_karana(jd: float) -> dict:
    """
    Compute karana at a given Julian Day.

    Returns:
        dict with number (1-60), name, quality.
    """
    elong = _elongation(jd)
    karana_index = int(elong / 6.0)
    if karana_index >= 60:
        karana_index = 59

    name = _karana_name(karana_index)
    q = KARANA_QUALITY.get(name, 0)
    quality = "auspicious" if q > 0 else ("inauspicious" if q < 0 else "mixed")

    return {
        "number": karana_index + 1,
        "name": name,
        "quality": quality,
    }


def compute_karana_end_time(
    jd: float, tz_str: str, search_hours: float = 24.0
) -> str:
    """Find when the current karana ends."""
    elong_now = _elongation(jd)
    current_boundary = math.floor(elong_now / 6.0) * 6.0
    next_boundary = current_boundary + 6.0

    def _distance(t: float) -> float:
        e = _elongation(t)
        return (next_boundary - e) % 360.0

    end_jd = find_transition_time(jd, jd + search_hours / 24.0, _distance)

    if end_jd is None:
        return ""

    from src.core.panchanga.sunrise import _jd_to_datetime_utc
    from zoneinfo import ZoneInfo

    dt_utc = _jd_to_datetime_utc(end_jd)
    dt_local = dt_utc.astimezone(ZoneInfo(tz_str))
    return dt_local.isoformat(timespec="seconds")
