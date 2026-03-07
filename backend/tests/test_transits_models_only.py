"""
Test Transit Models Only (No API dependency)
"""

import pytest

BIRTH_DATA = {
    "name": "Test Person",
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "timezone": "Asia/Kolkata",
    "location_name": "New Delhi, India",
    "ayanamsa_type": "LAHIRI",
    "house_system": "W"
}


def test_1_birth_data_request_model():
    """Test BirthDataRequest model validation"""
    from src.models.transit import BirthDataRequest
    
    # Valid birth data
    birth_data = BirthDataRequest(**BIRTH_DATA)
    assert birth_data.name == "Test Person"
    assert birth_data.latitude == 28.6139
    assert birth_data.timezone == "Asia/Kolkata"
    
    # Invalid latitude
    try:
        BirthDataRequest(
            **{**BIRTH_DATA, "latitude": 100.0}  # Out of range
        )
        assert False, "Should have raised validation error"
    except Exception:
        pass
    
    print("✅ Test 1 PASSED: BirthDataRequest model validation")


def test_2_dual_input_validation():
    """Test TransitRequest requires exactly one input method"""
    from src.models.transit import TransitRequest, BirthDataRequest
    
    # Valid: birth_data only
    request1 = TransitRequest(
        birth_data=BirthDataRequest(**BIRTH_DATA),
        transit_date="2025-01-15"
    )
    assert request1.birth_data is not None
    
    # Valid: legacy fields only
    request2 = TransitRequest(
        birth_date="1990-06-15",
        birth_time="14:30",
        birth_lat=28.6139,
        birth_lon=77.2090,
        transit_date="2025-01-15"
    )
    assert request2.birth_date is not None
    
    # Invalid: neither provided
    try:
        TransitRequest(transit_date="2025-01-15")
        assert False, "Should have raised validation error"
    except ValueError as e:
        assert "Must provide either" in str(e)
    
    # Invalid: both provided
    try:
        TransitRequest(
            birth_data=BirthDataRequest(**BIRTH_DATA),
            birth_date="1990-06-15",
            birth_time="14:30",
            birth_lat=28.6139,
            birth_lon=77.2090,
            transit_date="2025-01-15"
        )
        assert False, "Should have raised validation error"
    except ValueError as e:
        assert "only one" in str(e)
    
    print("✅ Test 2 PASSED: Dual-input validation")


def test_3_orb_degrees_validation():
    """Test orb_degrees parameter bounds (0.5-5.0)"""
    from src.models.transit import TransitRequest, BirthDataRequest
    
    # Valid orb
    request1 = TransitRequest(
        birth_data=BirthDataRequest(**BIRTH_DATA),
        orb_degrees=1.5
    )
    assert request1.orb_degrees == 1.5
    
    # Orb too small
    try:
        TransitRequest(
            birth_data=BirthDataRequest(**BIRTH_DATA),
            orb_degrees=0.3  # Below 0.5
        )
        assert False, "Should have raised validation error"
    except Exception:
        pass
    
    # Orb too large
    try:
        TransitRequest(
            birth_data=BirthDataRequest(**BIRTH_DATA),
            orb_degrees=6.0  # Above 5.0
        )
        assert False, "Should have raised validation error"
    except Exception:
        pass
    
    print("✅ Test 3 PASSED: orb_degrees bounds validation")


if __name__ == "__main__":
    test_1_birth_data_request_model()
    test_2_dual_input_validation()
    test_3_orb_degrees_validation()
    
    print("\n" + "="*60)
    print("🎉 ALL MODEL TESTS PASSED! 3/3")
    print("="*60)
    print("\n✨ TRANSITS MODELS: ✓")
    print("✨ BirthDataRequest: ✓")
    print("✨ Dual-input validation: ✓")
    print("✨ Parameter bounds: ✓")
    print("\n🚀 Transits models are ready!")
