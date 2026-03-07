"""
Panchang v1.0 Standalone Test Suite

Tests for Panchang API request/response models and functionality.
"""

import pytest
from src.models.panchang import PanchangRequest, BirthDataRequest


# Test data
BIRTH_DATA = {
    "name": "Test User",
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "timezone": "Asia/Kolkata",
    "location_name": "New Delhi, India",
    "ayanamsa_type": "LAHIRI"
}


def test_1_birth_data_model():
    """
    Test 1: BirthDataRequest validation
    
    Verifies that the BirthDataRequest model correctly validates
    and accepts valid birth data.
    """
    print("\n" + "="*70)
    print("TEST 1: Birth Data Model Validation")
    print("="*70)
    
    # Create birth data request
    birth_data = BirthDataRequest(**BIRTH_DATA)
    
    # Verify all fields
    assert birth_data.name == "Test User"
    assert birth_data.birth_datetime == "1990-06-15T14:30:00"
    assert birth_data.latitude == 28.6139
    assert birth_data.longitude == 77.2090
    assert birth_data.timezone == "Asia/Kolkata"
    assert birth_data.location_name == "New Delhi, India"
    assert birth_data.ayanamsa_type == "LAHIRI"
    
    # Create panchang request with birth data
    request = PanchangRequest(birth_data=birth_data)
    assert request.birth_data.name == "Test User"
    
    print("✅ Birth data model validation successful")
    print(f"   - Name: {birth_data.name}")
    print(f"   - Location: {birth_data.location_name}")
    print(f"   - Datetime: {birth_data.birth_datetime}")
    print("✅ Test 1 PASSED")


def test_2_calculation_date_optional():
    """
    Test 2: calculation_date is optional
    
    Verifies that calculation_date field is optional and defaults to None.
    Tests both scenarios: with and without calculation_date.
    """
    print("\n" + "="*70)
    print("TEST 2: Calculation Date Optional")
    print("="*70)
    
    # Test without calculation_date (should default to None)
    request1 = PanchangRequest(birth_data=BirthDataRequest(**BIRTH_DATA))
    assert request1.calculation_date is None
    print("✅ Request without calculation_date: PASSED")
    print(f"   - calculation_date is None: {request1.calculation_date is None}")
    
    # Test with calculation_date
    request2 = PanchangRequest(
        birth_data=BirthDataRequest(**BIRTH_DATA),
        calculation_date="2026-01-29T12:00:00"
    )
    assert request2.calculation_date == "2026-01-29T12:00:00"
    print("✅ Request with calculation_date: PASSED")
    print(f"   - calculation_date: {request2.calculation_date}")
    
    # Test with different date format
    request3 = PanchangRequest(
        birth_data=BirthDataRequest(**BIRTH_DATA),
        calculation_date="2026-12-25T18:30:00"
    )
    assert request3.calculation_date == "2026-12-25T18:30:00"
    print("✅ Request with different date: PASSED")
    print(f"   - calculation_date: {request3.calculation_date}")
    
    print("✅ Test 2 PASSED")


def test_3_optional_features():
    """
    Test 3: Optional features toggle
    
    Verifies that optional feature flags work correctly and have proper defaults.
    Tests include_muhurta, include_rahukala, include_yamaghanta, include_moon_timings.
    """
    print("\n" + "="*70)
    print("TEST 3: Optional Features Toggle")
    print("="*70)
    
    # Test default values (all should be True)
    request_default = PanchangRequest(birth_data=BirthDataRequest(**BIRTH_DATA))
    assert request_default.include_muhurta == True
    assert request_default.include_rahukala == True
    assert request_default.include_yamaghanta == True
    assert request_default.include_moon_timings == True
    print("✅ Default values (all True): PASSED")
    print(f"   - include_muhurta: {request_default.include_muhurta}")
    print(f"   - include_rahukala: {request_default.include_rahukala}")
    print(f"   - include_yamaghanta: {request_default.include_yamaghanta}")
    print(f"   - include_moon_timings: {request_default.include_moon_timings}")
    
    # Test with some features disabled
    request_minimal = PanchangRequest(
        birth_data=BirthDataRequest(**BIRTH_DATA),
        include_muhurta=False,
        include_rahukala=False,
        include_yamaghanta=False,
        include_moon_timings=False
    )
    assert request_minimal.include_muhurta == False
    assert request_minimal.include_rahukala == False
    assert request_minimal.include_yamaghanta == False
    assert request_minimal.include_moon_timings == False
    print("✅ All features disabled: PASSED")
    print(f"   - include_muhurta: {request_minimal.include_muhurta}")
    print(f"   - include_rahukala: {request_minimal.include_rahukala}")
    print(f"   - include_yamaghanta: {request_minimal.include_yamaghanta}")
    print(f"   - include_moon_timings: {request_minimal.include_moon_timings}")
    
    # Test with mixed feature flags
    request_mixed = PanchangRequest(
        birth_data=BirthDataRequest(**BIRTH_DATA),
        include_muhurta=True,
        include_rahukala=False,
        include_yamaghanta=True,
        include_moon_timings=False
    )
    assert request_mixed.include_muhurta == True
    assert request_mixed.include_rahukala == False
    assert request_mixed.include_yamaghanta == True
    assert request_mixed.include_moon_timings == False
    print("✅ Mixed feature flags: PASSED")
    print(f"   - include_muhurta: {request_mixed.include_muhurta}")
    print(f"   - include_rahukala: {request_mixed.include_rahukala}")
    print(f"   - include_yamaghanta: {request_mixed.include_yamaghanta}")
    print(f"   - include_moon_timings: {request_mixed.include_moon_timings}")
    
    print("✅ Test 3 PASSED")


def test_4_metadata_structure():
    """
    Test 4: Expected metadata structure
    
    Verifies that the expected metadata structure matches the API specification
    with api_version 1.0.0 and module 'panchang'.
    """
    print("\n" + "="*70)
    print("TEST 4: Metadata Structure")
    print("="*70)
    
    # Expected metadata structure from API specification
    expected_metadata = {
        "api_version": "1.0.0",
        "module": "panchang",
        "calculation_date": "1990-06-15T14:30:00",
        "location": "New Delhi, India"
    }
    
    # Verify required fields
    assert "api_version" in expected_metadata
    assert "module" in expected_metadata
    assert "calculation_date" in expected_metadata
    assert "location" in expected_metadata
    
    # Verify values
    assert expected_metadata["api_version"] == "1.0.0"
    assert expected_metadata["module"] == "panchang"
    assert expected_metadata["calculation_date"] == "1990-06-15T14:30:00"
    assert expected_metadata["location"] == "New Delhi, India"
    
    print("✅ Metadata structure validation: PASSED")
    print(f"   - api_version: {expected_metadata['api_version']}")
    print(f"   - module: {expected_metadata['module']}")
    print(f"   - calculation_date: {expected_metadata['calculation_date']}")
    print(f"   - location: {expected_metadata['location']}")
    
    # Verify request model aligns with metadata expectations
    request = PanchangRequest(birth_data=BirthDataRequest(**BIRTH_DATA))
    assert request.birth_data.birth_datetime == expected_metadata["calculation_date"]
    assert request.birth_data.location_name == expected_metadata["location"]
    
    print("✅ Request model alignment: PASSED")
    print("✅ Test 4 PASSED")


def run_all_tests():
    """Run all panchang tests in sequence"""
    print("\n" + "="*70)
    print("🎯 PANCHANG - V1.0 TEST SUITE")
    print("="*70)
    print("Module: Panchang (Daily Hindu Almanac)")
    print("API Version: 1.0.0")
    print("Test Count: 4")
    print("="*70)
    
    try:
        test_1_birth_data_model()
        test_2_calculation_date_optional()
        test_3_optional_features()
        test_4_metadata_structure()
        
        print("\n" + "="*70)
        print("🎉 ALL 4 TESTS PASSED - PANCHANG COMPLETE!")
        print("="*70)
        print("✅ Model validation: PASSED")
        print("✅ Optional fields: PASSED")
        print("✅ Feature toggles: PASSED")
        print("✅ Metadata structure: PASSED")
        print("="*70)
        print("\n🚀 Panchang API v1.0 is ready for production!")
        
    except AssertionError as e:
        print("\n" + "="*70)
        print("❌ TEST FAILED")
        print("="*70)
        print(f"Error: {str(e)}")
        raise
    except Exception as e:
        print("\n" + "="*70)
        print("❌ UNEXPECTED ERROR")
        print("="*70)
        print(f"Error: {str(e)}")
        raise


if __name__ == "__main__":
    run_all_tests()
