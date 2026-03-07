#!/usr/bin/env python3
"""Test suite for Kuja Dosha (Manglik) analysis."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from vedic.marriage_prediction.kuja_dosha import (
    KujaDoshaCalculator,
    DoshaSeverity
)


def test_kuja_dosha_calculator_initialization():
    """Test calculator initialization."""
    chart_data = {
        'charts': {
            'd1_lagna': {'planets': []},
            'd9_navamsa': {'planets': []}
        }
    }
    
    calc = KujaDoshaCalculator(chart_data)
    assert calc.d1_chart is not None
    print("✓ Kuja Dosha calculator initialization successful")


def test_mars_in_dosha_house():
    """Test Mars in dosha-causing houses (2,4,7,8,12)."""
    chart_data = {
        'charts': {
            'd1_lagna': {
                'planets': [
                    {'name': 'Mars', 'house': 7, 'sign': 'Libra'}
                ]
            },
            'd9_navamsa': {'planets': []}
        }
    }
    
    calc = KujaDoshaCalculator(chart_data)
    result = calc.calculate_kuja_dosha()
    
    assert result.present == True
    assert result.mars_d1_house == 7
    assert result.severity in [DoshaSeverity.LOW, DoshaSeverity.MEDIUM, DoshaSeverity.HIGH]
    print(f"✓ Mars in house 7: Dosha present, severity {result.severity.value}")


def test_mars_not_in_dosha_house():
    """Test Mars not in dosha houses."""
    chart_data = {
        'charts': {
            'd1_lagna': {
                'planets': [
                    {'name': 'Mars', 'house': 3, 'sign': 'Aries'}
                ]
            },
            'd9_navamsa': {'planets': []}
        }
    }
    
    calc = KujaDoshaCalculator(chart_data)
    result = calc.calculate_kuja_dosha()
    
    assert result.present == False
    assert result.severity == DoshaSeverity.NONE
    print("✓ Mars in house 3: No dosha")


def test_d9_cancellation():
    """Test D9 Navamsa cancellation."""
    chart_data = {
        'charts': {
            'd1_lagna': {
                'planets': [
                    {'name': 'Mars', 'house': 8, 'sign': 'Scorpio'}
                ]
            },
            'd9_navamsa': {
                'planets': [
                    {'name': 'Mars', 'house': 1, 'sign': 'Aries', 'dignity': 'Own'}
                ]
            }
        }
    }
    
    calc = KujaDoshaCalculator(chart_data)
    result = calc.calculate_kuja_dosha()
    
    # D9 Mars in 1st house (not in dosha houses) should provide cancellation
    assert result.mars_d9_house == 1
    assert len(result.mitigations) > 0  # Should have mitigations
    print(f"✓ D9 cancellation check: {len(result.mitigations)} mitigations")


def test_mitigating_factors():
    """Test identification of mitigating factors."""
    chart_data = {
        'charts': {
            'd1_lagna': {
                'planets': [
                    {'name': 'Mars', 'house': 7, 'sign': 'Capricorn', 'dignity': 'Exalted'},
                    {'name': 'Jupiter', 'house': 7, 'sign': 'Capricorn'}
                ]
            },
            'd9_navamsa': {'planets': []}
        }
    }
    
    calc = KujaDoshaCalculator(chart_data)
    result = calc.calculate_kuja_dosha()
    
    assert isinstance(result.mitigations, list)
    assert len(result.mitigations) > 0
    print(f"✓ Mitigating factors identified: {len(result.mitigations)}")


def test_severity_calculation():
    """Test severity calculation logic."""
    # High severity: Mars in 8th
    chart_data_high = {
        'charts': {
            'd1_lagna': {
                'planets': [
                    {'name': 'Mars', 'house': 8, 'sign': 'Scorpio'}
                ]
            },
            'd9_navamsa': {'planets': []}
        }
    }
    
    calc_high = KujaDoshaCalculator(chart_data_high)
    result_high = calc_high.calculate_kuja_dosha()
    
    # Medium severity: Mars in 7th
    chart_data_medium = {
        'charts': {
            'd1_lagna': {
                'planets': [
                    {'name': 'Mars', 'house': 7, 'sign': 'Libra'}
                ]
            },
            'd9_navamsa': {'planets': []}
        }
    }
    
    calc_medium = KujaDoshaCalculator(chart_data_medium)
    result_medium = calc_medium.calculate_kuja_dosha()
    
    assert result_high.present == True
    assert result_medium.present == True
    print(f"✓ Severity calculation: 8th house={result_high.severity.value}, 7th house={result_medium.severity.value}")


def test_mars_in_house_2():
    """Test Mars in 2nd house."""
    chart_data = {
        'charts': {
            'd1_lagna': {
                'planets': [
                    {'name': 'Mars', 'house': 2, 'sign': 'Taurus'}
                ]
            },
            'd9_navamsa': {'planets': []}
        }
    }
    
    calc = KujaDoshaCalculator(chart_data)
    result = calc.calculate_kuja_dosha()
    
    assert result.present == True
    assert result.mars_d1_house == 2
    print("✓ Mars in 2nd house: Dosha present")


def test_recommendation_generation():
    """Test recommendation generation."""
    chart_data = {
        'charts': {
            'd1_lagna': {
                'planets': [
                    {'name': 'Mars', 'house': 12, 'sign': 'Pisces'}
                ]
            },
            'd9_navamsa': {'planets': []}
        }
    }
    
    calc = KujaDoshaCalculator(chart_data)
    result = calc.calculate_kuja_dosha()
    
    assert isinstance(result.recommendation, str)
    assert len(result.recommendation) > 0
    print(f"✓ Generated recommendation: {result.recommendation[:50]}...")


def test_mars_missing():
    """Test when Mars data is missing."""
    chart_data = {
        'charts': {
            'd1_lagna': {
                'planets': [
                    {'name': 'Venus', 'house': 1}
                ]
            },
            'd9_navamsa': {'planets': []}
        }
    }
    
    calc = KujaDoshaCalculator(chart_data)
    result = calc.calculate_kuja_dosha()
    
    # Should handle missing Mars gracefully
    assert result.present == False
    print("✓ Missing Mars data handled gracefully")


def test_note_generation():
    """Test note generation."""
    chart_data = {
        'charts': {
            'd1_lagna': {
                'planets': [
                    {'name': 'Mars', 'house': 4, 'sign': 'Cancer'}
                ]
            },
            'd9_navamsa': {'planets': []}
        }
    }
    
    calc = KujaDoshaCalculator(chart_data)
    result = calc.calculate_kuja_dosha()
    
    assert isinstance(result.note, str)
    assert len(result.note) > 0
    print(f"✓ Note generated: {len(result.note)} chars")


def run_all_tests():
    """Run all test cases."""
    print("\n=== Kuja Dosha Calculator Tests ===\n")
    
    tests = [
        test_kuja_dosha_calculator_initialization,
        test_mars_in_dosha_house,
        test_mars_not_in_dosha_house,
        test_d9_cancellation,
        test_mitigating_factors,
        test_severity_calculation,
        test_mars_in_house_2,
        test_recommendation_generation,
        test_mars_missing,
        test_note_generation
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"✗ {test.__name__} failed: {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test.__name__} error: {e}")
            failed += 1
    
    print(f"\n=== Results: {passed} passed, {failed} failed ===\n")
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
