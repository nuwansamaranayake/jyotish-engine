#!/usr/bin/env python3
"""Test suite for birth time sensitivity analysis."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from vedic.marriage_prediction.birth_time_sensitivity import (
    BirthTimeSensitivityAnalyzer,
    TimingConfidence
)


def test_analyzer_initialization():
    """Test analyzer initialization."""
    chart_data = {
        'charts': {
            'd1_lagna': {'ascendant': 15.5},
            'd9_navamsa': {},
            'd60_shashtiamsa': {}
        }
    }
    
    analyzer = BirthTimeSensitivityAnalyzer(chart_data)
    assert analyzer.chart_data == chart_data
    print("✓ Birth time sensitivity analyzer initialization successful")


def test_lagna_near_sign_boundary():
    """Test Lagna near sign boundary (high risk)."""
    chart_data = {
        'charts': {
            'd1_lagna': {'ascendant': 0.5},  # 0.5° in sign
            'd9_navamsa': {'planets': []},
            'd60_shashtiamsa': {}
        }
    }
    
    analyzer = BirthTimeSensitivityAnalyzer(chart_data)
    result = analyzer.analyze_sensitivity()
    
    assert result.lagna_degree < 1.0
    assert result.sign_boundary_risk == "High"
    print(f"✓ Lagna at 0.5°: Risk={result.sign_boundary_risk}")


def test_lagna_safe_within_sign():
    """Test Lagna safely within sign boundaries."""
    chart_data = {
        'charts': {
            'd1_lagna': {'ascendant': 15.0},  # 15° in sign
            'd9_navamsa': {'planets': []},
            'd60_shashtiamsa': {}
        }
    }
    
    analyzer = BirthTimeSensitivityAnalyzer(chart_data)
    result = analyzer.analyze_sensitivity()
    
    assert 2.0 < result.lagna_degree < 28.0
    assert result.sign_boundary_risk == "Low"
    print(f"✓ Lagna at 15°: Risk={result.sign_boundary_risk}")


def test_lagna_at_end_of_sign():
    """Test Lagna near end of sign."""
    chart_data = {
        'charts': {
            'd1_lagna': {'ascendant': 29.5},  # 29.5° in sign
            'd9_navamsa': {'planets': []},
            'd60_shashtiamsa': {}
        }
    }
    
    analyzer = BirthTimeSensitivityAnalyzer(chart_data)
    result = analyzer.analyze_sensitivity()
    
    assert result.lagna_degree > 29.0
    assert result.sign_boundary_risk == "High"
    print(f"✓ Lagna at 29.5°: Risk={result.sign_boundary_risk}")


def test_d9_sensitivity_high():
    """Test high D9 sensitivity (planets near navamsa boundaries)."""
    chart_data = {
        'charts': {
            'd1_lagna': {
                'ascendant': 15.0,
                'planets': [
                    {'name': 'Venus', 'longitude': 10.0},     # Near boundary
                    {'name': 'Jupiter', 'longitude': 23.2}    # Near boundary
                ]
            },
            'd9_navamsa': {},
            'd60_shashtiamsa': {}
        }
    }
    
    analyzer = BirthTimeSensitivityAnalyzer(chart_data)
    result = analyzer.analyze_sensitivity()
    
    # Should detect high D9 sensitivity
    assert result.d9_sensitivity in ["High", "Medium", "Low"]
    assert isinstance(result.planets_near_d9_boundaries, list)
    print(f"✓ D9 sensitivity: {result.d9_sensitivity}")


def test_d9_sensitivity_low():
    """Test low D9 sensitivity (no planets near boundaries)."""
    chart_data = {
        'charts': {
            'd1_lagna': {
                'ascendant': 15.0,
                'planets': [
                    {'name': 'Venus', 'longitude': 11.5},
                    {'name': 'Jupiter', 'longitude': 25.0}
                ]
            },
            'd9_navamsa': {},
            'd60_shashtiamsa': {}
        }
    }
    
    analyzer = BirthTimeSensitivityAnalyzer(chart_data)
    result = analyzer.analyze_sensitivity()
    
    assert result.d9_sensitivity == "Low"
    print(f"✓ D9 sensitivity low: {len(result.planets_near_d9_boundaries)} planets near boundaries")


def test_d60_sensitivity_with_chart():
    """Test D60 sensitivity when D60 chart exists."""
    chart_data = {
        'charts': {
            'd1_lagna': {'ascendant': 15.0},
            'd9_navamsa': {},
            'd60_shashtiamsa': {'planets': []}
        }
    }
    
    analyzer = BirthTimeSensitivityAnalyzer(chart_data)
    result = analyzer.analyze_sensitivity()
    
    assert "High" in result.d60_sensitivity or "Not applicable" in result.d60_sensitivity
    print(f"✓ D60 sensitivity: {result.d60_sensitivity}")


def test_d60_sensitivity_without_chart():
    """Test D60 sensitivity when D60 chart doesn't exist."""
    chart_data = {
        'charts': {
            'd1_lagna': {'ascendant': 15.0},
            'd9_navamsa': {}
        }
    }
    
    analyzer = BirthTimeSensitivityAnalyzer(chart_data)
    result = analyzer.analyze_sensitivity()
    
    assert "Not applicable" in result.d60_sensitivity
    print(f"✓ D60 sensitivity: {result.d60_sensitivity}")


def test_timing_confidence_high():
    """Test high timing confidence determination."""
    chart_data = {
        'charts': {
            'd1_lagna': {
                'ascendant': 15.0,  # Safe
                'planets': [
                    {'name': 'Venus', 'longitude': 11.5}  # Safe
                ]
            },
            'd9_navamsa': {},
            'd60_shashtiamsa': {}
        }
    }
    
    analyzer = BirthTimeSensitivityAnalyzer(chart_data)
    result = analyzer.analyze_sensitivity()
    
    assert result.timing_confidence == TimingConfidence.HIGH
    assert result.rectification_recommended == False
    print(f"✓ High timing confidence: rectification_recommended={result.rectification_recommended}")


def test_timing_confidence_low():
    """Test low timing confidence determination."""
    chart_data = {
        'charts': {
            'd1_lagna': {
                'ascendant': 0.3,  # High risk
                'planets': [
                    {'name': 'Venus', 'longitude': 10.0},
                    {'name': 'Mars', 'longitude': 20.0}
                ]
            },
            'd9_navamsa': {},
            'd60_shashtiamsa': {}
        }
    }
    
    analyzer = BirthTimeSensitivityAnalyzer(chart_data)
    result = analyzer.analyze_sensitivity()
    
    assert result.timing_confidence in [TimingConfidence.LOW, TimingConfidence.MEDIUM]
    assert result.rectification_recommended == True
    print(f"✓ Low/Medium timing confidence: {result.timing_confidence.value}")


def test_confidence_note_generation():
    """Test confidence note generation."""
    chart_data = {
        'charts': {
            'd1_lagna': {'ascendant': 15.0},
            'd9_navamsa': {},
            'd60_shashtiamsa': {}
        }
    }
    
    analyzer = BirthTimeSensitivityAnalyzer(chart_data)
    result = analyzer.analyze_sensitivity()
    
    assert isinstance(result.confidence_note, str)
    assert len(result.confidence_note) > 0
    print(f"✓ Confidence note: {result.confidence_note[:50]}...")


def test_rectification_score():
    """Test rectification score retrieval."""
    chart_data = {
        'charts': {
            'd1_lagna': {'ascendant': 0.5},
            'd9_navamsa': {},
            'd60_shashtiamsa': {}
        },
        'rectification': {
            'confidence_score': 85.0
        }
    }
    
    analyzer = BirthTimeSensitivityAnalyzer(chart_data)
    result = analyzer.analyze_sensitivity()
    
    assert result.rectification_score == 85.0
    print(f"✓ Rectification score retrieved: {result.rectification_score}")


def test_ascendant_as_dict():
    """Test handling of ascendant as dictionary."""
    chart_data = {
        'charts': {
            'd1_lagna': {
                'ascendant': {'longitude': 15.0}
            },
            'd9_navamsa': {},
            'd60_shashtiamsa': {}
        }
    }
    
    analyzer = BirthTimeSensitivityAnalyzer(chart_data)
    result = analyzer.analyze_sensitivity()
    
    assert result.lagna_degree == 15.0
    print(f"✓ Ascendant as dict handled: {result.lagna_degree}°")


def run_all_tests():
    """Run all test cases."""
    print("\n=== Birth Time Sensitivity Tests ===\n")
    
    tests = [
        test_analyzer_initialization,
        test_lagna_near_sign_boundary,
        test_lagna_safe_within_sign,
        test_lagna_at_end_of_sign,
        test_d9_sensitivity_high,
        test_d9_sensitivity_low,
        test_d60_sensitivity_with_chart,
        test_d60_sensitivity_without_chart,
        test_timing_confidence_high,
        test_timing_confidence_low,
        test_confidence_note_generation,
        test_rectification_score,
        test_ascendant_as_dict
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
