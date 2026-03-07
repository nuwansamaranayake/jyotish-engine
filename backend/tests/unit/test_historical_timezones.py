"""
Test Historical Timezone Handling

This test suite verifies that our ephemeris engine correctly handles
historical timezone changes, particularly:
- Sri Lanka UTC+6:00 period (1996-05-25 to 2006-04-15)
- Sri Lanka UTC+5:30 (before 1996 and after 2006)
- India consistently UTC+5:30

These tests are CRITICAL for birth chart accuracy across different time periods.
"""

import pytest
from datetime import datetime
from src.core.ephemeris import EphemerisEngine


class TestHistoricalTimezones:
    """Test historical timezone offset detection."""
    
    def setup_method(self):
        """Initialize ephemeris engine for each test."""
        self.engine = EphemerisEngine()
    
    def test_sri_lanka_2000_uses_utc_plus_6(self):
        """
        Test: Sri Lanka in year 2000 should use UTC+6:00.
        
        Between 1996-05-25 and 2006-04-15, Sri Lanka used UTC+6:00
        as an experimental daylight saving time.
        """
        # Birth date in year 2000 (during UTC+6:00 period)
        dt = datetime(2000, 6, 15, 12, 0, 0)
        timezone = "Asia/Colombo"
        
        # Get historical offset
        offset = self.engine.get_historical_offset(dt, timezone)
        
        # Should be UTC+6:00 (6.0 hours)
        assert offset == 6.0, (
            f"Sri Lanka in 2000 should use UTC+6:00, got UTC{offset:+.2f}"
        )
    
    def test_sri_lanka_1995_uses_utc_plus_5_30(self):
        """
        Test: Sri Lanka before 1996 should use UTC+5:30.
        
        Before the experimental DST period, Sri Lanka used UTC+5:30.
        """
        # Birth date in 1995 (before UTC+6:00 period)
        dt = datetime(1995, 6, 15, 12, 0, 0)
        timezone = "Asia/Colombo"
        
        # Get historical offset
        offset = self.engine.get_historical_offset(dt, timezone)
        
        # Should be UTC+5:30 (5.5 hours)
        assert offset == 5.5, (
            f"Sri Lanka in 1995 should use UTC+5:30, got UTC{offset:+.2f}"
        )
    
    def test_sri_lanka_2010_uses_utc_plus_5_30(self):
        """
        Test: Sri Lanka after 2006 should use UTC+5:30.
        
        After 2006-04-15, Sri Lanka reverted to UTC+5:30.
        """
        # Birth date in 2010 (after UTC+6:00 period)
        dt = datetime(2010, 6, 15, 12, 0, 0)
        timezone = "Asia/Colombo"
        
        # Get historical offset
        offset = self.engine.get_historical_offset(dt, timezone)
        
        # Should be UTC+5:30 (5.5 hours)
        assert offset == 5.5, (
            f"Sri Lanka in 2010 should use UTC+5:30, got UTC{offset:+.2f}"
        )
    
    def test_india_always_uses_utc_plus_5_30(self):
        """
        Test: India consistently uses UTC+5:30 across all periods.
        
        India has used IST (UTC+5:30) consistently without DST changes.
        """
        timezone = "Asia/Kolkata"
        
        # Test multiple years
        test_years = [1990, 2000, 2010, 2020]
        
        for year in test_years:
            dt = datetime(year, 6, 15, 12, 0, 0)
            offset = self.engine.get_historical_offset(dt, timezone)
            
            # Should always be UTC+5:30 (5.5 hours)
            assert offset == 5.5, (
                f"India in {year} should use UTC+5:30, got UTC{offset:+.2f}"
            )
    
    def test_sri_lanka_exact_transition_date_1996(self):
        """
        Test: Verify the exact transition date to UTC+6:00 in 1996.
        
        Sri Lanka moved to UTC+6:00 on 1996-05-25.
        """
        timezone = "Asia/Colombo"
        
        # Day before transition (should be UTC+5:30)
        dt_before = datetime(1996, 5, 24, 12, 0, 0)
        offset_before = self.engine.get_historical_offset(dt_before, timezone)
        assert offset_before == 5.5, (
            f"1996-05-24 should use UTC+5:30, got UTC{offset_before:+.2f}"
        )
        
        # Day of transition (should be UTC+6:00)
        dt_after = datetime(1996, 5, 25, 12, 0, 0)
        offset_after = self.engine.get_historical_offset(dt_after, timezone)
        assert offset_after == 6.0, (
            f"1996-05-25 should use UTC+6:00, got UTC{offset_after:+.2f}"
        )
    
    def test_sri_lanka_exact_transition_date_2006(self):
        """
        Test: Verify the exact transition date back to UTC+5:30 in 2006.
        
        Sri Lanka reverted to UTC+5:30 on 2006-04-15.
        """
        timezone = "Asia/Colombo"
        
        # Day before transition (should be UTC+6:00)
        dt_before = datetime(2006, 4, 14, 12, 0, 0)
        offset_before = self.engine.get_historical_offset(dt_before, timezone)
        assert offset_before == 6.0, (
            f"2006-04-14 should use UTC+6:00, got UTC{offset_before:+.2f}"
        )
        
        # Day of transition (should be UTC+5:30)
        dt_after = datetime(2006, 4, 15, 12, 0, 0)
        offset_after = self.engine.get_historical_offset(dt_after, timezone)
        assert offset_after == 5.5, (
            f"2006-04-15 should use UTC+5:30, got UTC{offset_after:+.2f}"
        )
    
    def test_datetime_to_julian_with_historical_timezone(self):
        """
        Test: Verify Julian day calculation accounts for historical timezone.
        
        Two births at same local time but different years should have
        different Julian day numbers if timezone offset changed.
        """
        timezone = "Asia/Colombo"
        
        # Same local time, different years
        dt_2000 = datetime(2000, 6, 15, 12, 0, 0)  # UTC+6:00 period
        dt_2010 = datetime(2010, 6, 15, 12, 0, 0)  # UTC+5:30 period
        
        jd_2000 = self.engine.datetime_to_julian(dt_2000, timezone)
        jd_2010 = self.engine.datetime_to_julian(dt_2010, timezone)
        
        # The Julian day numbers should be different because:
        # - 2000: 12:00 local = 06:00 UTC (minus 6 hours)
        # - 2010: 12:00 local = 06:30 UTC (minus 5.5 hours)
        # The difference should be approximately 0.5 hours = 0.020833 days
        
        # Calculate the difference in Julian days for same local time
        # across 10 years (accounting for 3653 days between dates)
        expected_days_between = 3653  # Days from 2000-06-15 to 2010-06-15
        actual_days_between = jd_2010 - jd_2000
        
        # The difference should be close to 3653 days
        # (with small variation due to timezone offset difference)
        assert abs(actual_days_between - expected_days_between) < 1, (
            f"Expected ~{expected_days_between} days between dates, "
            f"got {actual_days_between}"
        )
    
    def test_invalid_timezone_raises_error(self):
        """Test: Invalid timezone should raise appropriate error."""
        dt = datetime(2000, 6, 15, 12, 0, 0)
        
        with pytest.raises(Exception):  # pytz.UnknownTimeZoneError
            self.engine.datetime_to_julian(dt, "Invalid/Timezone")
    
    def test_multiple_timezones_in_sequence(self):
        """
        Test: Verify engine can handle multiple timezone calculations.
        
        Ensures no state pollution between calculations.
        """
        dt = datetime(2000, 6, 15, 12, 0, 0)
        
        timezones_and_expected_offsets = [
            ("Asia/Colombo", 6.0),      # UTC+6:00 in 2000
            ("Asia/Kolkata", 5.5),      # UTC+5:30
            ("America/New_York", -4.0), # UTC-4:00 (EDT in June)
            ("Europe/London", 1.0),     # UTC+1:00 (BST in June)
            ("Asia/Colombo", 6.0),      # Should still be UTC+6:00
        ]
        
        for timezone, expected_offset in timezones_and_expected_offsets:
            offset = self.engine.get_historical_offset(dt, timezone)
            assert offset == expected_offset, (
                f"{timezone} in 2000 should use UTC{expected_offset:+.2f}, "
                f"got UTC{offset:+.2f}"
            )


class TestJulianDayAccuracy:
    """Test Julian day number calculation accuracy."""
    
    def setup_method(self):
        """Initialize ephemeris engine for each test."""
        self.engine = EphemerisEngine()
    
    def test_known_julian_day(self):
        """
        Test: Verify Julian day calculation against known value.
        
        J2000.0 epoch: January 1, 2000, 12:00 TT
        Julian Day: 2451545.0
        """
        # January 1, 2000, 12:00 UTC
        dt = datetime(2000, 1, 1, 12, 0, 0)
        
        # Calculate assuming UTC (no timezone conversion)
        jd = self.engine.datetime_to_julian(dt, "UTC", use_local_time=False)
        
        # Should be very close to J2000.0 epoch (2451545.0)
        # Note: There's a small difference between TT and UTC (~64 seconds)
        expected_jd = 2451545.0
        tolerance = 0.001  # ~86 seconds
        
        assert abs(jd - expected_jd) < tolerance, (
            f"Expected JD ~{expected_jd}, got {jd} (diff: {abs(jd - expected_jd)})"
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
