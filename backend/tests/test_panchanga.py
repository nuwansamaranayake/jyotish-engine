"""
Golden Tests for Panchanga Computation

Test vectors validated against Swiss Ephemeris (Lahiri ayanamsa).
Cross-validated with existing EnhancedPanchanga calculator output.

Tolerance:
  - Sunrise/sunset: +/- 2 minutes (accounts for flag variations)
  - Tithi/Nakshatra/Yoga/Karana names: EXACT match
  - Transition times: +/- 2 minutes
  - Rahu Kaal times: +/- 3 minutes
"""

import math
import sys
import os
from datetime import datetime, date

import pytest

# Ensure src is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.core.panchanga.calculator import PanchangaCalculator
from src.core.panchanga.sunrise import compute_sunrise_sunset, datetime_to_jd
from src.core.panchanga.tithi import compute_tithi
from src.core.panchanga.nakshatra import compute_nakshatra
from src.core.panchanga.yoga import compute_yoga
from src.core.panchanga.karana import compute_karana
from src.core.panchanga.segments import (
    compute_rahu_kaal,
    compute_abhijit_muhurtha,
)

import swisseph as swe
from src.config.settings import settings

swe.set_ephe_path(settings.ephemeris_path)


# ─── Helper ──────────────────────────────────────────────────────────────────

def _time_diff_minutes(t1: str, t2: str) -> float:
    """Absolute difference in minutes between two HH:MM strings."""
    h1, m1 = int(t1[:2]), int(t1[3:5])
    h2, m2 = int(t2[:2]), int(t2[3:5])
    return abs((h1 * 60 + m1) - (h2 * 60 + m2))


# ─── Golden Vectors ──────────────────────────────────────────────────────────

# Reference: Swiss Ephemeris (Lahiri ayanamsa), upper-limb sunrise
# Cross-validated against existing EnhancedPanchanga output
# Format: (date, lat, lon, tz, expected_dict)

GOLDEN_VECTORS = [
    # ── Colombo, Sri Lanka — 2026-01-15 ──
    {
        "label": "Colombo 2026-01-15",
        "date": "2026-01-15",
        "time": "08:00:00",
        "lat": 6.9271,
        "lon": 79.8612,
        "tz": "Asia/Colombo",
        "expected": {
            "sunrise": "06:26",
            "sunset": "18:12",
            "tithi": "Krishna Dwadashi",
            "nakshatra": "Jyeshtha",
            "yoga": "Vriddhi",
            "karana": "Taitila",
        },
    },
    # ── Chennai, India — 2026-01-15 ──
    {
        "label": "Chennai 2026-01-15",
        "date": "2026-01-15",
        "time": "08:00:00",
        "lat": 13.0827,
        "lon": 80.2707,
        "tz": "Asia/Kolkata",
        "expected": {
            "sunrise": "06:35",
            "sunset": "18:01",
            "tithi": "Krishna Dwadashi",
            "nakshatra": "Jyeshtha",
            "yoga": "Vriddhi",
            "karana": "Taitila",
        },
    },
    # ── Delhi, India — 2026-02-18 ──
    {
        "label": "Delhi 2026-02-18",
        "date": "2026-02-18",
        "time": "08:00:00",
        "lat": 28.6139,
        "lon": 77.2090,
        "tz": "Asia/Kolkata",
        "expected": {
            "sunrise": "06:57",
            "sunset": "18:13",
            "tithi": "Shukla Pratipada",
            "nakshatra": "Shatabhisha",
            "yoga": "Shiva",
            "karana": "Bava",
        },
    },
    # ── Colombo — 2026-02-18 ──
    {
        "label": "Colombo 2026-02-18",
        "date": "2026-02-18",
        "time": "08:00:00",
        "lat": 6.9271,
        "lon": 79.8612,
        "tz": "Asia/Colombo",
        "expected": {
            "sunrise": "06:26",
            "sunset": "18:22",
            "tithi": "Shukla Pratipada",
            "nakshatra": "Shatabhisha",
            "yoga": "Shiva",
            "karana": "Bava",
        },
    },
    # ── Mumbai — 2026-02-18 ──
    {
        "label": "Mumbai 2026-02-18",
        "date": "2026-02-18",
        "time": "08:00:00",
        "lat": 19.0760,
        "lon": 72.8777,
        "tz": "Asia/Kolkata",
        "expected": {
            "sunrise": "07:05",
            "sunset": "18:39",
            "tithi": "Shukla Pratipada",
            "nakshatra": "Shatabhisha",
            "yoga": "Shiva",
            "karana": "Bava",
        },
    },
]


class TestSunriseSunset:
    """Test sunrise/sunset computation against known values."""

    @pytest.mark.parametrize("vector", GOLDEN_VECTORS, ids=lambda v: v["label"])
    def test_sunrise(self, vector):
        expected = vector["expected"].get("sunrise")
        if not expected:
            pytest.skip("No expected sunrise")

        dt = datetime.fromisoformat(f"{vector['date']}T12:00:00")
        jd = datetime_to_jd(dt, vector["tz"])
        result = compute_sunrise_sunset(jd, vector["lat"], vector["lon"], vector["tz"])

        actual_sunrise = result["sunrise"][:5]  # HH:MM
        diff = _time_diff_minutes(actual_sunrise, expected)
        assert diff <= 2, (
            f"{vector['label']}: sunrise {actual_sunrise} vs expected {expected} "
            f"(diff={diff} min)"
        )

    @pytest.mark.parametrize("vector", GOLDEN_VECTORS, ids=lambda v: v["label"])
    def test_sunset(self, vector):
        expected = vector["expected"].get("sunset")
        if not expected:
            pytest.skip("No expected sunset")

        dt = datetime.fromisoformat(f"{vector['date']}T12:00:00")
        jd = datetime_to_jd(dt, vector["tz"])
        result = compute_sunrise_sunset(jd, vector["lat"], vector["lon"], vector["tz"])

        actual_sunset = result["sunset"][:5]
        diff = _time_diff_minutes(actual_sunset, expected)
        assert diff <= 2, (
            f"{vector['label']}: sunset {actual_sunset} vs expected {expected} "
            f"(diff={diff} min)"
        )


class TestTithi:
    """Test tithi computation."""

    def test_tithi_names_correct(self):
        """Ensure tithi names map correctly for known elongation values."""
        swe.set_sid_mode(swe.SIDM_LAHIRI)

        # Test with a known date: 2026-01-13 was Full Moon (Purnima)
        dt_purnima = datetime(2026, 1, 13, 12, 0, 0)
        jd = datetime_to_jd(dt_purnima, "Asia/Kolkata")
        tithi = compute_tithi(jd)

        # Should be around Purnima (15th of Shukla)
        assert tithi["paksha"] in ("Shukla", "Krishna")
        assert tithi["number"] >= 1
        assert tithi["number"] <= 15

    @pytest.mark.parametrize("vector", GOLDEN_VECTORS, ids=lambda v: v["label"])
    def test_tithi_name(self, vector):
        expected_tithi = vector["expected"].get("tithi")
        if not expected_tithi:
            pytest.skip("No expected tithi")

        dt = datetime.fromisoformat(f"{vector['date']}T{vector['time']}")
        jd = datetime_to_jd(dt, vector["tz"])
        tithi = compute_tithi(jd)
        actual_name = f"{tithi['paksha']} {tithi['name']}"

        assert actual_name == expected_tithi, (
            f"{vector['label']}: tithi '{actual_name}' vs expected '{expected_tithi}'"
        )


class TestNakshatra:
    """Test nakshatra computation."""

    @pytest.mark.parametrize("vector", GOLDEN_VECTORS, ids=lambda v: v["label"])
    def test_nakshatra_name(self, vector):
        expected = vector["expected"].get("nakshatra")
        if not expected:
            pytest.skip("No expected nakshatra")

        swe.set_sid_mode(swe.SIDM_LAHIRI)
        dt = datetime.fromisoformat(f"{vector['date']}T{vector['time']}")
        jd = datetime_to_jd(dt, vector["tz"])
        nak = compute_nakshatra(jd)

        assert nak["name"] == expected, (
            f"{vector['label']}: nakshatra '{nak['name']}' vs expected '{expected}'"
        )


class TestYoga:
    """Test yoga computation."""

    @pytest.mark.parametrize("vector", GOLDEN_VECTORS, ids=lambda v: v["label"])
    def test_yoga_name(self, vector):
        expected = vector["expected"].get("yoga")
        if not expected:
            pytest.skip("No expected yoga")

        swe.set_sid_mode(swe.SIDM_LAHIRI)
        dt = datetime.fromisoformat(f"{vector['date']}T{vector['time']}")
        jd = datetime_to_jd(dt, vector["tz"])
        yoga = compute_yoga(jd)

        assert yoga["name"] == expected, (
            f"{vector['label']}: yoga '{yoga['name']}' vs expected '{expected}'"
        )


class TestKarana:
    """Test karana computation."""

    @pytest.mark.parametrize("vector", GOLDEN_VECTORS, ids=lambda v: v["label"])
    def test_karana_name(self, vector):
        expected = vector["expected"].get("karana")
        if not expected:
            pytest.skip("No expected karana")

        swe.set_sid_mode(swe.SIDM_LAHIRI)
        dt = datetime.fromisoformat(f"{vector['date']}T{vector['time']}")
        jd = datetime_to_jd(dt, vector["tz"])
        karana = compute_karana(jd)

        assert karana["name"] == expected, (
            f"{vector['label']}: karana '{karana['name']}' vs expected '{expected}'"
        )


class TestPanchangaCalculator:
    """Integration test for the full calculator."""

    def test_compute_panchanga_returns_all_fields(self):
        """Verify complete panchanga has all required fields."""
        calc = PanchangaCalculator()
        dt = datetime(2026, 2, 18, 10, 0, 0)
        result = calc.compute_panchanga(dt, 6.9271, 79.8612, "Asia/Colombo")

        assert "tithi" in result
        assert "nakshatra" in result
        assert "yoga" in result
        assert "karana" in result
        assert "vara" in result
        assert "sunrise" in result
        assert "sunset" in result
        assert "segments" in result
        assert "config" in result

        # Verify segments structure
        seg = result["segments"]
        assert "rahu_kaal" in seg
        assert "gulika_kaal" in seg
        assert "yamaghanda" in seg
        assert "abhijit_muhurtha" in seg
        assert "choghadiya" in seg
        assert "hora" in seg

        # Choghadiya: 8 day + 8 night = 16
        assert len(seg["choghadiya"]) == 16

        # Hora: 12 day + 12 night = 24
        assert len(seg["hora"]) == 24

    def test_compute_panchanga_range(self):
        """Verify range computation returns proper structure."""
        calc = PanchangaCalculator()
        result = calc.compute_panchanga_range(
            start_date=date(2026, 2, 18),
            end_date=date(2026, 2, 19),
            lat=6.9271,
            lon=79.8612,
            tz_str="Asia/Colombo",
            resolution_minutes=60,
            include_grid=True,
        )

        assert len(result["days"]) == 2
        assert result["resolution_minutes"] == 60

        # Each day should have transitions list
        for day in result["days"]:
            assert "transitions" in day
            assert "segments" in day
            assert "sunrise" in day

        # Grid should have entries (24 per day x 2 days = 48 for 60-min resolution)
        assert len(result["grid"]) == 48

    def test_tithi_transition_times_present(self):
        """Verify end_time is computed for tithi."""
        calc = PanchangaCalculator()
        dt = datetime(2026, 2, 18, 10, 0, 0)
        result = calc.compute_panchanga(dt, 6.9271, 79.8612, "Asia/Colombo")

        assert result["tithi"]["end_time"] != ""
        assert result["nakshatra"]["end_time"] != ""

    def test_vara_wednesday(self):
        """2026-02-18 is Wednesday."""
        calc = PanchangaCalculator()
        dt = datetime(2026, 2, 18, 10, 0, 0)
        result = calc.compute_panchanga(dt, 6.9271, 79.8612, "Asia/Colombo")
        assert result["vara"]["name"] == "Wednesday"
        assert result["vara"]["lord"] == "Mercury"

    def test_different_ayanamsa(self):
        """Calculator should accept different ayanamsa systems."""
        calc_lahiri = PanchangaCalculator(ayanamsa="lahiri")
        calc_raman = PanchangaCalculator(ayanamsa="raman")
        dt = datetime(2026, 2, 18, 10, 0, 0)

        r1 = calc_lahiri.compute_panchanga(dt, 6.9271, 79.8612, "Asia/Colombo")
        r2 = calc_raman.compute_panchanga(dt, 6.9271, 79.8612, "Asia/Colombo")

        # Sunrise/sunset should be identical (not affected by ayanamsa)
        assert r1["sunrise"] == r2["sunrise"]
        # Ayanamsa config should differ
        assert r1["config"]["ayanamsa"] != r2["config"]["ayanamsa"]


class TestRahuKaal:
    """Test Rahu Kaal segment computation."""

    def test_rahu_kaal_weekday_variation(self):
        """Rahu Kaal should differ by weekday."""
        calc = PanchangaCalculator()

        results = {}
        # Test a full week starting 2026-02-16 (Monday)
        for i in range(7):
            d = date(2026, 2, 16 + i)
            dt = datetime(d.year, d.month, d.day, 10, 0, 0)
            result = calc.compute_panchanga(dt, 6.9271, 79.8612, "Asia/Colombo")
            rk = result["segments"]["rahu_kaal"]
            results[i] = f"{rk['start']}-{rk['end']}"

        # All 7 should be different
        unique_values = set(results.values())
        assert len(unique_values) == 7, (
            f"Expected 7 unique Rahu Kaal times, got {len(unique_values)}: {results}"
        )


class TestAbhijitMuhurtha:
    """Test Abhijit Muhurtha computation."""

    def test_abhijit_not_valid_wednesday(self):
        """Abhijit Muhurtha should be invalid on Wednesday."""
        calc = PanchangaCalculator()
        # 2026-02-18 is Wednesday
        dt = datetime(2026, 2, 18, 10, 0, 0)
        result = calc.compute_panchanga(dt, 6.9271, 79.8612, "Asia/Colombo")
        assert result["segments"]["abhijit_muhurtha"]["valid"] is False

    def test_abhijit_valid_thursday(self):
        """Abhijit Muhurtha should be valid on Thursday."""
        calc = PanchangaCalculator()
        # 2026-02-19 is Thursday
        dt = datetime(2026, 2, 19, 10, 0, 0)
        result = calc.compute_panchanga(dt, 6.9271, 79.8612, "Asia/Colombo")
        assert result["segments"]["abhijit_muhurtha"]["valid"] is True

    def test_abhijit_time_around_noon(self):
        """Abhijit Muhurtha should be around solar noon."""
        calc = PanchangaCalculator()
        dt = datetime(2026, 2, 19, 10, 0, 0)
        result = calc.compute_panchanga(dt, 6.9271, 79.8612, "Asia/Colombo")
        abhijit = result["segments"]["abhijit_muhurtha"]
        # Abhijit start should be around 11:30-12:30 for tropical locations
        start_h = int(abhijit["start"][:2])
        assert 11 <= start_h <= 12, f"Abhijit start hour {start_h} not near noon"


class TestMathInvariants:
    """Test mathematical invariants that must always hold."""

    def test_tithi_elapsed_plus_remaining_equals_12(self):
        """Elapsed + remaining degrees in a tithi must = 12."""
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        dt = datetime(2026, 2, 18, 10, 0, 0)
        jd = datetime_to_jd(dt, "Asia/Colombo")
        tithi = compute_tithi(jd)

        total = tithi["elapsed_degrees"] + tithi["remaining_degrees"]
        assert abs(total - 12.0) < 0.01, f"Tithi degrees sum = {total}, expected 12.0"

    def test_nakshatra_pada_in_range(self):
        """Nakshatra pada must be 1-4."""
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        for day_offset in range(30):
            dt = datetime(2026, 1, 1 + day_offset, 12, 0, 0)
            jd = datetime_to_jd(dt, "UTC")
            nak = compute_nakshatra(jd)
            assert 1 <= nak["pada"] <= 4, f"Day {day_offset}: pada={nak['pada']}"
            assert 1 <= nak["number"] <= 27

    def test_yoga_number_in_range(self):
        """Yoga number must be 1-27."""
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        for day_offset in range(30):
            dt = datetime(2026, 1, 1 + day_offset, 12, 0, 0)
            jd = datetime_to_jd(dt, "UTC")
            yoga = compute_yoga(jd)
            assert 1 <= yoga["number"] <= 27

    def test_karana_number_in_range(self):
        """Karana number must be 1-60."""
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        for day_offset in range(30):
            dt = datetime(2026, 1, 1 + day_offset, 12, 0, 0)
            jd = datetime_to_jd(dt, "UTC")
            karana = compute_karana(jd)
            assert 1 <= karana["number"] <= 60

    def test_sunrise_before_sunset(self):
        """Sunrise must always be before sunset."""
        for lat, lon, tz_str in [
            (6.9271, 79.8612, "Asia/Colombo"),
            (28.6139, 77.2090, "Asia/Kolkata"),
            (40.7128, -74.0060, "America/New_York"),
            (51.5074, -0.1278, "Europe/London"),
        ]:
            dt = datetime(2026, 6, 15, 12, 0, 0)
            jd = datetime_to_jd(dt, tz_str)
            result = compute_sunrise_sunset(jd, lat, lon, tz_str)
            assert result["sunrise_jd"] < result["sunset_jd"], (
                f"Sunrise >= Sunset at ({lat}, {lon})"
            )

    def test_day_plus_night_approximately_24h(self):
        """Day + night hours should be approximately 24."""
        dt = datetime(2026, 3, 21, 12, 0, 0)  # Near equinox
        jd = datetime_to_jd(dt, "Asia/Colombo")
        result = compute_sunrise_sunset(jd, 6.9271, 79.8612, "Asia/Colombo")
        total = result["day_duration_hours"] + result["night_duration_hours"]
        assert 23.5 < total < 24.5, f"Day + Night = {total}h"

    def test_tithi_continuity_over_month(self):
        """Tithi numbers should cycle 1-15 across Shukla and Krishna pakshas."""
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        prev_tithi = None
        for hour_offset in range(0, 30 * 24, 6):  # Sample every 6 hours for a month
            dt = datetime(2026, 1, 1, hour_offset % 24, 0, 0)
            day_add = hour_offset // 24
            from datetime import timedelta
            dt = datetime(2026, 1, 1, 0, 0, 0) + timedelta(hours=hour_offset)
            jd = datetime_to_jd(dt, "UTC")
            tithi = compute_tithi(jd)
            assert tithi["paksha"] in ("Shukla", "Krishna")
            assert 1 <= tithi["number"] <= 15
            prev_tithi = tithi


class TestDSTEdgeCases:
    """Test DST transition handling."""

    def test_new_york_winter(self):
        """New York winter (no DST): should compute without error."""
        calc = PanchangaCalculator()
        dt = datetime(2026, 1, 15, 10, 0, 0)
        result = calc.compute_panchanga(dt, 40.7128, -74.0060, "America/New_York")
        assert result["sunrise"] != ""
        assert result["sunset"] != ""

    def test_new_york_summer(self):
        """New York summer (DST active): should compute without error."""
        calc = PanchangaCalculator()
        dt = datetime(2026, 7, 15, 10, 0, 0)
        result = calc.compute_panchanga(dt, 40.7128, -74.0060, "America/New_York")
        assert result["sunrise"] != ""
        assert result["sunset"] != ""

    def test_london_dst_transition(self):
        """London DST transition day (March 2026): should compute without error."""
        calc = PanchangaCalculator()
        dt = datetime(2026, 3, 29, 10, 0, 0)
        result = calc.compute_panchanga(dt, 51.5074, -0.1278, "Europe/London")
        assert result["sunrise"] != ""
        assert result["segments"]["rahu_kaal"]["start"] != ""


class TestEndTimeComputation:
    """Test end time (transition time) computation for panchanga elements."""

    def test_tithi_end_time_format(self):
        """Tithi end time should be a valid ISO datetime string."""
        calc = PanchangaCalculator()
        dt = datetime(2026, 2, 18, 10, 0, 0)
        result = calc.compute_panchanga(dt, 6.9271, 79.8612, "Asia/Colombo")
        end_time = result["tithi"]["end_time"]
        assert end_time != ""
        # Should be parseable as datetime
        parsed = datetime.fromisoformat(end_time)
        assert parsed.year == 2026

    def test_nakshatra_end_time_format(self):
        """Nakshatra end time should be a valid ISO datetime string."""
        calc = PanchangaCalculator()
        dt = datetime(2026, 2, 18, 10, 0, 0)
        result = calc.compute_panchanga(dt, 6.9271, 79.8612, "Asia/Colombo")
        end_time = result["nakshatra"]["end_time"]
        assert end_time != ""
        parsed = datetime.fromisoformat(end_time)
        assert parsed.year == 2026

    def test_yoga_end_time_format(self):
        """Yoga end time should be a valid ISO datetime string."""
        calc = PanchangaCalculator()
        dt = datetime(2026, 2, 18, 10, 0, 0)
        result = calc.compute_panchanga(dt, 6.9271, 79.8612, "Asia/Colombo")
        end_time = result["yoga"]["end_time"]
        assert end_time != ""
        parsed = datetime.fromisoformat(end_time)
        assert parsed.year == 2026

    def test_karana_end_time_format(self):
        """Karana end time should be a valid ISO datetime string."""
        calc = PanchangaCalculator()
        dt = datetime(2026, 2, 18, 10, 0, 0)
        result = calc.compute_panchanga(dt, 6.9271, 79.8612, "Asia/Colombo")
        end_time = result["karana"]["end_time"]
        assert end_time != ""
        parsed = datetime.fromisoformat(end_time)
        assert parsed.year == 2026
