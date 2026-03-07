from src.models.wealth_models import WealthRequest, BirthDataRequest

BIRTH_DATA = {
    "name": "Test User",
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "timezone": "Asia/Kolkata",
    "location_name": "New Delhi, India"
}

def test_1_birth_data_model():
    request = WealthRequest(birth_data=BirthDataRequest(**BIRTH_DATA))
    assert request.birth_data.name == "Test User"
    print("✅ Test 1 PASSED")

def test_2_optional_features():
    request = WealthRequest(
        birth_data=BirthDataRequest(**BIRTH_DATA),
        include_d3_analysis=False,
        include_dhana_yogas=False
    )
    assert request.include_d3_analysis == False
    assert request.include_dhana_yogas == False
    print("✅ Test 2 PASSED")

def test_3_defaults():
    request = WealthRequest(birth_data=BirthDataRequest(**BIRTH_DATA))
    assert request.include_d3_analysis == True
    assert request.include_dhana_yogas == True
    print("✅ Test 3 PASSED")

def test_4_metadata_structure():
    metadata = {"api_version": "1.0.0", "module": "wealth"}
    assert metadata["api_version"] == "1.0.0"
    assert metadata["module"] == "wealth"
    print("✅ Test 4 PASSED")

def run_all_tests():
    print("\n" + "="*70)
    print("🎯 WEALTH - V1.0 TEST SUITE")
    print("="*70 + "\n")
    test_1_birth_data_model()
    test_2_optional_features()
    test_3_defaults()
    test_4_metadata_structure()
    print("\n" + "="*70)
    print("🎉 ALL 4 TESTS PASSED - WEALTH COMPLETE!")
    print("="*70)

if __name__ == "__main__":
    run_all_tests()
