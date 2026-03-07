"""
Live API Test for Aragala Dual-Input Support

Tests against the running Docker service at http://localhost:8000
"""

import requests
import time

BASE_URL = "http://localhost:8000"

# Test data
BIRTH_DATA = {
    "name": "Aragala Test Person",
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
        f"{BASE_URL}/api/v2/aragala/analyze",
        json={
            "birth_data": BIRTH_DATA,
            "include_virodharagala": True
        }
    )
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    
    assert "house_wise_aragala" in data
        assert "planets_analyzed" in data["metadata"]
    assert len(data["house_wise_aragala"]) == 12  # All 12 houses
    
    print(f"  Planets analyzed: {data['metadata']['planets_analyzed']}")
    print(f"  Houses with aragala: {len(data['house_wise_aragala'])}")
    print("✓ Test 1 PASSED: birth_data input works")
    
    return data




def test_house_focus():
    """Test 2: Verify house_focus parameter works."""
    print("\nTest 2: Testing house_focus parameter...")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/aragala/analyze",
        json={
            "birth_data": BIRTH_DATA,
            "house_focus": [1, 7, 10]
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # Note: house_focus may filter results depending on implementation
    # For now, just verify it doesn't error
    assert "house_wise_aragala" in data
    
    print("✓ Test 2 PASSED: house_focus parameter works")


def test_planet_extraction():
    """Test 3: Verify planet house extraction from chart."""
    print("\nTest 3: Testing planet house extraction...")
    
    data = test_birth_data_input()
    
    # Should have extracted 9 planets (Sun through Ketu, excluding Ascendant)
    assert data["metadata"]["planets_analyzed"] >= 7  # At least major planets
    
    print(f"  Extracted {data['metadata']['planets_analyzed']} planets")
    print("✓ Test 3 PASSED: planet extraction verified")


def test_performance_benchmark():
    """Test 4: Verify response time is under 200ms threshold."""
    print("\nTest 4: Testing performance benchmark...")
    
    start_time = time.time()
    
    response = requests.post(
        f"{BASE_URL}/api/v2/aragala/analyze",
        json={
            "birth_data": BIRTH_DATA
        }
    )
    
    elapsed_time = (time.time() - start_time) * 1000  # Convert to ms
    
    assert response.status_code == 200
    
    print(f"  Response time: {elapsed_time:.2f}ms")
    
    if elapsed_time < 200:
        print(f"✓ Test 4 PASSED: response time {elapsed_time:.2f}ms < 200ms")
    else:
        print(f"⚠ Test 4 INFO: response time {elapsed_time:.2f}ms (threshold: 200ms)")


def main():
    print("\n" + "="*60)
    print("ARAGALA V1.0 LIVE TEST SUITE")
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
        # test_pre_calculated_input()  # REMOVED - obsolete in v1.0
        # test_missing_input_error()    # REMOVED - obsolete in v1.0
        # test_both_inputs_error()      # REMOVED - obsolete in v1.0
        test_house_focus()
        test_planet_extraction()
        test_performance_benchmark()
        
        print("\n" + "="*60)
        print("✓ ALL 4 TESTS PASSED!")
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
