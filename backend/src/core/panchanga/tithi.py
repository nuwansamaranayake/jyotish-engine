"""
Tithi Computation

Tithi = lunar phase angle / 12 degrees.
30 tithis per synodic month (Shukla 1-15, Krishna 1-15).
"""

import math

import swisseph as swe

from src.core.panchanga.constants import (
    TITHI_DEITIES,
    TITHI_LORDS,
    TITHI_NAMES,
    TITHI_QUALITY,
    get_ayanamsa_id,
)
from src.core.panchanga.transition import find_transition_time


def _elongation(jd: float) -> float:
    """Moon - Sun elongation in degrees [0, 360)."""
    sun_lon = swe.calc_ut(jd, swe.SUN)[0][0]
    moon_lon = swe.calc_ut(jd, swe.MOON)[0][0]
    return (moon_lon - sun_lon) % 360.0


def compute_tithi(jd: float) -> dict:
    """
    Compute tithi at a given Julian Day.

    Returns:
        dict with number (1-15), name, paksha, lord, deity, quality,
        elapsed_degrees, remaining_degrees.
    """
    elong = _elongation(jd)

    # tithi_index: 0-29  (0 = first Shukla Pratipada)
    tithi_index = int(elong / 12.0)
    if tithi_index >= 30:
        tithi_index = 29

    # Paksha
    if tithi_index < 15:
        paksha = "Shukla"
        tithi_num = tithi_index + 1  # 1-15
    else:
        paksha = "Krishna"
        tithi_num = tithi_index - 15 + 1  # 1-15

    # Name
    if tithi_index == 14:
        name = "Purnima"
    elif tithi_index == 29:
        name = "Amavasya"
    else:
        name = TITHI_NAMES[min(tithi_num - 1, 14)]

    # Progress within this tithi
    elapsed = elong - tithi_index * 12.0
    remaining = 12.0 - elapsed

    # Quality
    q = TITHI_QUALITY.get(tithi_num, 0)
    quality = "auspicious" if q > 0 else ("inauspicious" if q < 0 else "mixed")

    return {
        "number": tithi_num,
        "name": name,
        "paksha": paksha,
        "lord": TITHI_LORDS[(tithi_num - 1) % 7],
        "deity": TITHI_DEITIES[min(tithi_num - 1, 14)],
        "quality": quality,
        "elapsed_degrees": round(elapsed, 4),
        "remaining_degrees": round(remaining, 4),
    }


def compute_tithi_end_time(
    jd: float, tz_str: str, search_hours: float = 48.0
) -> str:
    """
    Find when the current tithi ends (ISO string in local timezone).

    Binary search for the next 12-degree boundary crossing.
    """
    elong_now = _elongation(jd)
    current_boundary = math.floor(elong_now / 12.0) * 12.0
    next_boundary = current_boundary + 12.0

    def _distance_to_boundary(t: float) -> float:
        e = _elongation(t)
        # Signed distance: positive means we haven't crossed yet
        d = (next_boundary - e) % 360.0
        return d

    end_jd = find_transition_time(
        jd, jd + search_hours / 24.0, _distance_to_boundary
    )

    if end_jd is None:
        return ""

    from src.core.panchanga.sunrise import _jd_to_datetime_utc
    from zoneinfo import ZoneInfo

    dt_utc = _jd_to_datetime_utc(end_jd)
    dt_local = dt_utc.astimezone(ZoneInfo(tz_str))
    return dt_local.isoformat(timespec="seconds")
