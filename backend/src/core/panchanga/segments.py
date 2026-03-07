"""
Time Segments — Rahu Kaal, Gulika, Yamaghanda, Choghadiya, Hora, Abhijit

All segments are derived from sunrise/sunset + weekday. Pure arithmetic.
"""

from datetime import datetime, timedelta
from typing import Dict, List

from src.core.panchanga.constants import (
    CHALDEAN_ORDER,
    CHOGHADIYA_DAY_START,
    CHOGHADIYA_NAMES,
    CHOGHADIYA_NIGHT_START,
    CHOGHADIYA_QUALITY,
    GULIKA_KAAL_SEGMENT,
    HORA_DAY_LORD_INDEX,
    RAHU_KAAL_SEGMENT,
    YAMAGHANDA_SEGMENT,
)


def _segment_times(
    sunrise: datetime, sunset: datetime, segment_index: int
) -> tuple[datetime, datetime]:
    """Get start/end of the Nth (0-based) 1/8th segment of daytime."""
    day_dur = (sunset - sunrise).total_seconds()
    seg_dur = day_dur / 8.0
    start = sunrise + timedelta(seconds=segment_index * seg_dur)
    end = start + timedelta(seconds=seg_dur)
    return start, end


def _fmt(dt: datetime) -> str:
    return dt.strftime("%H:%M")


def compute_rahu_kaal(
    sunrise: datetime, sunset: datetime, weekday: int
) -> dict:
    """Rahu Kaal: inauspicious 1/8th of daytime based on weekday."""
    seg = RAHU_KAAL_SEGMENT[weekday]
    start, end = _segment_times(sunrise, sunset, seg)
    return {"start": _fmt(start), "end": _fmt(end)}


def compute_gulika_kaal(
    sunrise: datetime, sunset: datetime, weekday: int
) -> dict:
    """Gulika Kaal: Saturn's inauspicious 1/8th of daytime."""
    seg = GULIKA_KAAL_SEGMENT[weekday]
    start, end = _segment_times(sunrise, sunset, seg)
    return {"start": _fmt(start), "end": _fmt(end)}


def compute_yamaghanda(
    sunrise: datetime, sunset: datetime, weekday: int
) -> dict:
    """Yamaghanda: inauspicious 1/8th of daytime."""
    seg = YAMAGHANDA_SEGMENT[weekday]
    start, end = _segment_times(sunrise, sunset, seg)
    return {"start": _fmt(start), "end": _fmt(end)}


def compute_abhijit_muhurtha(
    sunrise: datetime, sunset: datetime, weekday: int
) -> dict:
    """
    Abhijit Muhurtha: 8th of 15 muhurtas (day divided into 15 parts).

    NOT valid on Wednesday.
    """
    valid = weekday != 2  # 2 = Wednesday

    day_dur = (sunset - sunrise).total_seconds()
    muhurta_dur = day_dur / 15.0
    start = sunrise + timedelta(seconds=7 * muhurta_dur)
    end = start + timedelta(seconds=muhurta_dur)

    return {
        "start": _fmt(start),
        "end": _fmt(end),
        "valid": valid,
        "duration_minutes": round(muhurta_dur / 60.0, 1),
    }


def compute_choghadiya(
    sunrise: datetime, sunset: datetime, next_sunrise: datetime, weekday: int
) -> List[dict]:
    """
    Choghadiya: 8 daytime + 8 nighttime segments.

    Each segment cycles through 7 named periods starting from
    a weekday-specific choghadiya.
    """
    segments: List[dict] = []

    # Daytime: 8 segments between sunrise and sunset
    day_dur = (sunset - sunrise).total_seconds()
    day_seg_dur = day_dur / 8.0
    day_start_idx = CHOGHADIYA_DAY_START[weekday]

    for i in range(8):
        name_idx = (day_start_idx + i) % 7
        name = CHOGHADIYA_NAMES[name_idx]
        seg_start = sunrise + timedelta(seconds=i * day_seg_dur)
        seg_end = seg_start + timedelta(seconds=day_seg_dur)
        segments.append({
            "name": name,
            "start": _fmt(seg_start),
            "end": _fmt(seg_end),
            "quality": CHOGHADIYA_QUALITY[name],
            "type": "day",
        })

    # Nighttime: 8 segments between sunset and next sunrise
    night_dur = (next_sunrise - sunset).total_seconds()
    night_seg_dur = night_dur / 8.0
    night_start_idx = CHOGHADIYA_NIGHT_START[weekday]

    for i in range(8):
        name_idx = (night_start_idx + i) % 7
        name = CHOGHADIYA_NAMES[name_idx]
        seg_start = sunset + timedelta(seconds=i * night_seg_dur)
        seg_end = seg_start + timedelta(seconds=night_seg_dur)
        segments.append({
            "name": name,
            "start": _fmt(seg_start),
            "end": _fmt(seg_end),
            "quality": CHOGHADIYA_QUALITY[name],
            "type": "night",
        })

    return segments


def compute_hora(
    sunrise: datetime, sunset: datetime, next_sunrise: datetime, weekday: int
) -> List[dict]:
    """
    Hora (Planetary Hours): 12 daytime + 12 nighttime hours.

    First hora lord = weekday lord. Sequence follows Chaldean order.
    """
    segments: List[dict] = []

    # Quality mapping for hora lords
    malefic = {"Saturn", "Mars"}
    benefic = {"Jupiter", "Venus"}

    # Daytime: 12 horas
    day_dur = (sunset - sunrise).total_seconds()
    day_hora_dur = day_dur / 12.0
    start_idx = HORA_DAY_LORD_INDEX[weekday]

    for i in range(12):
        lord_idx = (start_idx + i) % 7
        lord = CHALDEAN_ORDER[lord_idx]
        seg_start = sunrise + timedelta(seconds=i * day_hora_dur)
        seg_end = seg_start + timedelta(seconds=day_hora_dur)
        quality = "malefic" if lord in malefic else ("benefic" if lord in benefic else "neutral")
        segments.append({
            "lord": lord,
            "start": _fmt(seg_start),
            "end": _fmt(seg_end),
            "quality": quality,
            "type": "day",
        })

    # Nighttime: 12 horas (continue sequence from daytime)
    night_dur = (next_sunrise - sunset).total_seconds()
    night_hora_dur = night_dur / 12.0

    for i in range(12):
        lord_idx = (start_idx + 12 + i) % 7
        lord = CHALDEAN_ORDER[lord_idx]
        seg_start = sunset + timedelta(seconds=i * night_hora_dur)
        seg_end = seg_start + timedelta(seconds=night_hora_dur)
        quality = "malefic" if lord in malefic else ("benefic" if lord in benefic else "neutral")
        segments.append({
            "lord": lord,
            "start": _fmt(seg_start),
            "end": _fmt(seg_end),
            "quality": quality,
            "type": "night",
        })

    return segments


def compute_all_segments(
    sunrise: datetime,
    sunset: datetime,
    next_sunrise: datetime,
    weekday: int,
) -> dict:
    """Compute all time segments for a day."""
    return {
        "rahu_kaal": compute_rahu_kaal(sunrise, sunset, weekday),
        "gulika_kaal": compute_gulika_kaal(sunrise, sunset, weekday),
        "yamaghanda": compute_yamaghanda(sunrise, sunset, weekday),
        "abhijit_muhurtha": compute_abhijit_muhurtha(sunrise, sunset, weekday),
        "choghadiya": compute_choghadiya(sunrise, sunset, next_sunrise, weekday),
        "hora": compute_hora(sunrise, sunset, next_sunrise, weekday),
    }
