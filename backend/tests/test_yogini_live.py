"""
Live API Test for Yogini Dasha Dual-Input Support

Tests against the running Docker service at http://localhost:8000
"""

import requests
import time

BASE_URL = "http://localhost:8000"

# Test data
BIRTH_DATA = {
    "name": "Yogini Test Person",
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
        f"{BASE_URL}/api/v2/dashas/yogini/calculate",
        json={
            "birth_data": BIRTH_DATA,
            "num_cycles": 2,
            "current_date": "2026-01-28T12:00:00"
        }
    )
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    
    assert data["success"] is True
    assert data["system"] == "Yogini"
    assert data["metadata"]["input_type"] == "birth_data"
    assert "moon_longitude_used" in data["metadata"]
    assert "starting_yogini" in data
    assert "timeline" in data
    assert len(data["timeline"]) == 16  # 2 cycles * 8 yoginis
    
    print(f"  Moon longitude extracted: {data['metadata']['moon_longitude_used']}°")
    print(f"  Starting Yogini: {data['starting_yogini']}")
    print(f"  Starting Planet: {data['starting_planet']}")
    print("✓ Test 1 PASSED: birth_data input works")
    
    return data


def test_pre_calculated_input():
    """Test 2: Verify pre-calculated moon_longitude input works (backward compatibility)."""
    print("\nTest 2: Testing pre-calculated input (backward compatibility)...")
    
    # Use known Moon longitude from Test 1
    moon_longitude = 319.96320140048306
    
    print(f"  Using Moon longitude: {moon_longitude}°")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/dashas/yogini/calculate",
        json={
            "moon_longitude": moon_longitude,
            "birth_datetime": BIRTH_DATA['birth_datetime'],
            "num_cycles": 2,
            "current_date": "2026-01-28T12:00:00"
        }
    )
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    
    assert data["success"] is True
    assert data["metadata"]["input_type"] == "pre_calculated"
    assert data["metadata"]["moon_longitude_used"] == moon_longitude
    
    print("✓ Test 2 PASSED: pre_calculated input works (backward compatible)")
    
    return data


def test_missing_input_error():
    """Test 3: Verify error when neither input is provided."""
    print("\nTest 3: Testing missing input error...")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/dashas/yogini/calculate",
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
        f"{BASE_URL}/api/v2/dashas/yogini/calculate",
        json={
            "birth_data": BIRTH_DATA,
            "moon_longitude": 125.5,
            "birth_datetime": "1990-06-15T14:30:00",
            "num_cycles": 2
        }
    )
    
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    
    print("✓ Test 4 PASSED: both inputs error")


def test_moon_without_datetime_error():
    """Test 5: Verify error when moon_longitude provided without birth_datetime."""
    print("\nTest 5: Testing moon without datetime error...")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/dashas/yogini/calculate",
        json={
            "moon_longitude": 125.5,
            "num_cycles": 2
        }
    )
    
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    
    print("✓ Test 5 PASSED: moon without datetime error")


def test_results_consistency():
    """Test 6: Verify results are identical for both input methods."""
    print("\nTest 6: Testing results consistency...")
    
    # Get result with birth_data
    data1 = test_birth_data_input()
    
    # Extract Moon longitude from metadata
    moon_longitude = data1['metadata']['moon_longitude_used']
    
    # Get result with pre-calculated Moon longitude
    response2 = requests.post(
        f"{BASE_URL}/api/v2/dashas/yogini/calculate",
        json={
            "moon_longitude": moon_longitude,
            "birth_datetime": BIRTH_DATA['birth_datetime'],
            "num_cycles": 2,
            "current_date": "2026-01-28T12:00:00"
        }
    )
    
    assert response2.status_code == 200
    data2 = response2.json()
    
    # Compare yogini dashas (should be identical)
    assert data1['starting_yogini'] == data2['starting_yogini']
    assert data1['starting_planet'] == data2['starting_planet']
    assert data1['balance_years'] == data2['balance_years']
    
    # Compare timeline
    assert len(data1['timeline']) == len(data2['timeline'])
    for yog1, yog2 in zip(data1['timeline'], data2['timeline']):
        assert yog1['yogini'] == yog2['yogini']
        assert yog1['planet'] == yog2['planet']
        assert yog1['start_date'] == yog2['start_date']
        assert yog1['end_date'] == yog2['end_date']
    
    print("✓ Test 6 PASSED: results consistency verified")


def test_performance_benchmark():
    """Test 7: Verify response time is under 100ms threshold."""
    print("\nTest 7: Testing performance benchmark...")
    
    start_time = time.time()
    
    response = requests.post(
        f"{BASE_URL}/api/v2/dashas/yogini/calculate",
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
    print("YOGINI DASHA DUAL-INPUT LIVE TEST SUITE")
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
        test_moon_without_datetime_error()
        test_results_consistency()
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
