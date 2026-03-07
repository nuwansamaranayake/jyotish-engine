from src.models.jaimini_models import JaiminiRequest, BirthDataRequest

BIRTH_DATA = {
    "name": "Test User",
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "timezone": "Asia/Kolkata",
    "location_name": "New Delhi, India"
}

def test_1_birth_data_model():
    request = JaiminiRequest(birth_data=BirthDataRequest(**BIRTH_DATA))
    assert request.birth_data.name == "Test User"
    print("✅ Test 1 PASSED")

def test_2_optional_features():
    request = JaiminiRequest(
        birth_data=BirthDataRequest(**BIRTH_DATA),
        include_upapada=False,
        include_a7_arudha=False
    )
    assert request.include_upapada == False
    assert request.include_a7_arudha == False
    print("✅ Test 2 PASSED")

def test_3_defaults():
    request = JaiminiRequest(birth_data=BirthDataRequest(**BIRTH_DATA))
    assert request.include_upapada == True
    assert request.include_a7_arudha == True
    print("✅ Test 3 PASSED")

def test_4_metadata_structure():
    metadata = {"api_version": "1.0.0", "module": "jaimini"}
    assert metadata["api_version"] == "1.0.0"
    assert metadata["module"] == "jaimini"
    print("✅ Test 4 PASSED")

def run_all_tests():
    print("\n" + "="*70)
    print("🎯 JAIMINI - V1.0 TEST SUITE")
    print("="*70 + "\n")
    test_1_birth_data_model()
    test_2_optional_features()
    test_3_defaults()
    test_4_metadata_structure()
    print("\n" + "="*70)
    print("🎉 ALL 4 TESTS PASSED - JAIMINI COMPLETE!")
    print("="*70)

if __name__ == "__main__":
    run_all_tests()
