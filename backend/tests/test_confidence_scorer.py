#!/usr/bin/env python3
"""Test suite for marriage confidence scoring."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from vedic.marriage_prediction.confidence_scorer import (
    MarriageConfidenceScorer,
    ConfidenceLevel
)


def test_confidence_scorer_initialization():
    """Test confidence scorer initialization."""
    chart_data = {
        'kp': {},
        'charts': {'d1_lagna': {}, 'd9_navamsa': {}},
        'jaimini_special_points': {},
        'nadi': {}
    }
    
    scorer = MarriageConfidenceScorer(chart_data)
    assert scorer.chart_data == chart_data
    print("✓ Confidence scorer initialization successful")


def test_layer_scores_in_result():
    """Test that all layer scores are included in result."""
    chart_data = {
        'kp': {},
        'charts': {'d1_lagna': {}, 'd9_navamsa': {}},
        'jaimini_special_points': {},
        'nadi': {}
    }
    
    scorer = MarriageConfidenceScorer(chart_data)
    result = scorer.calculate_confidence()
    
    # Check all layer scores exist
    assert hasattr(result, 'kp_score')
    assert hasattr(result, 'd9_score')
    assert hasattr(result, 'jaimini_score')
    assert hasattr(result, 'nadi_score')
    assert hasattr(result, 'sahams_score')
    
    # Check score ranges
    assert 0 <= result.kp_score.score <= 40
    assert 0 <= result.d9_score.score <= 25
    assert -12 <= result.jaimini_score.score <= 12
    assert -10 <= result.nadi_score.score <= 10
    assert -5 <= result.sahams_score.score <= 10
    
    print("✓ All layer scores present and in valid ranges")


def test_full_confidence_calculation():
    """Test full confidence calculation with all layers."""
    chart_data = {
        'kp': {},
        'charts': {
            'd1_lagna': {},
            'd9_navamsa': {}
        },
        'jaimini_special_points': {},
        'nadi': {}
    }
    
    scorer = MarriageConfidenceScorer(chart_data)
    result = scorer.calculate_confidence()
    
    # Check result structure
    assert hasattr(result, 'total_confidence')
    assert hasattr(result, 'confidence_level')
    assert hasattr(result, 'verdict')
    assert hasattr(result, 'interpretation')
    assert hasattr(result, 'badges')
    assert hasattr(result, 'strengths')
    assert hasattr(result, 'challenges')
    assert hasattr(result, 'recommendations')
    
    # Check score ranges
    assert 0 <= result.total_confidence <= 100
    assert isinstance(result.confidence_level, ConfidenceLevel)
    assert isinstance(result.badges, list)
    
    print(f"✓ Full confidence calculation: {result.total_confidence}/100")
    print(f"  Level: {result.confidence_level.value}")
    print(f"  Verdict: {result.verdict}")


def test_confidence_level_categorization():
    """Test confidence level categorization."""
    chart_data = {
        'kp': {},
        'charts': {'d1_lagna': {}, 'd9_navamsa': {}},
        'jaimini_special_points': {},
        'nadi': {}
    }
    scorer = MarriageConfidenceScorer(chart_data)
    
    result = scorer.calculate_confidence()
    assert result.confidence_level in [
        ConfidenceLevel.VERY_HIGH,
        ConfidenceLevel.GOOD,
        ConfidenceLevel.MODERATE,
        ConfidenceLevel.CHALLENGING
    ]
    print(f"✓ Confidence level categorization: {result.confidence_level.value}")


def test_empty_chart_data():
    """Test handling of empty chart data."""
    chart_data = {}
    
    scorer = MarriageConfidenceScorer(chart_data)
    result = scorer.calculate_confidence()
    
    # Should still produce valid result with low scores
    assert result.total_confidence >= 0
    assert isinstance(result.confidence_level, ConfidenceLevel)
    assert len(result.recommendations) > 0  # Should recommend data improvement
    print("✓ Empty chart data handling successful")


def test_recommendation_generation():
    """Test recommendation generation based on scores."""
    chart_data = {
        'kp': {},
        'charts': {'d1_lagna': {}, 'd9_navamsa': {}},
        'jaimini_special_points': {},
        'nadi': {}
    }
    
    scorer = MarriageConfidenceScorer(chart_data)
    result = scorer.calculate_confidence()
    
    assert isinstance(result.recommendations, list)
    assert len(result.recommendations) > 0
    print(f"✓ Generated {len(result.recommendations)} recommendations")


def run_all_tests():
    """Run all test cases."""
    print("\n=== Marriage Confidence Scorer Tests ===\n")
    
    tests = [
        test_confidence_scorer_initialization,
        test_layer_scores_in_result,
        test_full_confidence_calculation,
        test_confidence_level_categorization,
        test_empty_chart_data,
        test_recommendation_generation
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
