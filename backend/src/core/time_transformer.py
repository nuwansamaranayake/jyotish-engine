"""
Time Transformer — Single Point of Timezone Handling
=====================================================

All timezone logic for the calculation engine lives HERE.
No other module should perform timezone arithmetic.

    API Request (local time + IANA tz)
         ↓
    TimeTransformer.to_utc()
         ↓
    Calculation Engine (UTC-only Julian Days)

Uses Python zoneinfo (IANA timezone database) — handles DST,
half-hour offsets, historical changes automatically.
"""

import logging
from datetime import datetime, timezone, timedelta
from dataclasses import dataclass
from typing import Optional

try:
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
except ImportError:
    from backports.zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import swisseph as swe

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class TimeResult:
    """Immutable result of a timezone conversion."""
    utc_datetime: datetime
    julian_day: float
    utc_offset_str: str
    utc_offset_minutes: int
    dst_active: bool
    is_ambiguous: bool = False      # True if local time occurs twice (DST fall-back)
    fold_used: Optional[int] = None # 0 or 1 if ambiguous, None otherwise
    time_exists: bool = True        # False only from to_utc_lenient() for imaginary times


class TimeTransformer:
    """
    Single point of timezone conversion for the calculation engine.

    Usage:
        from src.core.time_transformer import time_transformer
        result = time_transformer.to_utc("2012-09-11T11:13:00", "Australia/Adelaide")
        jd = result.julian_day
    """

    def to_utc(
        self,
        birth_datetime_str: str,
        timezone_str: str,
        fold: Optional[int] = None,
    ) -> TimeResult:
        """
        Convert local birth time to UTC and Julian Day.

        Args:
            birth_datetime_str: ISO local time, e.g. "2012-09-11T11:13:00"
            timezone_str: IANA timezone, e.g. "Australia/Adelaide"
            fold: 0=first occurrence, 1=second occurrence for ambiguous
                  times (DST fall-back). None=auto (defaults to fold=0).

        Returns:
            TimeResult with UTC datetime, Julian Day, and metadata.

        Raises:
            ValueError: If timezone/datetime is invalid or time is nonexistent.
        """
        from dateutil.tz import datetime_ambiguous, datetime_exists

        timezone_str = self._validate_timezone(timezone_str)
        naive_dt = self._parse_datetime(birth_datetime_str)

        tz = ZoneInfo(timezone_str)
        local_dt = naive_dt.replace(tzinfo=tz)

        # ── Nonexistent time check (spring-forward gap) ──
        if not datetime_exists(local_dt):
            raise ValueError(
                f"Nonexistent local time: {birth_datetime_str} in {timezone_str}. "
                f"This time was skipped due to a clock change (e.g., DST spring-forward). "
                f"Please verify the birth time — it may need to be adjusted by "
                f"the duration of the clock change (typically 1 hour)."
            )

        # ── Ambiguous time check (fall-back overlap) ──
        is_ambiguous = datetime_ambiguous(local_dt)
        fold_used = None

        if is_ambiguous:
            if fold is not None:
                local_dt = naive_dt.replace(tzinfo=tz, fold=fold)
                fold_used = fold
            else:
                local_dt = naive_dt.replace(tzinfo=tz, fold=0)
                fold_used = 0
                logger.warning(
                    f"AMBIGUOUS TIME: {birth_datetime_str} in {timezone_str} occurs twice "
                    f"(DST fall-back). Using first occurrence (fold=0). "
                    f"Provide fold=0 or fold=1 to disambiguate."
                )

        utc_dt = local_dt.astimezone(timezone.utc)

        jd = self._to_julian_day(utc_dt)
        offset_td = local_dt.utcoffset()
        total_seconds = int(offset_td.total_seconds())
        offset_minutes = total_seconds // 60
        dst_active = self._is_dst(naive_dt, tz)

        offset_str = self._format_offset(total_seconds)

        logger.debug(
            f"TimeTransformer: {birth_datetime_str} {timezone_str} "
            f"(UTC{offset_str}{' DST' if dst_active else ''}"
            f"{' AMBIGUOUS' if is_ambiguous else ''}) "
            f"→ JD {jd:.6f}"
        )

        return TimeResult(
            utc_datetime=utc_dt,
            julian_day=jd,
            utc_offset_str=offset_str,
            utc_offset_minutes=offset_minutes,
            dst_active=dst_active,
            is_ambiguous=is_ambiguous,
            fold_used=fold_used,
        )

    def to_julian_day(self, birth_datetime_str: str, timezone_str: str) -> float:
        """Convenience: returns just the Julian Day."""
        return self.to_utc(birth_datetime_str, timezone_str).julian_day

    def from_datetime(self, dt: datetime, timezone_str: str) -> float:
        """Convert a datetime object + timezone to Julian Day.

        Drop-in replacement for EphemerisEngine.datetime_to_julian().
        Accepts naive or aware datetime; strips tzinfo and re-attaches
        the given IANA timezone for correct conversion.
        """
        if dt.tzinfo is not None:
            dt = dt.replace(tzinfo=None)
        return self.to_julian_day(dt.isoformat(), timezone_str)

    def utc_to_julian_day(self, utc_dt: datetime) -> float:
        """Convert an already-UTC datetime to Julian Day. No tz conversion."""
        if utc_dt.tzinfo is None:
            utc_dt = utc_dt.replace(tzinfo=timezone.utc)
        return self._to_julian_day(utc_dt)

    def to_utc_lenient(
        self,
        birth_datetime_str: str,
        timezone_str: str,
    ) -> TimeResult:
        """
        Lenient conversion for bulk imports.

        Unlike to_utc(), this does NOT raise on nonexistent times.
        Instead, it resolves imaginary times by shifting forward.
        The result is flagged with time_exists=False.

        Use this ONLY for automated batch processing, never for
        interactive user-facing chart generation.
        """
        try:
            return self.to_utc(birth_datetime_str, timezone_str)
        except ValueError as e:
            if "Nonexistent local time" not in str(e):
                raise

            from dateutil.tz import resolve_imaginary

            timezone_str = self._validate_timezone(timezone_str)
            tz = ZoneInfo(timezone_str)
            naive_dt = self._parse_datetime(birth_datetime_str)
            local_dt = naive_dt.replace(tzinfo=tz)
            resolved_dt = resolve_imaginary(local_dt)
            utc_dt = resolved_dt.astimezone(timezone.utc)
            jd = self._to_julian_day(utc_dt)

            offset_td = resolved_dt.utcoffset()
            total_seconds = int(offset_td.total_seconds())
            offset_minutes = total_seconds // 60
            offset_str = self._format_offset(total_seconds)

            logger.warning(
                f"RESOLVED IMAGINARY TIME: {birth_datetime_str} {timezone_str} "
                f"→ shifted to {resolved_dt.isoformat()}"
            )

            return TimeResult(
                utc_datetime=utc_dt,
                julian_day=jd,
                utc_offset_str=offset_str,
                utc_offset_minutes=offset_minutes,
                dst_active=False,
                is_ambiguous=False,
                fold_used=None,
                time_exists=False,
            )

    # ── Private ──

    @staticmethod
    def _validate_timezone(tz_str: str) -> str:
        if not tz_str or not isinstance(tz_str, str):
            raise ValueError("Timezone is required")
        tz_str = tz_str.strip()

        if tz_str.startswith("Etc/"):
            raise ValueError(
                f"Fixed-offset timezone '{tz_str}' is not allowed. "
                f"Use an IANA name like 'America/Chicago' or 'Asia/Colombo'."
            )
        if tz_str.lstrip("+-").replace(".", "").replace(":", "").isdigit():
            raise ValueError(
                f"Numeric offset '{tz_str}' is not allowed. Use an IANA name."
            )
        if tz_str == "UTC":
            return tz_str

        try:
            ZoneInfo(tz_str)
        except (ZoneInfoNotFoundError, KeyError):
            raise ValueError(f"Unknown timezone: '{tz_str}'")
        return tz_str

    @staticmethod
    def _parse_datetime(dt_str: str) -> datetime:
        try:
            dt = datetime.fromisoformat(dt_str)
        except (ValueError, TypeError) as e:
            raise ValueError(f"Invalid datetime '{dt_str}': {e}")
        if dt.tzinfo is not None:
            dt = dt.replace(tzinfo=None)
        return dt

    @staticmethod
    def _to_julian_day(utc_dt: datetime) -> float:
        hour_decimal = (
            utc_dt.hour
            + utc_dt.minute / 60.0
            + utc_dt.second / 3600.0
            + utc_dt.microsecond / 3_600_000_000.0
        )
        return swe.julday(utc_dt.year, utc_dt.month, utc_dt.day, hour_decimal)

    @staticmethod
    def _is_dst(naive_dt: datetime, tz: ZoneInfo) -> bool:
        """Heuristic: compare current offset to Jan 1 offset."""
        try:
            jan1 = datetime(naive_dt.year, 1, 1, tzinfo=tz)
            current = naive_dt.replace(tzinfo=tz)
            return current.utcoffset() != jan1.utcoffset()
        except Exception:
            return False

    @staticmethod
    def _format_offset(total_seconds: int) -> str:
        sign = "+" if total_seconds >= 0 else "-"
        abs_sec = abs(total_seconds)
        hours = abs_sec // 3600
        minutes = (abs_sec % 3600) // 60
        return f"{sign}{hours:02d}:{minutes:02d}"


# Module-level singleton
time_transformer = TimeTransformer()
