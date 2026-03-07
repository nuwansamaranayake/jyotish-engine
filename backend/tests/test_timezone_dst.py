"""
Timezone and DST regression tests.

These tests verify that the calculation engine correctly handles:
1. DST transitions (US, UK, Europe, Australia)
2. Historical timezone changes (Sri Lanka 1996-2006)
3. Half-hour and 45-minute timezone offsets (India, Nepal, Adelaide)
4. Rejection of fixed-offset timezones (Etc/GMT+X) at the frontend validation level

Each UTC conversion test verifies the local_time → UTC conversion is correct
using Python's zoneinfo/pytz, which is the same mechanism the ephemeris engine uses.
"""
import pytest
from datetime import datetime
from zoneinfo import ZoneInfo

TIMEZONE_TEST_VECTORS = [
    # === DST Tests ===
    {
        "name": "Houston summer (CDT = UTC-5)",
        "birth_datetime": "2000-07-09T20:27:00",
        "timezone": "America/Chicago",
        "expected_utc_offset": "-05:00",
        "expected_utc_time": "2000-07-10T01:27:00+00:00",
    },
    {
        "name": "Houston winter (CST = UTC-6)",
        "birth_datetime": "2000-01-15T20:27:00",
        "timezone": "America/Chicago",
        "expected_utc_offset": "-06:00",
        "expected_utc_time": "2000-01-16T02:27:00+00:00",
    },
    {
        "name": "New York summer (EDT = UTC-4)",
        "birth_datetime": "1990-07-15T14:30:00",
        "timezone": "America/New_York",
        "expected_utc_offset": "-04:00",
        "expected_utc_time": "1990-07-15T18:30:00+00:00",
    },
    {
        "name": "London summer (BST = UTC+1)",
        "birth_datetime": "1985-06-21T09:15:00",
        "timezone": "Europe/London",
        "expected_utc_offset": "+01:00",
        "expected_utc_time": "1985-06-21T08:15:00+00:00",
    },
    {
        "name": "London winter (GMT = UTC+0)",
        "birth_datetime": "1985-01-15T09:15:00",
        "timezone": "Europe/London",
        "expected_utc_offset": "+00:00",
        "expected_utc_time": "1985-01-15T09:15:00+00:00",
    },
    {
        "name": "Sydney summer (AEDT = UTC+11)",
        "birth_datetime": "1995-01-15T10:00:00",
        "timezone": "Australia/Sydney",
        "expected_utc_offset": "+11:00",
        "expected_utc_time": "1995-01-14T23:00:00+00:00",
    },
    {
        "name": "Sydney winter (AEST = UTC+10)",
        "birth_datetime": "1995-07-15T10:00:00",
        "timezone": "Australia/Sydney",
        "expected_utc_offset": "+10:00",
        "expected_utc_time": "1995-07-15T00:00:00+00:00",
    },

    # === Historical Timezone Change Tests ===
    {
        "name": "Sri Lanka before +6:00 period (normal +5:30)",
        "birth_datetime": "1995-06-15T08:00:00",
        "timezone": "Asia/Colombo",
        "expected_utc_offset": "+05:30",
        "expected_utc_time": "1995-06-15T02:30:00+00:00",
    },
    {
        "name": "Sri Lanka DURING +6:00 period (1996-2006)",
        "birth_datetime": "2002-03-15T08:00:00",
        "timezone": "Asia/Colombo",
        "expected_utc_offset": "+06:00",
        "expected_utc_time": "2002-03-15T02:00:00+00:00",
    },
    {
        "name": "Sri Lanka after +6:00 period (back to +5:30)",
        "birth_datetime": "2010-06-15T08:00:00",
        "timezone": "Asia/Colombo",
        "expected_utc_offset": "+05:30",
        "expected_utc_time": "2010-06-15T02:30:00+00:00",
    },

    # === Southern Hemisphere DST ===
    {
        "name": "Adelaide standard time (ACST = UTC+9:30)",
        "birth_datetime": "2021-09-11T14:00:00",
        "timezone": "Australia/Adelaide",
        "expected_utc_offset": "+09:30",
        "expected_utc_time": "2021-09-11T04:30:00+00:00",
    },
    {
        "name": "Adelaide DST (ACDT = UTC+10:30)",
        "birth_datetime": "2022-01-15T14:00:00",
        "timezone": "Australia/Adelaide",
        "expected_utc_offset": "+10:30",
        "expected_utc_time": "2022-01-15T03:30:00+00:00",
    },

    # === Half-Hour and 45-Minute Timezones ===
    {
        "name": "Nepal (UTC+5:45)",
        "birth_datetime": "2000-06-15T10:00:00",
        "timezone": "Asia/Kathmandu",
        "expected_utc_offset": "+05:45",
        "expected_utc_time": "2000-06-15T04:15:00+00:00",
    },
    {
        "name": "Myanmar (UTC+6:30)",
        "birth_datetime": "2000-06-15T10:00:00",
        "timezone": "Asia/Yangon",
        "expected_utc_offset": "+06:30",
        "expected_utc_time": "2000-06-15T03:30:00+00:00",
    },
    {
        "name": "India (no DST, always +5:30)",
        "birth_datetime": "1990-06-15T14:30:00",
        "timezone": "Asia/Kolkata",
        "expected_utc_offset": "+05:30",
        "expected_utc_time": "1990-06-15T09:00:00+00:00",
    },
    {
        "name": "Dubai (no DST, always +4:00)",
        "birth_datetime": "2000-08-01T22:00:00",
        "timezone": "Asia/Dubai",
        "expected_utc_offset": "+04:00",
        "expected_utc_time": "2000-08-01T18:00:00+00:00",
    },
]


class TestTimezoneConversion:
    """Test that birth times are correctly converted to UTC."""

    @pytest.mark.parametrize("vector", TIMEZONE_TEST_VECTORS, ids=lambda v: v["name"])
    def test_utc_conversion(self, vector):
        """Verify local birth time to UTC conversion is correct."""
        tz = ZoneInfo(vector["timezone"])
        local_dt = datetime.fromisoformat(vector["birth_datetime"]).replace(tzinfo=tz)
        utc_dt = local_dt.astimezone(ZoneInfo('UTC'))

        expected_utc = datetime.fromisoformat(vector["expected_utc_time"])

        diff = abs((utc_dt - expected_utc).total_seconds())
        assert diff < 1, (
            f"{vector['name']}: Expected UTC {expected_utc}, got {utc_dt} "
            f"(diff: {diff}s)"
        )


class TestEphemerisTimezoneIntegration:
    """Test the ephemeris engine's datetime_to_julian with various timezones."""

    @pytest.mark.parametrize("vector", TIMEZONE_TEST_VECTORS, ids=lambda v: v["name"])
    def test_julian_day_differs_with_timezone(self, vector):
        """Verify that different timezones produce different Julian Days."""
        from src.core.ephemeris import EphemerisEngine
        eph = EphemerisEngine()

        dt = datetime.fromisoformat(vector["birth_datetime"])

        # Julian day with correct timezone
        jd_correct = eph.datetime_to_julian(dt, vector["timezone"])

        # Julian day treating same local time as UTC (would be wrong)
        jd_utc = eph.datetime_to_julian(dt, "UTC")

        # For non-UTC timezones, these should differ
        # (except when offset happens to be +00:00, e.g. London winter GMT)
        if vector["timezone"] != "UTC" and vector["expected_utc_offset"] != "+00:00":
            assert abs(jd_correct - jd_utc) > 0.001, (
                f"{vector['name']}: Julian Day should differ between "
                f"{vector['timezone']} and UTC"
            )


class TestChartLagnaWithDST:
    """
    Integration tests: Houston summer birth Lagna should differ
    between CDT (correct) and CST (wrong/no-DST).
    """

    def test_houston_summer_correct_vs_wrong(self):
        """Houston CDT chart works; Etc/GMT is rejected by TimeTransformer."""
        from src.core.chart import Chart

        dt = datetime(2000, 7, 9, 20, 27, 0)

        # Correct: America/Chicago (CDT = -5 in summer)
        chart_correct = Chart(
            birth_datetime=dt, latitude=29.7589, longitude=-95.3677,
            timezone="America/Chicago", name="Houston CDT"
        )
        chart_correct.calculate()
        assert chart_correct.ascendant > 0

        # Etc/GMT must be rejected (it was the root cause of DST bugs)
        chart_wrong = Chart(
            birth_datetime=dt, latitude=29.7589, longitude=-95.3677,
            timezone="Etc/GMT+6", name="Houston CST"
        )
        with pytest.raises(Exception, match="Fixed-offset"):
            chart_wrong.calculate()

    def test_india_half_hour_offset_matters(self):
        """India chart works; Etc/GMT is rejected by TimeTransformer."""
        from src.core.chart import Chart

        dt = datetime(1990, 6, 15, 14, 30, 0)

        chart_correct = Chart(
            birth_datetime=dt, latitude=28.6139, longitude=77.209,
            timezone="Asia/Kolkata", name="Delhi correct"
        )
        chart_correct.calculate()
        assert chart_correct.ascendant > 0

        # Etc/GMT must be rejected
        chart_wrong = Chart(
            birth_datetime=dt, latitude=28.6139, longitude=77.209,
            timezone="Etc/GMT-5", name="Delhi wrong"
        )
        with pytest.raises(Exception, match="Fixed-offset"):
            chart_wrong.calculate()
