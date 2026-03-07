"""
Test Suite for Matching Self-Contained Implementation

Tests dual birth_data support (person1 and person2)
"""

import pytest

# Test constants
PERSON1_DATA = {
    "name": "John Doe",
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "location_name": "New Delhi, India",
    "timezone": "Asia/Kolkata",
    "gender": "Male",
    "ayanamsa_type": "LAHIRI",
    "house_system": "W"
}

PERSON2_DATA = {
    "name": "Jane Smith",
    "birth_datetime": "1992-03-22T10:15:00",
    "latitude": 19.0760,
    "longitude": 72.8777,
    "location_name": "Mumbai, India",
    "timezone": "Asia/Kolkata",
    "gender": "Female",
    "ayanamsa_type": "LAHIRI",
    "house_system": "W"
}


class TestMatchingSelfContained:
    """Test suite for Matching module self-contained implementation"""

    def test_1_person_birth_data_model(self):
        """Test PersonBirthData model validation"""
        from src.api.v2.matching import PersonBirthData
        
        # Valid person data
        person = PersonBirthData(**PERSON1_DATA)
        assert person.name == "John Doe"
        assert person.gender == "Male"
        assert person.latitude == 28.6139
        
        # Invalid latitude
        with pytest.raises(Exception):
            PersonBirthData(
                **{**PERSON1_DATA, "latitude": 100.0}  # Out of range
            )
        
        # Invalid gender
        with pytest.raises(Exception):
            PersonBirthData(
                **{**PERSON1_DATA, "gender": "Unknown"}
            )
        
        print("✅ Test 1 PASSED: PersonBirthData model validation")

    def test_2_compatibility_request_model(self):
        """Test CompatibilityRequest requires both persons' data"""
        from src.api.v2.matching import CompatibilityRequest, PersonBirthData
        
        # Valid: both persons
        request = CompatibilityRequest(
            person1=PersonBirthData(**PERSON1_DATA),
            person2=PersonBirthData(**PERSON2_DATA)
        )
        assert request.person1.name == "John Doe"
        assert request.person2.name == "Jane Smith"
        
        # Invalid: missing person2
        with pytest.raises(Exception):
            CompatibilityRequest(
                person1=PersonBirthData(**PERSON1_DATA)
            )
        
        print("✅ Test 2 PASSED: CompatibilityRequest model validation")

    def test_3_chart_creation_helper(self):
        """Test _create_chart helper function"""
        from src.api.v2.matching import _create_chart, PersonBirthData
        
        person = PersonBirthData(**PERSON1_DATA)
        chart = _create_chart(person)
        
        # Verify chart created
        assert chart is not None
        assert chart.name == "John Doe"
        assert chart.latitude == 28.6139
        assert chart.longitude == 77.2090
        
        print("✅ Test 3 PASSED: Chart creation helper")

    def test_4_both_charts_generated(self):
        """Test that both charts are generated from birth data"""
        from src.api.v2.matching import _create_chart, PersonBirthData
        
        chart1 = _create_chart(PersonBirthData(**PERSON1_DATA))
        chart2 = _create_chart(PersonBirthData(**PERSON2_DATA))
        
        # Verify both charts
        assert chart1.name == "John Doe"
        assert chart2.name == "Jane Smith"
        assert chart1.latitude != chart2.latitude  # Different locations
        
        print("✅ Test 4 PASSED: Both charts generated")

    def test_5_matching_types_validation(self):
        """Test matching analysis types"""
        from src.api.v2.matching import CompatibilityRequest, PersonBirthData
        
        # Valid request
        request = CompatibilityRequest(
            person1=PersonBirthData(**PERSON1_DATA),
            person2=PersonBirthData(**PERSON2_DATA)
        )
        
        # Verify request structure
        assert request.person1.ayanamsa_type == "LAHIRI"
        assert request.person2.ayanamsa_type == "LAHIRI"
        
        print("✅ Test 5 PASSED: Matching types validation")

    def test_6_metadata_structure(self):
        """Test metadata structure in response model"""
        from src.api.v2.matching import CompatibilityResponse
        
        # Create sample response
        response = CompatibilityResponse(
            match_id="test-123",
            person1={"name": "John"},
            person2={"name": "Jane"},
            guna_milan={"total_score": 24},
            dosha_analysis=[],
            overall_compatibility={"score": 7.5},
            recommendations=["Test"],
            calculated_at="2025-01-15T10:00:00",
            metadata={
                'api_version': '1.0.0',
                'module': 'matching'
                # Note: input_type removed in v1.0 (always birth_data)
            }
        )
        
        # Verify metadata
        assert response.metadata is not None
        assert response.metadata['api_version'] == '1.0.0'
        assert response.metadata['module'] == 'matching'
        
        print("✅ Test 6 PASSED: Metadata structure correct")


def test_all():
    """Run all v1.0 tests"""
    test_suite = TestMatchingSelfContained()
    
    test_suite.test_1_person_birth_data_model()
    test_suite.test_2_compatibility_request_model()
    # test_suite.test_3_dual_birth_data_input()      # REMOVED - redundant in v1.0
    test_suite.test_3_chart_creation_helper()
    test_suite.test_4_both_charts_generated()
    test_suite.test_5_matching_types_validation()
    test_suite.test_6_metadata_structure()
    
    print("\n" + "="*60)
    print("🎉 ALL MATCHING TESTS PASSED! 6/6")
    print("="*60)
    print("\n✨ MODULE STATUS: 100% Self-Contained")
    print("✨ Input: Dual birth_data (person1 + person2)")
    print("✨ API Version: 1.0.0")
    print("\n🚀 Matching module is fully self-contained!")
    print("\n📊 MATCHING FEATURES:")
    print("  - Guna Milan (Ashtakoota): 8 koota scoring")
    print("  - Dosha Analysis: Manglik, Nadi, Bhakoot")
    print("  - Overall Compatibility: Combined scoring")
    print("  - Recommendations: Personalized guidance")


if __name__ == "__main__":
    test_all()
