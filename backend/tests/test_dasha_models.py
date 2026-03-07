"""
Test updated dasha models with full_timeline support.
Validates Pydantic model structure and backward compatibility.
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from datetime import datetime
from src.models.comprehensive_chart import (
    VimshottariDasha,
    YoginiDasha,
    CharaDasha,
    MahaDasha,
    AntarDasha,
    PratyandarDasha,
    CurrentVimshottariDasha
)


def test_vimshottari_model_with_full_timeline():
    """Test that VimshottariDasha model accepts full_timeline field."""
    print("Test 1: VimshottariDasha Model with full_timeline...")
    
    # Create sample data
    sample_maha = MahaDasha(
        planet="Venus",
        start_date="2025-01-01",
        end_date="2045-01-01",
        duration_years=20.0,
        is_balance=False,
        antardashas=[
            AntarDasha(
                planet="Venus",
                start_date="2025-01-01",
                end_date="2028-05-01",
                duration_years=3.33,
                duration_days=1216,
                pratyantar_dashas=[
                    PratyandarDasha(
                        planet="Venus",
                        start_date="2025-01-01",
                        end_date="2025-03-15",
                        duration_years=0.21,
                        duration_days=73
                    )
                ]
            )
        ]
    )
    
    sample_current = CurrentVimshottariDasha(
        mahadasha=sample_maha,
        as_of_date="2025-01-15"
    )
    
    # Test with full_timeline (new field)
    dasha_with_timeline = VimshottariDasha(
        moon_nakshatra=10,
        starting_dasha_lord="Ketu",
        balance_years=3.5,
        current=sample_current,
        mahadasha_timeline=[sample_maha],
        full_timeline=[sample_maha]  # NEW FIELD
    )
    
    assert dasha_with_timeline.full_timeline is not None
    assert len(dasha_with_timeline.full_timeline) == 1
    assert dasha_with_timeline.full_timeline[0].planet == "Venus"
    
    print("✓ full_timeline field accepted")
    print("✓ Model validation passed")
    print("PASSED: VimshottariDasha Model\n")


def test_backward_compatibility():
    """Test that model works without full_timeline (backward compatible)."""
    print("Test 2: Backward Compatibility...")
    
    sample_maha = MahaDasha(
        planet="Sun",
        start_date="2020-01-01",
        end_date="2026-01-01",
        duration_years=6.0,
        is_balance=False
    )
    
    sample_current = CurrentVimshottariDasha(
        mahadasha=sample_maha,
        as_of_date="2025-01-15"
    )
    
    # Test WITHOUT full_timeline (should still work)
    dasha_without_timeline = VimshottariDasha(
        moon_nakshatra=5,
        starting_dasha_lord="Mars",
        balance_years=4.2,
        current=sample_current,
        mahadasha_timeline=[sample_maha]
        # No full_timeline field - should default to None
    )
    
    assert dasha_without_timeline.full_timeline is None
    assert dasha_without_timeline.mahadasha_timeline is not None
    
    print("✓ Model works without full_timeline")
    print("✓ Backward compatibility maintained")
    print("PASSED: Backward Compatibility\n")


def test_yogini_model_with_timeline():
    """Test that YoginiDasha model has full_timeline support."""
    print("Test 3: YoginiDasha Model...")
    
    from src.models.comprehensive_chart import (
        YoginiMainPeriod,
        CurrentYoginiDasha
    )
    
    sample_period = YoginiMainPeriod(
        yogini="Mangala",
        planet="Moon",
        start_date="2025-01-01",
        end_date="2026-01-01",
        duration_years=1.0,
        is_balance=False
    )
    
    sample_current = CurrentYoginiDasha(
        main_dasha=sample_period,
        as_of_date="2025-06-01"
    )
    
    yogini_dasha = YoginiDasha(
        moon_nakshatra=15,
        starting_yogini="Mangala",
        starting_planet="Moon",
        balance_years=0.5,
        current=sample_current,
        timeline=[sample_period],
        full_timeline=[sample_period]  # NEW FIELD
    )
    
    assert yogini_dasha.full_timeline is not None
    assert len(yogini_dasha.full_timeline) == 1
    
    print("✓ YoginiDasha has full_timeline field")
    print("PASSED: YoginiDasha Model\n")


def test_chara_model_with_timeline():
    """Test that CharaDasha model has full_timeline support."""
    print("Test 4: CharaDasha Model...")
    
    from src.models.comprehensive_chart import (
        CharaMainDasha,
        CurrentCharaDasha
    )
    
    sample_period = CharaMainDasha(
        sign="Aries",
        sign_number=1,
        start_date="2025-01-01",
        end_date="2037-01-01",
        duration_years=12,
        cycle=1
    )
    
    sample_current = CurrentCharaDasha(
        main_dasha=sample_period,
        as_of_date="2025-06-01"
    )
    
    chara_dasha = CharaDasha(
        starting_sign="Aries",
        direction="Forward",
        current=sample_current,
        timeline=[sample_period],
        full_timeline=[sample_period]  # NEW FIELD
    )
    
    assert chara_dasha.full_timeline is not None
    assert len(chara_dasha.full_timeline) == 1
    
    print("✓ CharaDasha has full_timeline field")
    print("PASSED: CharaDasha Model\n")


def test_json_serialization():
    """Test that models serialize to JSON correctly."""
    print("Test 5: JSON Serialization...")
    
    import json
    
    sample_maha = MahaDasha(
        planet="Jupiter",
        start_date="2025-01-01",
        end_date="2041-01-01",
        duration_years=16.0,
        is_balance=False
    )
    
    sample_current = CurrentVimshottariDasha(
        mahadasha=sample_maha,
        as_of_date="2025-01-15"
    )
    
    dasha = VimshottariDasha(
        moon_nakshatra=12,
        starting_dasha_lord="Jupiter",
        balance_years=8.5,
        current=sample_current,
        mahadasha_timeline=[sample_maha],
        full_timeline=[sample_maha]
    )
    
    # Serialize to JSON
    json_str = dasha.model_dump_json(indent=2)
    assert len(json_str) > 100
    
    # Deserialize back
    data = json.loads(json_str)
    assert data['full_timeline'] is not None
    assert len(data['full_timeline']) == 1
    
    print("✓ Model serializes to JSON")
    print("✓ Model deserializes from JSON")
    print("PASSED: JSON Serialization\n")


def run_all_tests():
    """Run all model tests."""
    print("=" * 60)
    print("DASHA MODEL VALIDATION TESTS")
    print("=" * 60)
    print()
    
    tests = [
        test_vimshottari_model_with_full_timeline,
        test_backward_compatibility,
        test_yogini_model_with_timeline,
        test_chara_model_with_timeline,
        test_json_serialization,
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
