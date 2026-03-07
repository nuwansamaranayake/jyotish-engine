"""
Tests for the Time Transformer adapter layer.

Covers: DST transitions, half-hour offsets, 45-minute offsets,
historical timezone changes, validation, and Julian Day correctness.
"""

import pytest
from datetime import datetime, timezone
from src.core.time_transformer import TimeTransformer, TimeResult


class TestConversions:
    """Verify correct local → UTC → Julian Day conversions."""

    def setup_method(self):
        self.tt = TimeTransformer()

    # ── DST ──

    def test_houston_summer_cdt(self):
        r = self.tt.to_utc("2000-07-09T20:27:00", "America/Chicago")
        assert r.utc_offset_str == "-05:00"
        assert r.utc_datetime.hour == 1
        assert r.utc_datetime.day == 10  # crosses midnight

    def test_houston_winter_cst(self):
        r = self.tt.to_utc("2000-01-15T20:27:00", "America/Chicago")
        assert r.utc_offset_str == "-06:00"
        assert r.utc_datetime.hour == 2

    def test_london_summer_bst(self):
        r = self.tt.to_utc("1985-06-21T09:15:00", "Europe/London")
        assert r.utc_offset_str == "+01:00"
        assert r.utc_datetime.hour == 8

    def test_london_winter_gmt(self):
        r = self.tt.to_utc("1985-01-15T09:15:00", "Europe/London")
        assert r.utc_offset_str == "+00:00"
        assert r.utc_datetime.hour == 9

    def test_sydney_summer_aedt(self):
        r = self.tt.to_utc("1995-01-15T10:00:00", "Australia/Sydney")
        assert r.utc_offset_str == "+11:00"

    def test_sydney_winter_aest(self):
        r = self.tt.to_utc("1995-07-15T10:00:00", "Australia/Sydney")
        assert r.utc_offset_str == "+10:00"

    # ── Half-hour offsets ──

    def test_adelaide_standard(self):
        r = self.tt.to_utc("2012-09-11T11:13:00", "Australia/Adelaide")
        assert r.utc_offset_str == "+09:30"
        assert r.utc_offset_minutes == 570
        assert r.utc_datetime.hour == 1
        assert r.utc_datetime.minute == 43

    def test_adelaide_dst(self):
        r = self.tt.to_utc("2013-01-15T14:00:00", "Australia/Adelaide")
        assert r.utc_offset_str == "+10:30"
        assert r.utc_offset_minutes == 630

    def test_india_always_530(self):
        summer = self.tt.to_utc("1990-06-15T14:30:00", "Asia/Kolkata")
        winter = self.tt.to_utc("1990-12-15T14:30:00", "Asia/Kolkata")
        assert summer.utc_offset_str == "+05:30"
        assert winter.utc_offset_str == "+05:30"
        assert summer.utc_offset_minutes == 330

    def test_nepal_545(self):
        r = self.tt.to_utc("2000-06-15T10:00:00", "Asia/Kathmandu")
        assert r.utc_offset_str == "+05:45"
        assert r.utc_offset_minutes == 345
        assert r.utc_datetime.hour == 4
        assert r.utc_datetime.minute == 15

    # ── Historical ──

    def test_sri_lanka_before_change(self):
        r = self.tt.to_utc("1995-06-15T08:00:00", "Asia/Colombo")
        assert r.utc_offset_str == "+05:30"

    def test_sri_lanka_during_plus6(self):
        r = self.tt.to_utc("2002-03-15T08:00:00", "Asia/Colombo")
        assert r.utc_offset_str == "+06:00"
        assert r.utc_offset_minutes == 360

    def test_sri_lanka_after_revert(self):
        r = self.tt.to_utc("2010-06-15T08:00:00", "Asia/Colombo")
        assert r.utc_offset_str == "+05:30"

    # ── Julian Day ──

    def test_jd_changes_with_timezone(self):
        jd_adl = self.tt.to_julian_day("2012-09-11T11:13:00", "Australia/Adelaide")
        jd_utc = self.tt.to_julian_day("2012-09-11T11:13:00", "UTC")
        assert jd_adl < jd_utc  # Adelaide is ahead, so UTC time is earlier
        diff_hours = (jd_utc - jd_adl) * 24
        assert 9.4 < diff_hours < 9.6  # ~9.5h difference

    def test_jd_dst_difference(self):
        jd_summer = self.tt.to_julian_day("2000-07-09T20:27:00", "America/Chicago")
        jd_winter = self.tt.to_julian_day("2000-01-09T20:27:00", "America/Chicago")
        assert jd_summer != jd_winter

    def test_from_datetime(self):
        """from_datetime() should produce same JD as to_julian_day()."""
        dt = datetime(2012, 9, 11, 11, 13)
        jd1 = self.tt.from_datetime(dt, "Australia/Adelaide")
        jd2 = self.tt.to_julian_day("2012-09-11T11:13:00", "Australia/Adelaide")
        assert abs(jd1 - jd2) < 1e-10

    def test_utc_to_julian_day(self):
        dt = datetime(2012, 9, 11, 1, 43, tzinfo=timezone.utc)
        jd = self.tt.utc_to_julian_day(dt)
        assert jd > 0


class TestValidation:
    """Verify rejection of bad timezone inputs."""

    def setup_method(self):
        self.tt = TimeTransformer()

    def test_reject_etc_gmt(self):
        with pytest.raises(ValueError, match="Fixed-offset"):
            self.tt.to_utc("2000-01-01T12:00:00", "Etc/GMT+6")

    def test_reject_etc_gmt_negative(self):
        with pytest.raises(ValueError, match="Fixed-offset"):
            self.tt.to_utc("2000-01-01T12:00:00", "Etc/GMT-5")

    def test_reject_numeric(self):
        with pytest.raises(ValueError, match="Numeric"):
            self.tt.to_utc("2000-01-01T12:00:00", "+5.5")

    def test_reject_unknown(self):
        with pytest.raises(ValueError, match="Unknown timezone"):
            self.tt.to_utc("2000-01-01T12:00:00", "Fake/Timezone")

    def test_reject_empty(self):
        with pytest.raises(ValueError):
            self.tt.to_utc("2000-01-01T12:00:00", "")

    def test_allow_utc(self):
        r = self.tt.to_utc("2000-01-01T12:00:00", "UTC")
        assert r.utc_offset_str == "+00:00"

    def test_reject_bad_datetime(self):
        with pytest.raises(ValueError):
            self.tt.to_utc("not-a-date", "Asia/Colombo")


class TestResult:
    """Verify TimeResult dataclass properties."""

    def setup_method(self):
        self.tt = TimeTransformer()

    def test_immutable(self):
        r = self.tt.to_utc("2000-01-01T12:00:00", "Asia/Colombo")
        with pytest.raises(AttributeError):
            r.utc_datetime = datetime.now()

    def test_all_fields_present(self):
        r = self.tt.to_utc("2012-09-11T11:13:00", "Australia/Adelaide")
        assert r.utc_datetime is not None
        assert r.julian_day > 0
        assert r.utc_offset_str == "+09:30"
        assert r.utc_offset_minutes == 570
        assert isinstance(r.dst_active, bool)
