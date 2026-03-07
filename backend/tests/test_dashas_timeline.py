"""
Comprehensive unit tests for Vimshottari Dasha timeline export.

These tests ensure:
1. Correct 3-level timeline generation (Maha/Antar/Pratyantar)
2. Accurate date calculations
3. Proper duration calculations
4. Sequence correctness
5. Edge cases and boundary conditions
6. Backward compatibility with existing functionality
"""

import pytest
from datetime import datetime, timedelta
from src.core.dashas import VimshottariDasha, VIMSHOTTARI_YEARS, DASHA_SEQUENCE


class TestVimshottariTimelineExport:
    """Test suite for export_full_timeline method."""
    
    @pytest.fixture
    def sample_vimshottari(self):
        """
        Create a sample Vimshottari calculator for testing.
        Moon at 125.5° (Magha nakshatra) - starts with Ketu dasha.
        """
        moon_longitude = 125.5  # Magha nakshatra (Ketu dasha)
        birth_datetime = datetime(2000, 1, 1, 12, 0, 0)
        return VimshottariDasha(moon_longitude, birth_datetime)
    
    def test_timeline_export_level_1_mahadasha_only(self, sample_vimshottari):
        """Test Level 1: Mahadasha only export."""
        timeline = sample_vimshottari.export_full_timeline(num_cycles=1, include_levels=1)
        
        # Should have 9 mahadashas (one complete 120-year cycle)
        assert len(timeline) == 9, "Should have 9 mahadashas in one cycle"
        
        # First maha should be balance of starting dasha (Ketu)
        assert timeline[0]['planet'] == 'Ketu'
        assert timeline[0]['is_balance'] == True
        
        # No antardashas at level 1
        for maha in timeline:
            assert 'antardashas' not in maha, "Level 1 should not include antardashas"
    
    def test_timeline_export_level_2_with_antardashas(self, sample_vimshottari):
        """Test Level 2: Mahadasha + Antardasha export."""
        timeline = sample_vimshottari.export_full_timeline(num_cycles=1, include_levels=2)
        
        assert len(timeline) == 9
        
        # Each mahadasha should have antardashas
        for maha in timeline:
            assert 'antardashas' in maha
            assert len(maha['antardashas']) == 9, "Each mahadasha should have 9 antardashas"
            
            # But no pratyantar at level 2
            for antar in maha['antardashas']:
                assert 'pratyantar_dashas' not in antar, "Level 2 should not include pratyantar"
    
    def test_timeline_export_level_3_full_hierarchy(self, sample_vimshottari):
        """Test Level 3: Complete Maha + Antar + Pratyantar export."""
        timeline = sample_vimshottari.export_full_timeline(num_cycles=1, include_levels=3)
        
        assert len(timeline) == 9
        
        # Check complete hierarchy
        maha_count = 0
        antar_count = 0
        pratyantar_count = 0
        
        for maha in timeline:
            maha_count += 1
            assert 'antardashas' in maha
            
            for antar in maha['antardashas']:
                antar_count += 1
                assert 'pratyantar_dashas' in antar
                assert len(antar['pratyantar_dashas']) == 9
                
                for pratyantar in antar['pratyantar_dashas']:
                    pratyantar_count += 1
                    assert 'planet' in pratyantar
                    assert 'start_date' in pratyantar
                    assert 'end_date' in pratyantar
        
        # Total counts
        assert maha_count == 9
        assert antar_count == 81  # 9 mahas × 9 antars
        assert pratyantar_count == 729  # 9 mahas × 9 antars × 9 pratyantars
    
    def test_timeline_duration_accuracy(self, sample_vimshottari):
        """Test that total duration equals 120 years per cycle."""
        timeline = sample_vimshottari.export_full_timeline(num_cycles=1, include_levels=1)
        
        # Calculate total duration
        total_years = sum(maha['duration_years'] for maha in timeline)
        
        # Should equal 120 years (allowing small floating point error)
        assert abs(total_years - 120.0) < 0.01, f"Total duration should be 120 years, got {total_years}"
    
    def test_timeline_date_continuity(self, sample_vimshottari):
        """Test that dates are continuous with no gaps or overlaps."""
        timeline = sample_vimshottari.export_full_timeline(num_cycles=1, include_levels=3)
        
        # Check mahadasha level continuity
        for i in range(len(timeline) - 1):
            current_end = datetime.fromisoformat(timeline[i]['end_date'])
            next_start = datetime.fromisoformat(timeline[i + 1]['start_date'])
            
            # End of current should equal start of next (or very close due to rounding)
            time_diff = abs((next_start - current_end).total_seconds())
            assert time_diff < 1, f"Gap found between {timeline[i]['planet']} and {timeline[i+1]['planet']}"
        
        # Check antardasha level continuity within first mahadasha
        first_maha = timeline[0]
        antardashas = first_maha['antardashas']
        
        for i in range(len(antardashas) - 1):
            current_end = datetime.fromisoformat(antardashas[i]['end_date'])
            next_start = datetime.fromisoformat(antardashas[i + 1]['start_date'])
            time_diff = abs((next_start - current_end).total_seconds())
            assert time_diff < 1, "Antardasha gap found"
    
    def test_timeline_planet_sequence(self, sample_vimshottari):
        """Test that planet sequence follows Vimshottari order."""
        timeline = sample_vimshottari.export_full_timeline(num_cycles=1, include_levels=2)
        
        # Starting planet should be Ketu for this test case
        assert timeline[0]['planet'] == 'Ketu'
        
        # Check sequence follows DASHA_SEQUENCE
        ketu_index = DASHA_SEQUENCE.index('Ketu')
        
        for i, maha in enumerate(timeline):
            expected_planet = DASHA_SEQUENCE[(ketu_index + i) % len(DASHA_SEQUENCE)]
            assert maha['planet'] == expected_planet, f"Expected {expected_planet}, got {maha['planet']}"
            
            # Check antardasha sequence within this mahadasha
            maha_planet_index = DASHA_SEQUENCE.index(maha['planet'])
            for j, antar in enumerate(maha['antardashas']):
                expected_antar = DASHA_SEQUENCE[(maha_planet_index + j) % len(DASHA_SEQUENCE)]
                assert antar['planet'] == expected_antar
    
    def test_timeline_multiple_cycles(self, sample_vimshottari):
        """Test multiple 120-year cycles."""
        timeline = sample_vimshottari.export_full_timeline(num_cycles=2, include_levels=1)
        
        # Should have 18 mahadashas (2 cycles × 9 planets)
        # Note: First mahadasha is balance, then 8 complete, then 9 more for second cycle
        assert len(timeline) >= 17  # At least one full cycle after balance
        
        # Total duration should be approximately 240 years
        total_years = sum(maha['duration_years'] for maha in timeline)
        assert total_years > 239 and total_years < 241
    
    def test_timeline_invalid_levels(self, sample_vimshottari):
        """Test that invalid levels raise appropriate errors."""
        with pytest.raises(ValueError, match="include_levels must be 1, 2, or 3"):
            sample_vimshottari.export_full_timeline(num_cycles=1, include_levels=0)
        
        with pytest.raises(ValueError, match="include_levels must be 1, 2, or 3"):
            sample_vimshottari.export_full_timeline(num_cycles=1, include_levels=4)
    
    def test_timeline_first_balance_period(self, sample_vimshottari):
        """Test that balance period is correctly calculated."""
        timeline = sample_vimshottari.export_full_timeline(num_cycles=1, include_levels=1)
        
        first_maha = timeline[0]
        
        # First period should be marked as balance
        assert first_maha['is_balance'] == True
        
        # Balance period should be less than full dasha duration
        full_ketu_years = VIMSHOTTARI_YEARS['Ketu']
        assert first_maha['duration_years'] < full_ketu_years
        assert first_maha['duration_years'] > 0
    
    def test_timeline_antardasha_proportions(self, sample_vimshottari):
        """Test that antardashas have correct proportional durations."""
        timeline = sample_vimshottari.export_full_timeline(num_cycles=1, include_levels=2)
        
        # Take first complete mahadasha (not balance)
        # First is Ketu balance, second is Venus (full period)
        venus_maha = None
        for maha in timeline:
            if maha['planet'] == 'Venus' and not maha.get('is_balance', False):
                venus_maha = maha
                break
        
        assert venus_maha is not None
        
        # Venus mahadasha is 20 years
        assert abs(venus_maha['duration_years'] - 20.0) < 0.01
        
        # Check antardashas sum to mahadasha duration
        total_antar_years = sum(antar['duration_years'] for antar in venus_maha['antardashas'])
        assert abs(total_antar_years - venus_maha['duration_years']) < 0.1
        
        # Venus-Venus antardasha should be (20 × 20) / 120 = 3.333... years
        venus_venus_antar = venus_maha['antardashas'][0]
        assert venus_venus_antar['planet'] == 'Venus'
        expected_duration = (20.0 * 20.0) / 120.0
        assert abs(venus_venus_antar['duration_years'] - expected_duration) < 0.01
    
    def test_timeline_backward_compatibility(self, sample_vimshottari):
        """Test that new method doesn't break existing functionality."""
        # Test that old methods still work
        mahadashas = sample_vimshottari.calculate_mahadashas(num_cycles=1)
        assert len(mahadashas) == 9
        
        current_dasha = sample_vimshottari.get_current_dasha(datetime(2005, 1, 1))
        assert 'mahadasha' in current_dasha
        assert 'antardasha' in current_dasha
        assert 'pratyantardasha' in current_dasha
        
        complete_tree = sample_vimshottari.get_complete_dasha_tree(num_mahadashas=3)
        assert len(complete_tree) == 3
    
    def test_timeline_edge_case_moon_at_boundary(self):
        """Test timeline with Moon at nakshatra boundary."""
        # Moon at 13.3° (very start of Bharani, second nakshatra)
        moon_longitude = 13.35
        birth_datetime = datetime(1990, 6, 15, 10, 30, 0)
        vd = VimshottariDasha(moon_longitude, birth_datetime)
        
        timeline = vd.export_full_timeline(num_cycles=1, include_levels=3)
        
        # Should still generate valid timeline
        assert len(timeline) == 9
        assert timeline[0]['planet'] in DASHA_SEQUENCE
        
        # Check all dates are valid
        for maha in timeline:
            start = datetime.fromisoformat(maha['start_date'])
            end = datetime.fromisoformat(maha['end_date'])
            assert end > start
    
    def test_timeline_performance(self, sample_vimshottari):
        """Test that timeline generation completes in reasonable time."""
        import time
        
        start_time = time.time()
        timeline = sample_vimshottari.export_full_timeline(num_cycles=1, include_levels=3)
        end_time = time.time()
        
        elapsed = end_time - start_time
        
        # Should complete in under 1 second (generous limit for CI environments)
        assert elapsed < 1.0, f"Timeline generation took {elapsed:.2f}s (too slow)"
        
        # Verify completeness
        assert len(timeline) == 9
        total_periods = sum(
            len(maha.get('antardashas', [])) * len(maha['antardashas'][0].get('pratyantar_dashas', []))
            for maha in timeline if 'antardashas' in maha
        )
        assert total_periods == 729  # 9³
    
    def test_timeline_json_serializable(self, sample_vimshottari):
        """Test that timeline output is JSON-serializable."""
        import json
        
        timeline = sample_vimshottari.export_full_timeline(num_cycles=1, include_levels=3)
        
        # Should be able to serialize to JSON without errors
        try:
            json_str = json.dumps(timeline, indent=2)
            assert len(json_str) > 0
            
            # And deserialize back
            deserialized = json.loads(json_str)
            assert len(deserialized) == len(timeline)
        except TypeError as e:
            pytest.fail(f"Timeline is not JSON-serializable: {e}")


class TestVimshottariDateCalculations:
    """Test date and duration calculations."""
    
    def test_leap_year_handling(self):
        """Test that leap years are handled correctly."""
        # Birth on leap day
        birth_datetime = datetime(2000, 2, 29, 12, 0, 0)
        moon_longitude = 45.0
        vd = VimshottariDasha(moon_longitude, birth_datetime)
        
        timeline = vd.export_full_timeline(num_cycles=1, include_levels=1)
        
        # Should generate without errors
        assert len(timeline) == 9
        
        # Dates should be valid
        for maha in timeline:
            start = datetime.fromisoformat(maha['start_date'])
            end = datetime.fromisoformat(maha['end_date'])
            assert end > start
    
    def test_century_boundary(self):
        """Test timeline crossing century boundary."""
        birth_datetime = datetime(1999, 12, 31, 23, 59, 59)
        moon_longitude = 100.0
        vd = VimshottariDasha(moon_longitude, birth_datetime)
        
        timeline = vd.export_full_timeline(num_cycles=1, include_levels=1)
        
        # Should cross into 2000s smoothly
        assert len(timeline) == 9
        
        # Last mahadasha should be well into 22nd century
        last_end = datetime.fromisoformat(timeline[-1]['end_date'])
        assert last_end.year > 2100


class TestVimshottariIntegration:
    """Integration tests with real-world scenarios."""
    
    def test_marriage_prediction_scenario(self):
        """
        Test timeline export for marriage prediction use case.
        Birth: Jan 25, 2005, 20:58, Webster, TX (reference chart).
        """
        birth_datetime = datetime(2005, 1, 25, 20, 58, 0)
        # Approximate Moon longitude for this date (would come from ephemeris in real use)
        moon_longitude = 175.5  # Example value
        
        vd = VimshottariDasha(moon_longitude, birth_datetime)
        
        # Export full 120-year timeline for marriage predictions
        timeline = vd.export_full_timeline(num_cycles=1, include_levels=3)
        
        assert len(timeline) == 9
        
        # Check that we can find current dasha for a specific date
        check_date = datetime(2025, 1, 1)
        current = vd.get_current_dasha(check_date)
        
        assert 'mahadasha' in current
        assert 'antardasha' in current
        assert 'pratyantardasha' in current
    
    def test_export_vs_current_dasha_consistency(self):
        """Test that export_full_timeline is consistent with get_current_dasha."""
        birth_datetime = datetime(2010, 3, 15, 14, 30, 0)
        moon_longitude = 200.0
        vd = VimshottariDasha(moon_longitude, birth_datetime)
        
        timeline = vd.export_full_timeline(num_cycles=1, include_levels=3)
        
        # Check multiple dates
        test_dates = [
            datetime(2010, 6, 1),
            datetime(2015, 1, 1),
            datetime(2020, 12, 31),
            datetime(2025, 7, 15),
        ]
        
        for test_date in test_dates:
            current = vd.get_current_dasha(test_date)
            
            if 'error' in current:
                continue  # Outside range
            
            # Find matching period in timeline
            found = False
            for maha in timeline:
                maha_start = datetime.fromisoformat(maha['start_date'])
                maha_end = datetime.fromisoformat(maha['end_date'])
                
                if maha_start <= test_date < maha_end:
                    assert maha['planet'] == current['mahadasha']['planet']
                    found = True
                    break
            
            if not found and 'error' not in current:
                pytest.fail(f"Could not find matching mahadasha for {test_date}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
