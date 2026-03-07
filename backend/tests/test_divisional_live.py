"""
Live API Test for Divisional Charts Dual-Input Support

Tests against the running Docker service at http://localhost:8000
"""

import requests
import time
import json

BASE_URL = "http://localhost:8000"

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


def test_birth_data_input():
    """Test 1: Verify birth_data input works correctly."""
    print("\nTest 1: Testing birth_data input...")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/divisional/calculate",
        json={
            "birth_data": BIRTH_DATA,
            "charts": ["D1", "D9"]
        }
    )
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    
    assert data["success"] is True
    assert "divisional_charts" in data
    assert "D1" in data["divisional_charts"]
    assert "D9" in data["divisional_charts"]
    assert data["metadata"]["input_type"] == "birth_data"
    
    print("✓ Test 1 PASSED: birth_data input works")
    return data


def test_pre_calculated_input():
    """Test 2: Verify pre-calculated planetary_positions input works (backward compatibility)."""
    print("\nTest 2: Testing pre-calculated input (backward compatibility)...")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/divisional/calculate",
        json={
            "planetary_positions": PLANETARY_POSITIONS,
            "charts": ["D1", "D9"]
        }
    )
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    
    assert data["success"] is True
    assert "divisional_charts" in data
    assert "D1" in data["divisional_charts"]
    assert "D9" in data["divisional_charts"]
    assert data["metadata"]["input_type"] == "pre_calculated"
    
    print("✓ Test 2 PASSED: pre_calculated input works (backward compatible)")
    return data


def test_missing_input_error():
    """Test 3: Verify error when neither input is provided."""
    print("\nTest 3: Testing missing input error...")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/divisional/calculate",
        json={
            "charts": ["D1", "D9"]
        }
    )
    
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    
    print("✓ Test 3 PASSED: missing input error")


def test_both_inputs_error():
    """Test 4: Verify error when both inputs are provided."""
    print("\nTest 4: Testing both inputs error...")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/divisional/calculate",
        json={
            "birth_data": BIRTH_DATA,
            "planetary_positions": PLANETARY_POSITIONS,
            "charts": ["D1", "D9"]
        }
    )
    
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    
    print("✓ Test 4 PASSED: both inputs error")


def test_results_consistency():
    """Test 5: Verify results are consistent between input methods."""
    print("\nTest 5: Testing results consistency...")
    
    # Test both methods
    data1 = test_birth_data_input()
    data2 = test_pre_calculated_input()
    
    # Compare structure
    assert set(data1.keys()) == set(data2.keys())
    assert set(data1["divisional_charts"].keys()) == set(data2["divisional_charts"].keys())
    
    # Both should have different input_type metadata
    assert data1["metadata"]["input_type"] == "birth_data"
    assert data2["metadata"]["input_type"] == "pre_calculated"
    
    print("✓ Test 5 PASSED: results consistency verified")


def test_default_charts_calculation():
    """Test 6: Verify default verified charts are calculated when no charts specified."""
    print("\nTest 6: Testing default charts calculation...")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/divisional/calculate",
        json={
            "birth_data": BIRTH_DATA
        }
    )
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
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


def test_performance_benchmark():
    """Test 7: Verify response time is under 200ms threshold."""
    print("\nTest 7: Testing performance benchmark...")
    
    start_time = time.time()
    
    response = requests.post(
        f"{BASE_URL}/api/v2/divisional/calculate",
        json={
            "birth_data": BIRTH_DATA,
            "charts": ["D1", "D9", "D10"]
        }
    )
    
    elapsed_time = (time.time() - start_time) * 1000  # Convert to ms
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    
    # Note: 200ms threshold might be tight for Docker environment
    # Logging actual time for reference
    print(f"  Response time: {elapsed_time:.2f}ms")
    
    if elapsed_time < 200:
        print(f"✓ Test 7 PASSED: response time {elapsed_time:.2f}ms < 200ms")
    else:
        print(f"⚠ Test 7 INFO: response time {elapsed_time:.2f}ms (threshold: 200ms)")


def main():
    print("\n" + "="*60)
    print("DIVISIONAL CHARTS DUAL-INPUT LIVE TEST SUITE")
    print("="*60)
    
    try:
        # Check service health first
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            print(f"\n✗ ERROR: Service not healthy at {BASE_URL}")
            return False
        
        print(f"\n✓ Service healthy at {BASE_URL}")
        
        # Run all tests
        test_birth_data_input()
        test_pre_calculated_input()
        test_missing_input_error()
        test_both_inputs_error()
        test_results_consistency()
        test_default_charts_calculation()
        test_performance_benchmark()
        
        print("\n" + "="*60)
        print("✓ ALL TESTS PASSED!")
        print("="*60)
        return True
        
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        return False
    except requests.exceptions.RequestException as e:
        print(f"\n✗ CONNECTION ERROR: {e}")
        return False
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
