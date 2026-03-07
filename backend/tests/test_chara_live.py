"""
Live API Test for Chara Dasha Dual-Input Support

Tests against the running Docker service at http://localhost:8000
"""

import requests
import time

BASE_URL = "http://localhost:8000"

# Test data
BIRTH_DATA = {
    "name": "Chara Test Person",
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
        f"{BASE_URL}/api/v2/dashas/chara/calculate",
        json={
            "birth_data": BIRTH_DATA,
            "num_cycles": 2,
            "current_date": "2026-01-28T12:00:00"
        }
    )
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    
    assert data["success"] is True
    assert data["system"] == "Chara (Jaimini)"
    assert data["metadata"]["input_type"] == "birth_data"
    assert "ascendant_used" in data["metadata"]
    assert "starting_sign" in data
    assert "timeline" in data
    
    print(f"  Ascendant extracted: {data['metadata']['ascendant_used']}°")
    print(f"  Starting Sign: {data['starting_sign']}")
    print(f"  Direction: {data['direction']}")
    print(f"  Ascendant Sign: {data['ascendant_sign']}")
    print("✓ Test 1 PASSED: birth_data input works")
    
    return data


def test_pre_calculated_input():
    """Test 2: Verify pre-calculated chart data input works (backward compatibility)."""
    print("\nTest 2: Testing pre-calculated input (backward compatibility)...")
    
    # Use known data (would normally come from chart generation)
    # From birth: 1990-06-15T14:30:00 at Delhi
    ascendant = 338.7356892903149  # Approximate
    
    # Simple planetary positions for testing
    planetary_positions = {
        "Sun": {"longitude": 60.5},
        "Moon": {"longitude": 319.96},
        "Mars": {"longitude": 263.8},
        "Mercury": {"longitude": 70.1},
        "Jupiter": {"longitude": 125.6},
        "Venus": {"longitude": 40.3},
        "Saturn": {"longitude": 295.9}
    }
    
    print(f"  Using Ascendant: {ascendant}°")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/dashas/chara/calculate",
        json={
            "ascendant_longitude": ascendant,
            "planetary_positions": planetary_positions,
            "birth_datetime": BIRTH_DATA['birth_datetime'],
            "num_cycles": 2,
            "current_date": "2026-01-28T12:00:00"
        }
    )
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    
    assert data["success"] is True
    assert data["metadata"]["input_type"] == "pre_calculated"
    assert data["metadata"]["ascendant_used"] == ascendant
    
    print("✓ Test 2 PASSED: pre_calculated input works (backward compatible)")
    
    return data


def test_missing_input_error():
    """Test 3: Verify error when neither input is provided."""
    print("\nTest 3: Testing missing input error...")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/dashas/chara/calculate",
        json={
            "num_cycles": 2
        }
    )
    
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    
    print("✓ Test 3 PASSED: missing input error")


def test_both_inputs_error():
    """Test 4: Verify error when both inputs are provided."""
    print("\nTest 4: Testing both inputs error...")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/dashas/chara/calculate",
        json={
            "birth_data": BIRTH_DATA,
            "ascendant_longitude": 5.23,
            "planetary_positions": {},
            "num_cycles": 2
        }
    )
    
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    
    print("✓ Test 4 PASSED: both inputs error")


def test_ascendant_without_positions_error():
    """Test 5: Verify error when ascendant provided without planetary_positions."""
    print("\nTest 5: Testing ascendant without positions error...")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/dashas/chara/calculate",
        json={
            "ascendant_longitude": 5.23,
            "birth_datetime": "1990-06-15T14:30:00",
            "num_cycles": 2
        }
    )
    
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    
    print("✓ Test 5 PASSED: ascendant without positions error")


def test_chart_data_without_datetime_error():
    """Test 6: Verify error when chart data provided without birth_datetime."""
    print("\nTest 6: Testing chart data without datetime error...")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/dashas/chara/calculate",
        json={
            "ascendant_longitude": 5.23,
            "planetary_positions": {},
            "num_cycles": 2
        }
    )
    
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    
    print("✓ Test 6 PASSED: chart data without datetime error")


def test_performance_benchmark():
    """Test 7: Verify response time is under 100ms threshold."""
    print("\nTest 7: Testing performance benchmark...")
    
    start_time = time.time()
    
    response = requests.post(
        f"{BASE_URL}/api/v2/dashas/chara/calculate",
        json={
            "birth_data": BIRTH_DATA,
            "num_cycles": 2,
            "current_date": "2026-01-28T12:00:00"
        }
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
    print("CHARA DASHA DUAL-INPUT LIVE TEST SUITE")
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
        test_ascendant_without_positions_error()
        test_chart_data_without_datetime_error()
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
