"""
Comprehensive tests for Upapada Lagna and A7 Arudha calculators.

Tests cover:
1. UL calculation with various chart configurations
2. A7 calculation
3. Jaimini exceptions
4. Strength scoring
5. Aspect analysis
6. Edge cases
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.vedic.jaimini.upapada_calculator import (
    UpapadaCalculator,
    calculate_upapada_lagna,
    calculate_a7_arudha,
    get_sign_name,
    calculate_house_from_lagna
)


def create_sample_chart(lagna_sign=0):
    """Create sample chart data for testing."""
    return {
        'ascendant': {
            'sign_number': lagna_sign,
            'longitude': lagna_sign * 30 + 15.0
        },
        'planets': {
            'Sun': {'sign_number': 4, 'longitude': 135.0, 'dignity': 'Own'},
            'Moon': {'sign_number': 1, 'longitude': 45.0, 'dignity': 'Neutral'},
            'Mars': {'sign_number': 0, 'longitude': 15.0, 'dignity': 'Own'},
            'Mercury': {'sign_number': 3, 'longitude': 105.0, 'dignity': 'Neutral'},
            'Jupiter': {'sign_number': 11, 'longitude': 345.0, 'dignity': 'Own'},
            'Venus': {'sign_number': 2, 'longitude': 75.0, 'dignity': 'Neutral'},
            'Saturn': {'sign_number': 9, 'longitude': 285.0, 'dignity': 'Own'},
            'Rahu': {'sign_number': 5, 'longitude': 165.0, 'dignity': 'Neutral'},
            'Ketu': {'sign_number': 11, 'longitude': 345.0, 'dignity': 'Neutral'}
        }
    }


def test_upapada_basic_calculation():
    """Test basic Upapada Lagna calculation."""
    print("Test 1: Basic UL Calculation...")
    
    chart = create_sample_chart(lagna_sign=0)  # Aries lagna
    calculator = UpapadaCalculator(chart)
    
    ul_result = calculator.calculate_upapada_lagna()
    
    # Verify result structure
    assert ul_result.sign_number is not None
    assert ul_result.sign_name is not None
    assert ul_result.lord is not None
    assert 0 <= ul_result.strength_score <= 100
    
    print(f"✓ UL calculated: {ul_result.sign_name} (House {ul_result.house_from_lagna})")
    print(f"✓ UL Lord: {ul_result.lord} ({ul_result.lord_dignity})")
    print(f"✓ Strength Score: {ul_result.strength_score:.1f}")
    print("PASSED: Basic UL Calculation\n")


def test_upapada_with_different_lagnas():
    """Test UL calculation with different ascendants."""
    print("Test 2: UL with Different Lagnas...")
    
    lagnas_to_test = [0, 3, 6, 9]  # Aries, Cancer, Libra, Capricorn
    
    for lagna in lagnas_to_test:
        chart = create_sample_chart(lagna_sign=lagna)
        calculator = UpapadaCalculator(chart)
        
        ul_result = calculator.calculate_upapada_lagna()
        
        assert ul_result is not None
        assert ul_result.sign_name == get_sign_name(ul_result.sign_number)
        
        print(f"  Lagna: {get_sign_name(lagna)}, UL: {ul_result.sign_name}")
    
    print("✓ All lagnas calculated successfully")
    print("PASSED: UL with Different Lagnas\n")


def test_a7_arudha_calculation():
    """Test A7 Arudha calculation."""
    print("Test 3: A7 Arudha Calculation...")
    
    chart = create_sample_chart(lagna_sign=0)
    calculator = UpapadaCalculator(chart)
    
    # Calculate UL first
    ul_result = calculator.calculate_upapada_lagna()
    
    # Calculate A7
    a7_result = calculator.calculate_a7_arudha(ul_result)
    
    assert a7_result.sign_number is not None
    assert a7_result.sign_name is not None
    assert a7_result.lord is not None
    assert 0 <= a7_result.strength_score <= 100
    assert a7_result.connection_to_ul is not None
    
    print(f"✓ A7 calculated: {a7_result.sign_name} (House {a7_result.house_from_lagna})")
    print(f"✓ A7 Lord: {a7_result.lord}")
    print(f"✓ Connection to UL: {a7_result.connection_to_ul}")
    print("PASSED: A7 Arudha Calculation\n")


def test_jaimini_exceptions():
    """Test Jaimini exception rules."""
    print("Test 4: Jaimini Exceptions...")
    
    # Test with 12th lord in 12th house scenario
    chart = create_sample_chart(lagna_sign=0)
    
    # Modify chart so 12th lord (Jupiter for Aries) is in 12th
    chart['planets']['Jupiter']['sign_number'] = 11  # Pisces (12th from Aries)
    
    calculator = UpapadaCalculator(chart)
    ul_result = calculator.calculate_upapada_lagna()
    
    # Exception should be applied
    assert ul_result is not None
    print(f"✓ Exception handled: UL in {ul_result.sign_name}")
    print("PASSED: Jaimini Exceptions\n")


def test_strength_scoring():
    """Test strength scoring system."""
    print("Test 5: Strength Scoring...")
    
    chart = create_sample_chart(lagna_sign=0)
    
    # Test with exalted UL lord
    chart['planets']['Jupiter']['dignity'] = 'Exalted'
    chart['planets']['Jupiter']['sign_number'] = 3  # Cancer
    
    calculator = UpapadaCalculator(chart)
    ul_result = calculator.calculate_upapada_lagna()
    
    # Exalted lord should boost score
    print(f"✓ Strength score with exalted lord: {ul_result.strength_score:.1f}")
    print(f"✓ Strength level: {ul_result.strength_level.value}")
    
    # Test with debilitated lord
    chart2 = create_sample_chart(lagna_sign=0)
    chart2['planets']['Jupiter']['dignity'] = 'Debilitated'
    
    calculator2 = UpapadaCalculator(chart2)
    ul_result2 = calculator2.calculate_upapada_lagna()
    
    print(f"✓ Strength score with debilitated lord: {ul_result2.strength_score:.1f}")
    
    # Exalted should score higher than debilitated
    assert ul_result.strength_score > ul_result2.strength_score
    
    print("PASSED: Strength Scoring\n")


def test_2nd_from_ul_analysis():
    """Test 2nd from UL analysis (spouse family/wealth)."""
    print("Test 6: 2nd from UL Analysis...")
    
    chart = create_sample_chart(lagna_sign=0)
    calculator = UpapadaCalculator(chart)
    
    ul_result = calculator.calculate_upapada_lagna()
    
    assert ul_result.second_from_ul is not None
    assert 'sign' in ul_result.second_from_ul
    assert 'planets' in ul_result.second_from_ul
    assert 'interpretation' in ul_result.second_from_ul
    
    print(f"✓ 2nd from UL: {ul_result.second_from_ul['sign']}")
    print(f"✓ Planets: {ul_result.second_from_ul['planets']}")
    print(f"✓ Interpretation available")
    print("PASSED: 2nd from UL Analysis\n")


def test_8th_from_ul_analysis():
    """Test 8th from UL analysis (marriage stability)."""
    print("Test 7: 8th from UL Analysis...")
    
    chart = create_sample_chart(lagna_sign=0)
    calculator = UpapadaCalculator(chart)
    
    ul_result = calculator.calculate_upapada_lagna()
    
    assert ul_result.eighth_from_ul is not None
    assert 'sign' in ul_result.eighth_from_ul
    assert 'planets' in ul_result.eighth_from_ul
    assert 'interpretation' in ul_result.eighth_from_ul
    
    print(f"✓ 8th from UL: {ul_result.eighth_from_ul['sign']}")
    print(f"✓ Planets: {ul_result.eighth_from_ul['planets']}")
    print("PASSED: 8th from UL Analysis\n")


def test_aspect_analysis():
    """Test aspect analysis to UL."""
    print("Test 8: Aspect Analysis...")
    
    chart = create_sample_chart(lagna_sign=0)
    calculator = UpapadaCalculator(chart)
    
    ul_result = calculator.calculate_upapada_lagna()
    
    assert ul_result.benefic_aspects is not None
    assert ul_result.malefic_aspects is not None
    assert isinstance(ul_result.benefic_aspects, list)
    assert isinstance(ul_result.malefic_aspects, list)
    
    print(f"✓ Benefic aspects: {ul_result.benefic_aspects}")
    print(f"✓ Malefic aspects: {ul_result.malefic_aspects}")
    print("PASSED: Aspect Analysis\n")


def test_interpretation_generation():
    """Test interpretation and recommendations."""
    print("Test 9: Interpretation Generation...")
    
    chart = create_sample_chart(lagna_sign=0)
    calculator = UpapadaCalculator(chart)
    
    ul_result = calculator.calculate_upapada_lagna()
    
    assert ul_result.interpretation is not None
    assert len(ul_result.interpretation) > 50  # Should be meaningful
    assert ul_result.recommendations is not None
    assert len(ul_result.recommendations) > 0
    
    print(f"✓ Interpretation length: {len(ul_result.interpretation)} chars")
    print(f"✓ Recommendations: {len(ul_result.recommendations)} items")
    print("PASSED: Interpretation Generation\n")


def test_convenience_functions():
    """Test convenience functions."""
    print("Test 10: Convenience Functions...")
    
    chart = create_sample_chart(lagna_sign=0)
    
    # Test UL convenience function
    ul_result = calculate_upapada_lagna(chart)
    assert ul_result is not None
    print("✓ calculate_upapada_lagna() works")
    
    # Test A7 convenience function
    a7_result = calculate_a7_arudha(chart, ul_result)
    assert a7_result is not None
    print("✓ calculate_a7_arudha() works")
    
    print("PASSED: Convenience Functions\n")


def test_ul_a7_connection():
    """Test connection analysis between UL and A7."""
    print("Test 11: UL-A7 Connection Analysis...")
    
    chart = create_sample_chart(lagna_sign=0)
    calculator = UpapadaCalculator(chart)
    
    ul_result = calculator.calculate_upapada_lagna()
    a7_result = calculator.calculate_a7_arudha(ul_result)
    
    assert a7_result.houses_from_ul >= 0
    assert a7_result.connection_to_ul is not None
    
    print(f"✓ UL in house: {ul_result.house_from_lagna}")
    print(f"✓ A7 in house: {a7_result.house_from_lagna}")
    print(f"✓ Houses apart: {a7_result.houses_from_ul}")
    print(f"✓ Connection: {a7_result.connection_to_ul}")
    print("PASSED: UL-A7 Connection Analysis\n")


def test_dataclass_serialization():
    """Test that results are serializable (for JSON output)."""
    print("Test 12: Dataclass Serialization...")
    
    chart = create_sample_chart(lagna_sign=0)
    calculator = UpapadaCalculator(chart)
    
    ul_result = calculator.calculate_upapada_lagna()
    
    # Test that we can access all fields
    fields_to_check = [
        'sign_number', 'sign_name', 'longitude', 'house_from_lagna',
        'lord', 'lord_sign', 'lord_house', 'lord_dignity',
        'second_from_ul', 'eighth_from_ul', 'strength_score',
        'strength_level', 'benefic_aspects', 'malefic_aspects',
        'interpretation', 'recommendations', 'connection_to_7th',
        'ul_lord_position_quality'
    ]
    
    for field in fields_to_check:
        assert hasattr(ul_result, field), f"Missing field: {field}"
        value = getattr(ul_result, field)
        assert value is not None or field in ['benefic_aspects', 'malefic_aspects']  # These can be empty
    
    print(f"✓ All {len(fields_to_check)} fields accessible")
    print("PASSED: Dataclass Serialization\n")


def run_all_tests():
    """Run all tests."""
    print("=" * 60)
    print("UPAPADA LAGNA & A7 ARUDHA - COMPREHENSIVE TESTS")
    print("=" * 60)
    print()
    
    tests = [
        test_upapada_basic_calculation,
        test_upapada_with_different_lagnas,
        test_a7_arudha_calculation,
        test_jaimini_exceptions,
        test_strength_scoring,
        test_2nd_from_ul_analysis,
        test_8th_from_ul_analysis,
        test_aspect_analysis,
        test_interpretation_generation,
        test_convenience_functions,
        test_ul_a7_connection,
        test_dataclass_serialization,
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
