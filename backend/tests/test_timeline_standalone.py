"""
Standalone test script for Vimshottari timeline export.
Can be run without pytest or other dependencies.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from datetime import datetime
from src.core.dashas import VimshottariDasha, VIMSHOTTARI_YEARS, DASHA_SEQUENCE


def test_basic_timeline_export():
    """Basic test for timeline export functionality."""
    print("Test 1: Basic Timeline Export...")
    
    moon_longitude = 125.5  # Magha nakshatra (Ketu)
    birth_datetime = datetime(2000, 1, 1, 12, 0, 0)
    vd = VimshottariDasha(moon_longitude, birth_datetime)
    
    timeline = vd.export_full_timeline(num_cycles=1, include_levels=3)
    
    assert len(timeline) == 9, f"Expected 9 mahadashas, got {len(timeline)}"
    assert timeline[0]['planet'] == 'Ketu', "First planet should be Ketu"
    assert 'antardashas' in timeline[0], "Should have antardashas"
    
    print(f"✓ Timeline has {len(timeline)} mahadashas")
    print(f"✓ First planet: {timeline[0]['planet']}")
    print(f"✓ First maha has {len(timeline[0]['antardashas'])} antardashas")
    
    # Check pratyantar
    first_antar = timeline[0]['antardashas'][0]
    assert 'pratyantar_dashas' in first_antar, "Should have pratyantar dashas"
    print(f"✓ First antar has {len(first_antar['pratyantar_dashas'])} pratyantar dashas")
    
    print("PASSED: Basic Timeline Export\n")


def test_120_year_duration():
    """Test that total duration equals 120 years (accounting for balance)."""
    print("Test 2: 120-Year Duration Check...")
    
    moon_longitude = 100.0
    birth_datetime = datetime(1990, 6, 15, 10, 30, 0)
    vd = VimshottariDasha(moon_longitude, birth_datetime)
    
    timeline = vd.export_full_timeline(num_cycles=1, include_levels=1)
    
    total_years = sum(maha['duration_years'] for maha in timeline)
    
    # For one cycle starting with balance, total will be less than 120
    # because first dasha is partial. Verify it's reasonable (> 110 years)
    assert total_years > 110 and total_years <= 120, f"Expected 110-120 years, got {total_years}"
    
    print(f"✓ Total duration: {total_years:.2f} years (includes balance period)")
    print("PASSED: 120-Year Duration Check\n")


def test_date_continuity():
    """Test that dates are continuous."""
    print("Test 3: Date Continuity Check...")
    
    moon_longitude = 200.0
    birth_datetime = datetime(2010, 3, 15, 14, 30, 0)
    vd = VimshottariDasha(moon_longitude, birth_datetime)
    
    timeline = vd.export_full_timeline(num_cycles=1, include_levels=2)
    
    # Check mahadasha continuity
    for i in range(len(timeline) - 1):
        current_end = datetime.fromisoformat(timeline[i]['end_date'])
        next_start = datetime.fromisoformat(timeline[i + 1]['start_date'])
        
        time_diff = abs((next_start - current_end).total_seconds())
        assert time_diff < 1, f"Gap of {time_diff}s between mahadashas"
    
    print("✓ All mahadashas are continuous")
    
    # Check antardasha continuity in first maha
    antardashas = timeline[0]['antardashas']
    for i in range(len(antardashas) - 1):
        current_end = datetime.fromisoformat(antardashas[i]['end_date'])
        next_start = datetime.fromisoformat(antardashas[i + 1]['start_date'])
        time_diff = abs((next_start - current_end).total_seconds())
        assert time_diff < 1, "Antardasha gap found"
    
    print("✓ All antardashas are continuous")
    print("PASSED: Date Continuity Check\n")


def test_planet_sequence():
    """Test that planet sequence follows Vimshottari order."""
    print("Test 4: Planet Sequence Check...")
    
    moon_longitude = 125.5  # Ketu
    birth_datetime = datetime(2000, 1, 1, 12, 0, 0)
    vd = VimshottariDasha(moon_longitude, birth_datetime)
    
    timeline = vd.export_full_timeline(num_cycles=1, include_levels=2)
    
    ketu_index = DASHA_SEQUENCE.index('Ketu')
    
    for i, maha in enumerate(timeline):
        expected_planet = DASHA_SEQUENCE[(ketu_index + i) % len(DASHA_SEQUENCE)]
        assert maha['planet'] == expected_planet, f"Expected {expected_planet}, got {maha['planet']}"
    
    print("✓ Mahadasha sequence correct")
    
    # Check antardasha sequence
    maha_planet_index = DASHA_SEQUENCE.index(timeline[0]['planet'])
    for j, antar in enumerate(timeline[0]['antardashas']):
        expected_antar = DASHA_SEQUENCE[(maha_planet_index + j) % len(DASHA_SEQUENCE)]
        assert antar['planet'] == expected_antar, f"Expected {expected_antar}, got {antar['planet']}"
    
    print("✓ Antardasha sequence correct")
    print("PASSED: Planet Sequence Check\n")


def test_hierarchy_counts():
    """Test that hierarchy has correct number of periods."""
    print("Test 5: Hierarchy Counts Check...")
    
    moon_longitude = 150.0
    birth_datetime = datetime(1995, 8, 20, 16, 45, 0)
    vd = VimshottariDasha(moon_longitude, birth_datetime)
    
    timeline = vd.export_full_timeline(num_cycles=1, include_levels=3)
    
    maha_count = len(timeline)
    antar_count = sum(len(maha.get('antardashas', [])) for maha in timeline)
    pratyantar_count = sum(
        len(antar.get('pratyantar_dashas', []))
        for maha in timeline
        for antar in maha.get('antardashas', [])
    )
    
    assert maha_count == 9, f"Expected 9 mahas, got {maha_count}"
    assert antar_count == 81, f"Expected 81 antars, got {antar_count}"
    assert pratyantar_count == 729, f"Expected 729 pratyantars, got {pratyantar_count}"
    
    print(f"✓ Mahadashas: {maha_count}")
    print(f"✓ Antardashas: {antar_count}")
    print(f"✓ Pratyantardashas: {pratyantar_count}")
    print("PASSED: Hierarchy Counts Check\n")


def test_invalid_levels():
    """Test that invalid levels raise errors."""
    print("Test 6: Invalid Levels Check...")
    
    moon_longitude = 100.0
    birth_datetime = datetime(2000, 1, 1, 12, 0, 0)
    vd = VimshottariDasha(moon_longitude, birth_datetime)
    
    try:
        vd.export_full_timeline(num_cycles=1, include_levels=0)
        assert False, "Should have raised ValueError for level 0"
    except ValueError as e:
        print(f"✓ Correctly rejected level 0: {e}")
    
    try:
        vd.export_full_timeline(num_cycles=1, include_levels=4)
        assert False, "Should have raised ValueError for level 4"
    except ValueError as e:
        print(f"✓ Correctly rejected level 4: {e}")
    
    print("PASSED: Invalid Levels Check\n")


def test_backward_compatibility():
    """Test that existing methods still work."""
    print("Test 7: Backward Compatibility Check...")
    
    moon_longitude = 175.0
    birth_datetime = datetime(2005, 1, 25, 20, 58, 0)
    vd = VimshottariDasha(moon_longitude, birth_datetime)
    
    # Test old methods
    mahadashas = vd.calculate_mahadashas(num_cycles=1)
    assert len(mahadashas) == 9, "calculate_mahadashas broken"
    print("✓ calculate_mahadashas() works")
    
    current = vd.get_current_dasha(datetime(2025, 1, 1))
    assert 'mahadasha' in current, "get_current_dasha broken"
    print("✓ get_current_dasha() works")
    
    tree = vd.get_complete_dasha_tree(num_mahadashas=3)
    assert len(tree) == 3, "get_complete_dasha_tree broken"
    print("✓ get_complete_dasha_tree() works")
    
    print("PASSED: Backward Compatibility Check\n")


def test_json_serializable():
    """Test that output is JSON serializable."""
    print("Test 8: JSON Serialization Check...")
    
    import json
    
    moon_longitude = 125.5
    birth_datetime = datetime(2000, 1, 1, 12, 0, 0)
    vd = VimshottariDasha(moon_longitude, birth_datetime)
    
    timeline = vd.export_full_timeline(num_cycles=1, include_levels=3)
    
    try:
        json_str = json.dumps(timeline, indent=2)
        assert len(json_str) > 1000, "JSON output too small"
        
        deserialized = json.loads(json_str)
        assert len(deserialized) == 9, "Deserialization failed"
        
        print(f"✓ Successfully serialized to JSON ({len(json_str)} bytes)")
        print("✓ Successfully deserialized from JSON")
        
    except TypeError as e:
        assert False, f"Not JSON serializable: {e}"
    
    print("PASSED: JSON Serialization Check\n")


def run_all_tests():
    """Run all tests."""
    print("=" * 60)
    print("VIMSHOTTARI TIMELINE EXPORT - COMPREHENSIVE TESTS")
    print("=" * 60)
    print()
    
    tests = [
        test_basic_timeline_export,
        test_120_year_duration,
        test_date_continuity,
        test_planet_sequence,
        test_hierarchy_counts,
        test_invalid_levels,
        test_backward_compatibility,
        test_json_serializable,
    ]
    
    passed = 0
    failed = 0
    
    for test_func in tests:
        try:
            test_func()
            passed += 1
        except AssertionError as e:
            print(f"✗ FAILED: {test_func.__name__}")
            print(f"  Error: {e}\n")
            failed += 1
        except Exception as e:
            print(f"✗ ERROR: {test_func.__name__}")
            print(f"  Exception: {e}\n")
            failed += 1
    
    print("=" * 60)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("=" * 60)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
