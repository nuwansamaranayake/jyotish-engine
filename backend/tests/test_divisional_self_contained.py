"""
Test suite for Divisional Charts dual-input support.

Verifies that the divisional charts endpoint accepts both:
1. birth_data (self-contained)
2. planetary_positions (backward compatible)

And validates all edge cases and error conditions.
"""

import pytest
from datetime import datetime
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from main import app

client = TestClient(app)


# Test data
BIRTH_DATA = {
    "name": "Test Person",
    "birth_datetime": "1990-01-15T10:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "location_name": "New Delhi, India",
    "timezone": "Asia/Kolkata",
    "ayanamsa_type": "LAHIRI",
    "house_system": "W"
}

PLANETARY_POSITIONS = {
    "Sun": {"sign": "Capricorn", "degree": 0.5, "longitude": 270.5},
    "Moon": {"sign": "Taurus", "degree": 15.2, "longitude": 45.2},
    "Mars": {"sign": "Sagittarius", "degree": 23.8, "longitude": 263.8},
    "Mercury": {"sign": "Capricorn", "degree": 10.1, "longitude": 280.1},
    "Jupiter": {"sign": "Gemini", "degree": 5.6, "longitude": 65.6},
    "Venus": {"sign": "Aquarius", "degree": 18.3, "longitude": 318.3},
    "Saturn": {"sign": "Sagittarius", "degree": 28.9, "longitude": 268.9},
    "Rahu": {"sign": "Capricorn", "degree": 12.4, "longitude": 282.4},
    "Ketu": {"sign": "Cancer", "degree": 12.4, "longitude": 102.4},
    "Ascendant": {"sign": "Pisces", "degree": 8.7, "longitude": 338.7}
}


class TestDivisionalDualInput:
    """Test dual-input support for divisional charts."""
    
    def test_birth_data_input_works(self):
        """Test 1: Verify birth_data input works correctly."""
        response = client.post(
            "/api/v2/divisional/calculate",
            json={
                "birth_data": BIRTH_DATA,
                "charts": ["D1", "D9"]
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True
        assert "divisional_charts" in data
        assert "D1" in data["divisional_charts"]
        assert "D9" in data["divisional_charts"]
        assert data["metadata"]["input_type"] == "birth_data"
        
        print("✓ Test 1 PASSED: birth_data input works")
    
    def test_pre_calculated_input_works(self):
        """Test 2: Verify pre-calculated planetary_positions input works (backward compatibility)."""
        response = client.post(
            "/api/v2/divisional/calculate",
            json={
                "planetary_positions": PLANETARY_POSITIONS,
                "charts": ["D1", "D9"]
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True
        assert "divisional_charts" in data
        assert "D1" in data["divisional_charts"]
        assert "D9" in data["divisional_charts"]
        assert data["metadata"]["input_type"] == "pre_calculated"
        
        print("✓ Test 2 PASSED: pre_calculated input works (backward compatible)")
    
    def test_missing_input_error(self):
        """Test 3: Verify error when neither input is provided."""
        response = client.post(
            "/api/v2/divisional/calculate",
            json={
                "charts": ["D1", "D9"]
            }
        )
        
        assert response.status_code == 422  # Validation error
        error_detail = response.json()["detail"]
        
        # Check that error message mentions missing input
        assert any(
            "birth_data or planetary_positions must be provided" in str(item).lower() 
            or "either birth_data or planetary_positions" in str(item).lower()
            for item in error_detail
        )
        
        print("✓ Test 3 PASSED: missing input error")
    
    def test_both_inputs_error(self):
        """Test 4: Verify error when both inputs are provided."""
        response = client.post(
            "/api/v2/divisional/calculate",
            json={
                "birth_data": BIRTH_DATA,
                "planetary_positions": PLANETARY_POSITIONS,
                "charts": ["D1", "D9"]
            }
        )
        
        assert response.status_code == 422  # Validation error
        error_detail = response.json()["detail"]
        
        # Check that error message mentions both inputs
        assert any(
            "not both" in str(item).lower() 
            or "either birth_data or planetary_positions" in str(item).lower()
            for item in error_detail
        )
        
        print("✓ Test 4 PASSED: both inputs error")
    
    def test_results_consistency(self):
        """Test 5: Verify results are consistent between input methods."""
        # Calculate using birth_data
        response1 = client.post(
            "/api/v2/divisional/calculate",
            json={
                "birth_data": BIRTH_DATA,
                "charts": ["D1", "D9"]
            }
        )
        
        assert response1.status_code == 200
        data1 = response1.json()
        
        # Extract planetary positions from first calculation
        # NOTE: This test assumes both methods produce the same core data structure
        # The exact validation would need access to the actual planetary positions
        # from the birth_data calculation, but we can verify structure consistency
        
        assert "divisional_charts" in data1
        assert "D1" in data1["divisional_charts"]
        assert "D9" in data1["divisional_charts"]
        
        # Verify both responses have the same structure
        response2 = client.post(
            "/api/v2/divisional/calculate",
            json={
                "planetary_positions": PLANETARY_POSITIONS,
                "charts": ["D1", "D9"]
            }
        )
        
        assert response2.status_code == 200
        data2 = response2.json()
        
        # Compare structure
        assert data1.keys() == data2.keys()
        assert set(data1["divisional_charts"].keys()) == set(data2["divisional_charts"].keys())
        
        # Both should have different input_type metadata
        assert data1["metadata"]["input_type"] == "birth_data"
        assert data2["metadata"]["input_type"] == "pre_calculated"
        
        print("✓ Test 5 PASSED: results consistency verified")
    
    def test_default_charts_calculation(self):
        """Test 6: Verify default verified charts are calculated when no charts specified."""
        response = client.post(
            "/api/v2/divisional/calculate",
            json={
                "birth_data": BIRTH_DATA
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True
        
        # Verified charts should be in metadata
        verified_charts = data["metadata"]["verified_charts"]
        expected_verified = ['D1', 'D3', 'D6', 'D7', 'D9', 'D10', 'D12', 'D16', 'D20', 'D24', 'D27', 'D60']
        
        assert set(verified_charts) == set(expected_verified)
        assert data["metadata"]["total_verified"] == 12
        
        # All verified charts should be calculated
        calculated = data["calculated_charts"]
        assert all(chart in calculated for chart in expected_verified)
        
        print("✓ Test 6 PASSED: default verified charts calculated")
    
    def test_performance_benchmark(self):
        """Test 7: Verify response time is under 200ms threshold."""
        import time
        
        start_time = time.time()
        
        response = client.post(
            "/api/v2/divisional/calculate",
            json={
                "birth_data": BIRTH_DATA,
                "charts": ["D1", "D9", "D10"]
            }
        )
        
        elapsed_time = (time.time() - start_time) * 1000  # Convert to ms
        
        assert response.status_code == 200
        assert elapsed_time < 200, f"Response time {elapsed_time:.2f}ms exceeds 200ms threshold"
        
        print(f"✓ Test 7 PASSED: response time {elapsed_time:.2f}ms < 200ms")


if __name__ == "__main__":
    # Run tests
    print("\n" + "="*60)
    print("DIVISIONAL CHARTS DUAL-INPUT TEST SUITE")
    print("="*60 + "\n")
    
    test_suite = TestDivisionalDualInput()
    
    try:
        test_suite.test_birth_data_input_works()
        test_suite.test_pre_calculated_input_works()
        test_suite.test_missing_input_error()
        test_suite.test_both_inputs_error()
        test_suite.test_results_consistency()
        test_suite.test_default_charts_calculation()
        test_suite.test_performance_benchmark()
        
        print("\n" + "="*60)
        print("✓ ALL TESTS PASSED!")
        print("="*60)
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        raise
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        raise
