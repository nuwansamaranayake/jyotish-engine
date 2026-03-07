"""
Nakshatra Computation

Nakshatra = sidereal Moon longitude / (360/27).
27 nakshatras, each 13°20', with 4 padas of 3°20' each.
"""

import math

import swisseph as swe

from src.core.panchanga.constants import (
    NAKSHATRA_DATA,
    NAKSHATRA_SPAN,
    get_ayanamsa_id,
)
from src.core.panchanga.transition import find_transition_time


def _sidereal_moon(jd: float) -> float:
    """Sidereal Moon longitude [0, 360)."""
    moon_lon = swe.calc_ut(jd, swe.MOON)[0][0]
    ayanamsa = swe.get_ayanamsa_ut(jd)
    return (moon_lon - ayanamsa) % 360.0


def compute_nakshatra(jd: float) -> dict:
    """
    Compute nakshatra at a given Julian Day.

    Returns:
        dict with number (1-27), name, pada (1-4), lord, deity, gana,
        degree_in_nakshatra.
    """
    moon_sid = _sidereal_moon(jd)

    nak_index = int(moon_sid / NAKSHATRA_SPAN)
    if nak_index >= 27:
        nak_index = 26

    degree_in_nak = moon_sid - nak_index * NAKSHATRA_SPAN
    pada = min(int(degree_in_nak / (NAKSHATRA_SPAN / 4.0)) + 1, 4)

    data = NAKSHATRA_DATA[nak_index]

    return {
        "number": nak_index + 1,
        "name": data["name"],
        "pada": pada,
        "lord": data["lord"],
        "deity": data["deity"],
        "gana": data["gana"],
        "degree_in_nakshatra": round(degree_in_nak, 4),
    }


def compute_nakshatra_end_time(
    jd: float, tz_str: str, search_hours: float = 48.0
) -> str:
    """Find when the current nakshatra ends."""
    moon_sid_now = _sidereal_moon(jd)
    current_boundary = math.floor(moon_sid_now / NAKSHATRA_SPAN) * NAKSHATRA_SPAN
    next_boundary = current_boundary + NAKSHATRA_SPAN

    def _distance(t: float) -> float:
        m = _sidereal_moon(t)
        return (next_boundary - m) % 360.0

    end_jd = find_transition_time(jd, jd + search_hours / 24.0, _distance)

    if end_jd is None:
        return ""

    from src.core.panchanga.sunrise import _jd_to_datetime_utc
    from zoneinfo import ZoneInfo

    dt_utc = _jd_to_datetime_utc(end_jd)
    dt_local = dt_utc.astimezone(ZoneInfo(tz_str))
    return dt_local.isoformat(timespec="seconds")
