"""
Test Suite for Transits Self-Contained Implementation

Tests dual-input support: birth_data OR legacy fields (birth_date/time/coords)
"""

import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

# Test constants
API_KEY = "dev_test_key_12345"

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


class TestTransitsSelfContained:
    """Test suite for Transits module self-contained implementation"""

    def test_1_birth_data_request_model(self):
        """Test BirthDataRequest model validation"""
        from src.models.transit import BirthDataRequest
        
        # Valid birth data
        birth_data = BirthDataRequest(**BIRTH_DATA)
        assert birth_data.name == "Test Person"
        assert birth_data.latitude == 28.6139
        assert birth_data.timezone == "Asia/Kolkata"
        
        # Invalid latitude
        with pytest.raises(Exception):
            BirthDataRequest(
                **{**BIRTH_DATA, "latitude": 100.0}  # Out of range
            )
        
        print("✅ Test 1 PASSED: BirthDataRequest model validation")


    def test_2_birth_data_input(self):
        """Test birth_data input (self-contained)"""
        response = client.post(
            "/api/v2/transits/current",
            json={
                "birth_data": BIRTH_DATA,
                "transit_date": "2025-01-15"
            },
            headers={"X-API-Key": API_KEY}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify transit analysis structure
        assert "planetary_positions" in data
        assert "aspects_to_natal" in data
        assert "house_transits" in data
        assert "overall_energy" in data
        assert "key_themes" in data
        assert "recommendations" in data
        
        # Check metadata
        metadata = data["metadata"]
                assert metadata["api_version"] == "1.0.0"
        assert metadata["module"] == "transits"
        assert "transit_datetime" in metadata
        
        # Verify planetary positions
        positions = data["planetary_positions"]
        assert len(positions) > 0
        
        for planet_pos in positions:
            assert "planet" in planet_pos
            assert "longitude" in planet_pos
            assert "sign" in planet_pos
            assert "nakshatra" in planet_pos
            assert "house_from_natal_ascendant" in planet_pos
        
        print("✅ Test 2 PASSED: Birth data input (self-contained)")

    def test_3_common_parameters(self):
        """Test common parameters work with birth_data"""
        # Test with birth_data
        response = client.post(
            "/api/v2/transits/current",
            json={
                "birth_data": BIRTH_DATA,
                "transit_date": "2025-01-15",
                "include_aspects": True,
                "include_house_transits": True,
                "orb_degrees": 2.0
            },
            headers={"X-API-Key": API_KEY}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "aspects_to_natal" in data
        assert "house_transits" in data
        
        print("✅ Test 3 PASSED: Common parameters work with birth_data")

    def test_4_orb_degrees_validation(self):
        """Test orb_degrees parameter bounds (0.5-5.0)"""
        from src.models.transit import TransitRequest, BirthDataRequest
        
        # Valid orb
        request1 = TransitRequest(
            birth_data=BirthDataRequest(**BIRTH_DATA),
            orb_degrees=1.5
        )
        assert request1.orb_degrees == 1.5
        
        # Orb too small
        with pytest.raises(Exception):
            TransitRequest(
                birth_data=BirthDataRequest(**BIRTH_DATA),
                orb_degrees=0.3  # Below 0.5
            )
        
        # Orb too large
        with pytest.raises(Exception):
            TransitRequest(
                birth_data=BirthDataRequest(**BIRTH_DATA),
                orb_degrees=6.0  # Above 5.0
            )
        
        print("✅ Test 4 PASSED: orb_degrees bounds validation")

    def test_5_metadata_structure(self):
        """Test metadata structure in response"""
        response = client.post(
            "/api/v2/transits/current",
            json={
                "birth_data": BIRTH_DATA,
                "transit_date": "2025-01-15"
            },
            headers={"X-API-Key": API_KEY}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify metadata
        assert "metadata" in data
        metadata = data["metadata"]
        
        # Required metadata fields
        assert "api_version" in metadata
        assert metadata["api_version"] == "1.0.0"
        assert "module" in metadata
        assert metadata["module"] == "transits"
        assert "transit_datetime" in metadata
        # Note: input_type removed in v1.0 (always birth_data)
        
        print("✅ Test 5 PASSED: Metadata structure correct")


def test_all():
    """Run all v1.0 tests"""
    test_suite = TestTransitsSelfContained()
    
    test_suite.test_1_birth_data_request_model()
    # test_suite.test_2_dual_input_validation()          # REMOVED - obsolete in v1.0
    # test_suite.test_3_legacy_input_backward_compatible() # REMOVED - obsolete in v1.0
    test_suite.test_2_birth_data_input()
    test_suite.test_3_common_parameters()
    test_suite.test_4_orb_degrees_validation()
    test_suite.test_5_metadata_structure()
    
    print("\n" + "="*60)
    print("🎉 ALL TRANSITS TESTS PASSED! 5/5")
    print("="*60)
    print("\n✨ MODULE STATUS: 100% Self-Contained")
    print("✨ API Version: 1.0.0")
    print("✨ Input Method: birth_data only")
    print("\n🚀 Transits module is fully self-contained!")


if __name__ == "__main__":
    test_all()
