"""
Sunrise/Sunset Computation via Swiss Ephemeris

Uses swe.rise_trans() for accurate sunrise/sunset with atmospheric refraction.
All internal computation in Julian Day (UTC). Timezone conversion only for output.
"""

import math
from datetime import datetime, timedelta
from typing import Tuple
from zoneinfo import ZoneInfo

import swisseph as swe

from src.config.settings import settings

# Atmospheric pressure (mbar) and temperature (C) for refraction model
_ATMOS_PRESSURE = 1013.25
_ATMOS_TEMP = 15.0


def _ensure_ephe_path():
    """Set ephemeris path if not already set."""
    swe.set_ephe_path(settings.ephemeris_path)


def _jd_to_datetime_utc(jd: float) -> datetime:
    """Convert Julian Day to UTC datetime."""
    y, m, d, h = swe.revjul(jd)
    hour = int(h)
    frac = h - hour
    minute = int(frac * 60)
    frac2 = frac * 60 - minute
    second = int(frac2 * 60)
    micro = int((frac2 * 60 - second) * 1_000_000)
    return datetime(y, m, d, hour, minute, second, micro, tzinfo=ZoneInfo("UTC"))


def datetime_to_jd(dt: datetime, tz_str: str) -> float:
    """
    Convert a naive or aware datetime to Julian Day (UTC).

    If dt is naive, it is interpreted as local time in tz_str.
    """
    if dt.tzinfo is None:
        tz = ZoneInfo(tz_str)
        dt = dt.replace(tzinfo=tz)
    dt_utc = dt.astimezone(ZoneInfo("UTC"))
    hour_dec = (
        dt_utc.hour
        + dt_utc.minute / 60.0
        + dt_utc.second / 3600.0
        + dt_utc.microsecond / 3_600_000_000.0
    )
    return swe.julday(dt_utc.year, dt_utc.month, dt_utc.day, hour_dec, swe.GREG_CAL)


def compute_sunrise_sunset(
    jd: float, lat: float, lon: float, tz_str: str
) -> dict:
    """
    Compute sunrise and sunset for the date containing jd at (lat, lon).

    Uses Swiss Ephemeris swe.rise_trans with upper-limb and atmospheric refraction.

    Args:
        jd: Julian Day (UTC, typically at 0h of the date or sunrise search start)
        lat: Geographic latitude
        lon: Geographic longitude
        tz_str: IANA timezone string

    Returns:
        dict with sunrise_jd, sunset_jd, sunrise, sunset (ISO strings),
        day_duration_hours, night_duration_hours, sunrise_dt, sunset_dt
    """
    _ensure_ephe_path()

    # swe.rise_trans signature: (tjdut, body, rsmi, geopos, atpress, attemp, flags)
    # geopos is a sequence: [longitude, latitude, altitude]
    # We compute sunrise from midnight UTC of the relevant date.
    tz = ZoneInfo(tz_str)
    dt_utc = _jd_to_datetime_utc(jd)
    dt_local = dt_utc.astimezone(tz)
    local_midnight = dt_local.replace(hour=0, minute=0, second=0, microsecond=0)
    jd_start = datetime_to_jd(local_midnight, tz_str)

    geopos = (lon, lat, 0.0)

    # Sunrise — upper limb with atmospheric refraction (standard Hindu sunrise)
    rise_flag = swe.CALC_RISE
    sr_result = swe.rise_trans(
        jd_start, swe.SUN, rise_flag, geopos,
        _ATMOS_PRESSURE, _ATMOS_TEMP
    )
    sunrise_jd = sr_result[1][0]

    # Sunset — upper limb with atmospheric refraction
    set_flag = swe.CALC_SET
    ss_result = swe.rise_trans(
        sunrise_jd, swe.SUN, set_flag, geopos,
        _ATMOS_PRESSURE, _ATMOS_TEMP
    )
    sunset_jd = ss_result[1][0]

    # Convert to local datetimes
    sunrise_dt = _jd_to_datetime_utc(sunrise_jd).astimezone(tz)
    sunset_dt = _jd_to_datetime_utc(sunset_jd).astimezone(tz)

    day_seconds = (sunset_jd - sunrise_jd) * 86400.0
    day_hours = day_seconds / 3600.0

    # Next sunrise for night duration
    next_sr_result = swe.rise_trans(
        sunset_jd, swe.SUN, rise_flag, geopos,
        _ATMOS_PRESSURE, _ATMOS_TEMP
    )
    next_sunrise_jd = next_sr_result[1][0]
    night_seconds = (next_sunrise_jd - sunset_jd) * 86400.0
    night_hours = night_seconds / 3600.0

    return {
        "sunrise_jd": sunrise_jd,
        "sunset_jd": sunset_jd,
        "next_sunrise_jd": next_sunrise_jd,
        "sunrise": sunrise_dt.strftime("%H:%M:%S%z"),
        "sunset": sunset_dt.strftime("%H:%M:%S%z"),
        "sunrise_dt": sunrise_dt,
        "sunset_dt": sunset_dt,
        "day_duration_hours": round(day_hours, 4),
        "night_duration_hours": round(night_hours, 4),
    }
