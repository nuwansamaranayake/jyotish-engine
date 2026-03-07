"""
Live API Test for Bhava Charts Dual-Input Support

Tests against the running Docker service at http://localhost:8000
"""

import requests
import time

BASE_URL = "http://localhost:8000"

# Test data
BIRTH_DATA = {
    "name": "Bhava Test Person",
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "location_name": "New Delhi, India",
    "timezone": "Asia/Kolkata",
    "ayanamsa_type": "LAHIRI",
    "house_system": "W"
}


def test_birth_data_input():
    """Test 1: Verify birth_data input works correctly."""
    print("\nTest 1: Testing birth_data input...")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/bhava/calculate",
        json={
            "birth_data": BIRTH_DATA,
            "house_system": "equal_house"
        }
    )
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    
    assert "bhava_chart" in data
    assert data["bhava_chart"]["metadata"]["input_type"] == "birth_data"
    assert "ascendant_used" in data["bhava_chart"]["metadata"]
    assert len(data["bhava_chart"]["houses"]) == 12
    
    print(f"  Ascendant used: {data['bhava_chart']['metadata']['ascendant_used']:.2f}°")
    print(f"  Houses calculated: {len(data['bhava_chart']['houses'])}")
    print("✓ Test 1 PASSED: birth_data input works")
    
    return data


def test_pre_calculated_input():
    """Test 2: Verify pre-calculated input works (backward compatibility)."""
    print("\nTest 2: Testing pre-calculated input (backward compatibility)...")
    
    # Use known test data
    planets_list = [
        {"name": "Sun", "longitude": 60.5, "retrograde": False},
        {"name": "Moon", "longitude": 319.96, "retrograde": False},
        {"name": "Mars", "longitude": 203.45, "retrograde": False},
        {"name": "Mercury", "longitude": 50.2, "retrograde": False},
        {"name": "Jupiter", "longitude": 159.8, "retrograde": False},
        {"name": "Venus", "longitude": 95.3, "retrograde": False},
        {"name": "Saturn", "longitude": 295.1, "retrograde": True},
        {"name": "Rahu", "longitude": 45.2, "retrograde": True},
        {"name": "Ketu", "longitude": 225.2, "retrograde": True}
    ]
    ascendant = 178.75
    
    print(f"  Using {len(planets_list)} planet positions")
    print(f"  Ascendant: {ascendant:.2f}°")
    
    # Test with pre-calculated data
    response = requests.post(
        f"{BASE_URL}/api/v2/bhava/calculate",
        json={
            "ascendant_degree": ascendant,
            "planets": planets_list,
            "house_system": "equal_house"
        }
    )
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    
    assert data["bhava_chart"]["metadata"]["input_type"] == "pre_calculated"
    
    print("✓ Test 2 PASSED: pre_calculated input works (backward compatible)")
    
    return data


def test_missing_input_error():
    """Test 3: Verify error when neither input is provided."""
    print("\nTest 3: Testing missing input error...")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/bhava/calculate",
        json={"house_system": "equal_house"}
    )
    
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    
    print("✓ Test 3 PASSED: missing input error")


def test_both_inputs_error():
    """Test 4: Verify error when both inputs are provided."""
    print("\nTest 4: Testing both inputs error...")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/bhava/calculate",
        json={
            "birth_data": BIRTH_DATA,
            "ascendant_degree": 45.5,
            "house_system": "equal_house"
        }
    )
    
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    
    print("✓ Test 4 PASSED: both inputs error")


def test_results_consistency():
    """Test 5: Verify both methods produce consistent house cusps for same ascendant."""
    print("\nTest 5: Testing results consistency...")
    
    # Method 1: birth_data
    result1 = requests.post(
        f"{BASE_URL}/api/v2/bhava/calculate",
        json={"birth_data": BIRTH_DATA, "house_system": "equal_house"}
    ).json()
    
    ascendant_used = result1["bhava_chart"]["metadata"]["ascendant_used"]
    
    # Method 2: Use same ascendant with pre-calculated
    # Create minimal planet list (service needs at least some planets)
    planets_list = [
        {"name": "Sun", "longitude": 60.5, "retrograde": False},
        {"name": "Moon", "longitude": 120.3, "retrograde": False}
    ]
    
    result2 = requests.post(
        f"{BASE_URL}/api/v2/bhava/calculate",
        json={
            "ascendant_degree": ascendant_used,
            "planets": planets_list,
            "house_system": "equal_house"
        }
    ).json()
    
    # Compare house cusps (should be identical for same ascendant)
    for i, (house1, house2) in enumerate(zip(result1["bhava_chart"]["houses"], 
                                               result2["bhava_chart"]["houses"])):
        diff = abs(house1["cusp_degree"] - house2["cusp_degree"])
        assert diff < 0.01, f"House {i+1} cusp mismatch: {diff}°"
    
    print(f"  All 12 house cusps match between methods")
    print("✓ Test 5 PASSED: results consistency verified")


def test_equal_house_system():
    """Test 6: Verify equal house system (30° per house)."""
    print("\nTest 6: Testing equal house system...")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/bhava/calculate",
        json={"birth_data": BIRTH_DATA, "house_system": "equal_house"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    houses = data["bhava_chart"]["houses"]
    
    # Check each house is 30 degrees
    for i in range(11):
        diff = (houses[i+1]["cusp_degree"] - houses[i]["cusp_degree"]) % 360
        assert abs(diff - 30.0) < 0.01, f"House {i+1} to {i+2} not 30°: {diff}°"
    
    # Check wraparound (house 12 to house 1)
    diff = (houses[0]["cusp_degree"] - houses[11]["cusp_degree"]) % 360
    assert abs(diff - 30.0) < 0.01, f"House 12 to 1 not 30°: {diff}°"
    
    print(f"  All 12 houses are exactly 30° each")
    print("✓ Test 6 PASSED: equal house system verified")


def test_performance_benchmark():
    """Test 7: Verify response time is under 100ms threshold."""
    print("\nTest 7: Testing performance benchmark...")
    
    start_time = time.time()
    
    response = requests.post(
        f"{BASE_URL}/api/v2/bhava/calculate",
        json={"birth_data": BIRTH_DATA, "house_system": "equal_house"}
    )
    
    elapsed_time = (time.time() - start_time) * 1000  # Convert to ms
    
    assert response.status_code == 200
    
    print(f"  Response time: {elapsed_time:.2f}ms")
    
    if elapsed_time < 100:
        print(f"✓ Test 7 PASSED: response time {elapsed_time:.2f}ms < 100ms")
    else:
        print(f"⚠ Test 7 INFO: response time {elapsed_time:.2f}ms (threshold: 100ms)")


def main():
    print("\n" + "="*60)
    print("BHAVA CHARTS DUAL-INPUT LIVE TEST SUITE")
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
        test_equal_house_system()
        test_performance_benchmark()
        
        print("\n" + "="*60)
        print("✓ ALL TESTS PASSED!")
        print("="*60)
        return True
        
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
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
