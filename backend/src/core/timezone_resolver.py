"""
Timezone resolution cross-checker.

Uses timezonefinder (offline polygon-based lookup) to verify that a
coordinate pair matches the expected IANA timezone. This catches cases
where the frontend resolves the wrong timezone (e.g., Adelaide→Sydney).

Usage:
    from src.core.timezone_resolver import timezone_cross_check

    result = timezone_cross_check(
        latitude=-34.9285,
        longitude=138.6007,
        claimed_timezone="Australia/Adelaide"
    )
    if not result.match:
        logger.warning(f"Timezone mismatch: claimed={result.claimed}, resolved={result.resolved}")
"""

import logging
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)

# Lazy-load timezonefinder to avoid import cost on every request
_tf_instance = None


def _get_finder():
    global _tf_instance
    if _tf_instance is None:
        try:
            from timezonefinder import TimezoneFinder
            _tf_instance = TimezoneFinder()
        except ImportError:
            logger.warning("timezonefinder not installed — cross-check disabled")
            _tf_instance = "UNAVAILABLE"
    return _tf_instance


@dataclass(frozen=True)
class TimezoneCrossCheckResult:
    claimed: str                    # What the frontend/caller said
    resolved: Optional[str]         # What timezonefinder says for the coordinates
    match: bool                     # True if they agree
    available: bool                 # False if timezonefinder not installed


def timezone_cross_check(
    latitude: float,
    longitude: float,
    claimed_timezone: str,
) -> TimezoneCrossCheckResult:
    """
    Cross-check a claimed timezone against coordinate-based resolution.

    Returns a result indicating whether the claimed timezone matches
    what timezonefinder resolves for the given coordinates.

    This is advisory — it does NOT block chart generation. The API layer
    decides what to do with a mismatch (log, warn user, or reject).
    """
    finder = _get_finder()

    if finder == "UNAVAILABLE":
        return TimezoneCrossCheckResult(
            claimed=claimed_timezone,
            resolved=None,
            match=True,  # Can't check, assume OK
            available=False,
        )

    resolved = finder.timezone_at(lat=latitude, lng=longitude)

    if resolved is None:
        # Coordinates in ocean or unmapped area
        logger.debug(f"timezonefinder returned None for ({latitude}, {longitude})")
        return TimezoneCrossCheckResult(
            claimed=claimed_timezone,
            resolved=None,
            match=True,  # Can't determine, don't block
            available=True,
        )

    match = (resolved == claimed_timezone)

    if not match:
        logger.warning(
            f"TIMEZONE MISMATCH: ({latitude}, {longitude}) — "
            f"claimed='{claimed_timezone}', polygon='{resolved}'"
        )

    return TimezoneCrossCheckResult(
        claimed=claimed_timezone,
        resolved=resolved,
        match=match,
        available=True,
    )
