"""
Yoga Computation

Yoga = (sidereal_Sun + sidereal_Moon) mod 360 / (360/27).
27 nitya yogas.
"""

import math

import swisseph as swe

from src.core.panchanga.constants import YOGA_NAMES, YOGA_QUALITY, YOGA_SPAN
from src.core.panchanga.transition import find_transition_time


def _yoga_sum(jd: float) -> float:
    """(Sidereal Sun + Sidereal Moon) mod 360."""
    sun_lon = swe.calc_ut(jd, swe.SUN)[0][0]
    moon_lon = swe.calc_ut(jd, swe.MOON)[0][0]
    ayanamsa = swe.get_ayanamsa_ut(jd)
    sun_sid = (sun_lon - ayanamsa) % 360.0
    moon_sid = (moon_lon - ayanamsa) % 360.0
    return (sun_sid + moon_sid) % 360.0


def compute_yoga(jd: float) -> dict:
    """
    Compute yoga at a given Julian Day.

    Returns:
        dict with number (1-27), name, quality.
    """
    total = _yoga_sum(jd)
    yoga_index = int(total / YOGA_SPAN)
    if yoga_index >= 27:
        yoga_index = 26

    q = YOGA_QUALITY.get(yoga_index + 1, 0)
    quality = "auspicious" if q > 0 else ("inauspicious" if q < 0 else "mixed")

    return {
        "number": yoga_index + 1,
        "name": YOGA_NAMES[yoga_index],
        "quality": quality,
    }


def compute_yoga_end_time(
    jd: float, tz_str: str, search_hours: float = 48.0
) -> str:
    """Find when the current yoga ends."""
    total_now = _yoga_sum(jd)
    current_boundary = math.floor(total_now / YOGA_SPAN) * YOGA_SPAN
    next_boundary = current_boundary + YOGA_SPAN

    def _distance(t: float) -> float:
        s = _yoga_sum(t)
        return (next_boundary - s) % 360.0

    end_jd = find_transition_time(jd, jd + search_hours / 24.0, _distance)

    if end_jd is None:
        return ""

    from src.core.panchanga.sunrise import _jd_to_datetime_utc
    from zoneinfo import ZoneInfo

    dt_utc = _jd_to_datetime_utc(end_jd)
    dt_local = dt_utc.astimezone(ZoneInfo(tz_str))
    return dt_local.isoformat(timespec="seconds")
