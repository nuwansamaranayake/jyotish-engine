"""
Panchanga Calculator — Main Orchestrator

Computes complete panchanga for a location and date/time.
Two modes:
  1. Single moment: compute_panchanga(dt, lat, lon, tz) → snapshot
  2. Date range:    compute_panchanga_range(start, end, ...) → timeline

Pure computation. No database, no API framework.
"""

import logging
from datetime import date, datetime, timedelta
from typing import List, Optional
from zoneinfo import ZoneInfo

import swisseph as swe

from src.config.settings import settings
from src.core.panchanga.constants import (
    SIGN_LORDS,
    SIGN_NAMES,
    VARA_DATA,
    get_ayanamsa_id,
)
from src.core.panchanga.karana import compute_karana, compute_karana_end_time
from src.core.panchanga.nakshatra import compute_nakshatra, compute_nakshatra_end_time
from src.core.panchanga.segments import compute_all_segments
from src.core.panchanga.sunrise import compute_sunrise_sunset, datetime_to_jd
from src.core.panchanga.tithi import compute_tithi, compute_tithi_end_time
from src.core.panchanga.yoga import compute_yoga, compute_yoga_end_time

logger = logging.getLogger(__name__)

# Planet IDs for graha positions
_GRAHA_IDS = [
    (swe.SUN, "Sun"),
    (swe.MOON, "Moon"),
    (swe.MARS, "Mars"),
    (swe.MERCURY, "Mercury"),
    (swe.JUPITER, "Jupiter"),
    (swe.VENUS, "Venus"),
    (swe.SATURN, "Saturn"),
    (swe.MEAN_NODE, "Rahu"),  # Mean Rahu
]


class PanchangaCalculator:
    """
    Computes complete panchanga for a location and date/time.

    Thread-safe for read operations (Swiss Ephemeris is process-global
    but set_sid_mode is called once per computation).
    """

    def __init__(self, ayanamsa: str = "lahiri"):
        self.ayanamsa = ayanamsa.lower()
        swe.set_ephe_path(settings.ephemeris_path)

    def _setup_ayanamsa(self):
        """Set ayanamsa mode for sidereal calculations."""
        aid = get_ayanamsa_id(self.ayanamsa)
        swe.set_sid_mode(aid)

    def compute_panchanga(
        self,
        dt: datetime,
        lat: float,
        lon: float,
        tz_str: str,
    ) -> dict:
        """
        Full panchanga for a single moment.

        Args:
            dt: Naive datetime (interpreted as local time in tz_str)
            lat: Geographic latitude
            lon: Geographic longitude
            tz_str: IANA timezone string

        Returns:
            Complete panchanga dict matching PanchangaResponse schema.
        """
        self._setup_ayanamsa()

        # Julian Day
        jd = datetime_to_jd(dt, tz_str)

        # Sunrise/Sunset for this date
        sun_data = compute_sunrise_sunset(jd, lat, lon, tz_str)

        # Core five elements
        tithi_data = compute_tithi(jd)
        tithi_data["end_time"] = compute_tithi_end_time(jd, tz_str)

        nak_data = compute_nakshatra(jd)
        nak_data["end_time"] = compute_nakshatra_end_time(jd, tz_str)

        yoga_data = compute_yoga(jd)
        yoga_data["end_time"] = compute_yoga_end_time(jd, tz_str)

        karana_data = compute_karana(jd)
        karana_data["end_time"] = compute_karana_end_time(jd, tz_str)

        # Vara (weekday)
        tz = ZoneInfo(tz_str)
        if dt.tzinfo is None:
            local_dt = dt.replace(tzinfo=tz)
        else:
            local_dt = dt.astimezone(tz)
        weekday = local_dt.weekday()  # 0=Monday
        vara_info = VARA_DATA[weekday]
        vara_data = {
            "number": weekday + 1,
            "name": vara_info["name"],
            "sanskrit": vara_info["sanskrit"],
            "lord": vara_info["lord"],
        }

        # Time segments
        sunrise_dt = sun_data["sunrise_dt"]
        sunset_dt = sun_data["sunset_dt"]
        # Compute next sunrise for night segments
        from src.core.panchanga.sunrise import _jd_to_datetime_utc
        next_sunrise_dt = _jd_to_datetime_utc(sun_data["next_sunrise_jd"]).astimezone(tz)

        segments = compute_all_segments(sunrise_dt, sunset_dt, next_sunrise_dt, weekday)

        return {
            "datetime": local_dt.isoformat(timespec="seconds"),
            "location": {
                "latitude": lat,
                "longitude": lon,
                "timezone": tz_str,
            },
            "sunrise": sun_data["sunrise"],
            "sunset": sun_data["sunset"],
            "tithi": tithi_data,
            "nakshatra": nak_data,
            "yoga": yoga_data,
            "karana": karana_data,
            "vara": vara_data,
            "segments": segments,
            "config": {
                "ayanamsa": self.ayanamsa,
                "ephemeris": "swiss_ephemeris",
            },
        }

    def compute_panchanga_range(
        self,
        start_date: date,
        end_date: date,
        lat: float,
        lon: float,
        tz_str: str,
        resolution_minutes: int = 15,
        include_grid: bool = True,
        include_planetary_positions: bool = False,
    ) -> dict:
        """
        Panchanga timeline for a date range. Primary data source for muhurtha.

        Computes:
        - Per-day: sunrise, sunset, segments, transitions
        - Grid: panchanga state at each resolution interval
        """
        self._setup_ayanamsa()
        tz = ZoneInfo(tz_str)

        days_data: List[dict] = []
        grid_data: List[dict] = []

        current_date = start_date
        while current_date <= end_date:
            day_result = self._compute_day(current_date, lat, lon, tz_str, tz)
            days_data.append(day_result)

            if include_grid:
                day_grid = self._compute_grid(
                    day_result, current_date, lat, lon, tz_str, tz,
                    resolution_minutes, include_planetary_positions,
                )
                grid_data.extend(day_grid)

            current_date += timedelta(days=1)

        return {
            "location": {
                "latitude": lat,
                "longitude": lon,
                "timezone": tz_str,
            },
            "date_range": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat(),
            },
            "resolution_minutes": resolution_minutes,
            "config": {
                "ayanamsa": self.ayanamsa,
                "ephemeris": "swiss_ephemeris",
            },
            "days": days_data,
            "grid": grid_data,
        }

    def _compute_day(
        self, d: date, lat: float, lon: float, tz_str: str, tz: ZoneInfo
    ) -> dict:
        """Compute per-day data: sunrise, sunset, segments, transitions."""
        dt_noon = datetime(d.year, d.month, d.day, 12, 0, 0)
        jd_noon = datetime_to_jd(dt_noon, tz_str)

        sun_data = compute_sunrise_sunset(jd_noon, lat, lon, tz_str)
        sunrise_dt = sun_data["sunrise_dt"]
        sunset_dt = sun_data["sunset_dt"]
        from src.core.panchanga.sunrise import _jd_to_datetime_utc
        next_sunrise_dt = _jd_to_datetime_utc(sun_data["next_sunrise_jd"]).astimezone(tz)

        weekday = datetime(d.year, d.month, d.day, tzinfo=tz).weekday()
        segments = compute_all_segments(sunrise_dt, sunset_dt, next_sunrise_dt, weekday)

        # Find transitions within this day (sunrise to next sunrise)
        transitions = self._find_transitions(
            sun_data["sunrise_jd"], sun_data["next_sunrise_jd"], tz_str
        )

        return {
            "date": d.isoformat(),
            "sunrise": sun_data["sunrise"],
            "sunset": sun_data["sunset"],
            "segments": segments,
            "transitions": transitions,
        }

    def _find_transitions(
        self, start_jd: float, end_jd: float, tz_str: str
    ) -> List[dict]:
        """
        Detect all panchanga element transitions within a JD range.

        Samples at 30-minute intervals and checks for name changes.
        """
        transitions: List[dict] = []
        step = 0.5 / 24.0  # 30 minutes in Julian Days

        prev_tithi = compute_tithi(start_jd)["name"]
        prev_nak = compute_nakshatra(start_jd)["name"]
        prev_yoga = compute_yoga(start_jd)["name"]
        prev_karana = compute_karana(start_jd)["name"]

        jd = start_jd + step
        while jd <= end_jd:
            curr_tithi = compute_tithi(jd)["name"]
            curr_nak = compute_nakshatra(jd)["name"]
            curr_yoga = compute_yoga(jd)["name"]
            curr_karana = compute_karana(jd)["name"]

            if curr_tithi != prev_tithi:
                t = self._refine_transition(jd - step, jd, tz_str, "tithi")
                transitions.append({
                    "type": "tithi",
                    "from": prev_tithi,
                    "to": curr_tithi,
                    "time": t,
                })
            if curr_nak != prev_nak:
                t = self._refine_transition(jd - step, jd, tz_str, "nakshatra")
                transitions.append({
                    "type": "nakshatra",
                    "from": prev_nak,
                    "to": curr_nak,
                    "time": t,
                })
            if curr_yoga != prev_yoga:
                t = self._refine_transition(jd - step, jd, tz_str, "yoga")
                transitions.append({
                    "type": "yoga",
                    "from": prev_yoga,
                    "to": curr_yoga,
                    "time": t,
                })
            if curr_karana != prev_karana:
                t = self._refine_transition(jd - step, jd, tz_str, "karana")
                transitions.append({
                    "type": "karana",
                    "from": prev_karana,
                    "to": curr_karana,
                    "time": t,
                })

            prev_tithi = curr_tithi
            prev_nak = curr_nak
            prev_yoga = curr_yoga
            prev_karana = curr_karana
            jd += step

        return transitions

    def _refine_transition(
        self, lo_jd: float, hi_jd: float, tz_str: str, element: str
    ) -> str:
        """Binary search for exact transition time between lo_jd and hi_jd."""
        compute_fn = {
            "tithi": lambda j: compute_tithi(j)["name"],
            "nakshatra": lambda j: compute_nakshatra(j)["name"],
            "yoga": lambda j: compute_yoga(j)["name"],
            "karana": lambda j: compute_karana(j)["name"],
        }[element]

        before_name = compute_fn(lo_jd)
        tolerance = 0.5 / 1440.0  # 0.5 minutes

        for _ in range(30):
            if (hi_jd - lo_jd) < tolerance:
                break
            mid = (lo_jd + hi_jd) / 2.0
            if compute_fn(mid) == before_name:
                lo_jd = mid
            else:
                hi_jd = mid

        from src.core.panchanga.sunrise import _jd_to_datetime_utc
        dt_utc = _jd_to_datetime_utc(hi_jd)
        dt_local = dt_utc.astimezone(ZoneInfo(tz_str))
        return dt_local.strftime("%H:%M%z")

    def _compute_grid(
        self,
        day_data: dict,
        d: date,
        lat: float,
        lon: float,
        tz_str: str,
        tz: ZoneInfo,
        resolution_minutes: int,
        include_planetary: bool,
    ) -> List[dict]:
        """Compute grid snapshots at each resolution interval for a day."""
        grid: List[dict] = []

        start_dt = datetime(d.year, d.month, d.day, 0, 0, 0, tzinfo=tz)
        end_dt = start_dt + timedelta(days=1)
        step = timedelta(minutes=resolution_minutes)

        # Parse segment times for active checks
        segments = day_data["segments"]

        current = start_dt
        while current < end_dt:
            jd = datetime_to_jd(current, tz_str)

            tithi_data = compute_tithi(jd)
            nak_data = compute_nakshatra(jd)
            yoga_data = compute_yoga(jd)
            karana_data = compute_karana(jd)

            # Check segment activity at this time
            current_hm = current.strftime("%H:%M")
            rahu_active = _time_in_range(
                current_hm, segments["rahu_kaal"]["start"], segments["rahu_kaal"]["end"]
            )
            gulika_active = _time_in_range(
                current_hm, segments["gulika_kaal"]["start"], segments["gulika_kaal"]["end"]
            )

            # Find active hora lord
            hora_lord = ""
            for h in segments["hora"]:
                if _time_in_range(current_hm, h["start"], h["end"]):
                    hora_lord = h["lord"]
                    break

            # Find active choghadiya
            chog = {}
            for c in segments["choghadiya"]:
                if _time_in_range(current_hm, c["start"], c["end"]):
                    chog = {"name": c["name"], "quality": c["quality"]}
                    break

            # Abhijit active
            abhijit_active = (
                segments["abhijit_muhurtha"]["valid"]
                and _time_in_range(
                    current_hm,
                    segments["abhijit_muhurtha"]["start"],
                    segments["abhijit_muhurtha"]["end"],
                )
            )

            # Moon sidereal longitude
            moon_lon = swe.calc_ut(jd, swe.MOON)[0][0]
            ayanamsa = swe.get_ayanamsa_ut(jd)
            moon_sid = (moon_lon - ayanamsa) % 360.0

            point = {
                "datetime": current.isoformat(timespec="seconds"),
                "tithi": {"number": tithi_data["number"], "name": tithi_data["name"]},
                "nakshatra": {"number": nak_data["number"], "name": nak_data["name"]},
                "yoga": {"number": yoga_data["number"], "name": yoga_data["name"]},
                "karana": {"number": karana_data["number"], "name": karana_data["name"]},
                "moon_longitude": round(moon_sid, 4),
                "rahu_kaal_active": rahu_active,
                "gulika_kaal_active": gulika_active,
                "hora_lord": hora_lord,
                "choghadiya": chog,
                "abhijit_active": abhijit_active,
            }

            grid.append(point)
            current += step

        return grid


def _time_in_range(check: str, start: str, end: str) -> bool:
    """Check if HH:MM is within [start, end). Handles midnight crossing."""
    if not start or not end or not check:
        return False
    try:
        c = int(check[:2]) * 60 + int(check[3:5])
        s = int(start[:2]) * 60 + int(start[3:5])
        e = int(end[:2]) * 60 + int(end[3:5])

        if s <= e:
            return s <= c < e
        else:
            # Crosses midnight
            return c >= s or c < e
    except (ValueError, IndexError):
        return False
