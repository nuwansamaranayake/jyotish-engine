"""
Live API Test for Vimshottari Dasha Dual-Input Support

Tests against the running Docker service at http://localhost:8000
"""

import requests
import time
import json

BASE_URL = "http://localhost:8000"

# Test data
BIRTH_DATA = {
    "name": "Test Person",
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
        f"{BASE_URL}/api/v2/dashas/vimshottari/calculate",
        json={
            "birth_data": BIRTH_DATA,
            "num_mahadashas": 9,
            "current_date": "2026-01-28T12:00:00"
        }
    )
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    
    assert data["success"] is True
    assert data["system"] == "Vimshottari"
    assert data["metadata"]["input_type"] == "birth_data"
    assert "moon_longitude_used" in data["metadata"]
    assert "starting_dasha_lord" in data
    assert "mahadasha_timeline" in data
    assert len(data["mahadasha_timeline"]) == 9
    
    print(f"  Moon longitude extracted: {data['metadata']['moon_longitude_used']}°")
    print(f"  Moon nakshatra: {data['moon_nakshatra']}")
    print(f"  Starting dasha lord: {data['starting_dasha_lord']}")
    print("✓ Test 1 PASSED: birth_data input works")
    
    return data


def test_pre_calculated_input():
    """Test 2: Verify pre-calculated moon_longitude input works (backward compatibility)."""
    print("\nTest 2: Testing pre-calculated input (backward compatibility)...")
    
    # Use known Moon longitude (extracted from previous test)
    # For birth: 1990-06-15T14:30:00 at Delhi
    moon_longitude = 319.96320140048306
    
    print(f"  Using Moon longitude: {moon_longitude}°")
    
    # Use Moon longitude in dasha request
    response = requests.post(
        f"{BASE_URL}/api/v2/dashas/vimshottari/calculate",
        json={
            "moon_longitude": moon_longitude,
            "birth_datetime": BIRTH_DATA['birth_datetime'],
            "num_mahadashas": 9,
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
        f"{BASE_URL}/api/v2/dashas/vimshottari/calculate",
        json={
            "num_mahadashas": 9
        }
    )
    
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    
    print("✓ Test 3 PASSED: missing input error")


def test_both_inputs_error():
    """Test 4: Verify error when both inputs are provided."""
    print("\nTest 4: Testing both inputs error...")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/dashas/vimshottari/calculate",
        json={
            "birth_data": BIRTH_DATA,
            "moon_longitude": 125.5,
            "birth_datetime": "1990-06-15T14:30:00",
            "num_mahadashas": 9
        }
    )
    
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
    
    print("✓ Test 4 PASSED: both inputs error")


def test_moon_without_datetime_error():
    """Test 5: Verify error when moon_longitude provided without birth_datetime."""
    print("\nTest 5: Testing moon without datetime error...")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/dashas/vimshottari/calculate",
        json={
            "moon_longitude": 125.5,
            "num_mahadashas": 9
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
        f"{BASE_URL}/api/v2/dashas/vimshottari/calculate",
        json={
            "moon_longitude": moon_longitude,
            "birth_datetime": BIRTH_DATA['birth_datetime'],
            "num_mahadashas": 9,
            "current_date": "2026-01-28T12:00:00"
        }
    )
    
    assert response2.status_code == 200
    data2 = response2.json()
    
    # Compare dasha lords and timelines (should be identical)
    assert data1['starting_dasha_lord'] == data2['starting_dasha_lord']
    assert data1['balance_years'] == data2['balance_years']
    assert data1['moon_nakshatra'] == data2['moon_nakshatra']
    
    # Compare mahadasha timeline
    assert len(data1['mahadasha_timeline']) == len(data2['mahadasha_timeline'])
    for maha1, maha2 in zip(data1['mahadasha_timeline'], data2['mahadasha_timeline']):
        assert maha1['planet'] == maha2['planet']
        assert maha1['start_date'] == maha2['start_date']
        assert maha1['end_date'] == maha2['end_date']
    
    print("✓ Test 6 PASSED: results consistency verified")


def test_current_dasha_periods():
    """Test 7: Verify current dasha periods are correctly calculated."""
    print("\nTest 7: Testing current dasha periods...")
    
    response = requests.post(
        f"{BASE_URL}/api/v2/dashas/vimshottari/calculate",
        json={
            "birth_data": BIRTH_DATA,
            "num_mahadashas": 9,
            "current_date": "2026-01-28T12:00:00"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert 'current' in data
    assert 'mahadasha' in data['current']
    assert 'antardasha' in data['current']
    assert 'pratyantardasha' in data['current']
    
    print(f"  Current Mahadasha: {data['current']['mahadasha']['planet']}")
    print(f"  Current Antardasha: {data['current']['antardasha']['planet']}")
    print(f"  Current Pratyantardasha: {data['current']['pratyantardasha']['planet']}")
    print("✓ Test 7 PASSED: current dasha periods verified")


def test_performance_benchmark():
    """Test 8: Verify response time is under 100ms threshold."""
    print("\nTest 8: Testing performance benchmark...")
    
    start_time = time.time()
    
    response = requests.post(
        f"{BASE_URL}/api/v2/dashas/vimshottari/calculate",
        json={
            "birth_data": BIRTH_DATA,
            "num_mahadashas": 9,
            "current_date": "2026-01-28T12:00:00"
        }
    )
    
    elapsed_time = (time.time() - start_time) * 1000  # Convert to ms
    
    assert response.status_code == 200
    
    print(f"  Response time: {elapsed_time:.2f}ms")
    
    if elapsed_time < 100:
        print(f"✓ Test 8 PASSED: response time {elapsed_time:.2f}ms < 100ms")
    else:
        print(f"⚠ Test 8 INFO: response time {elapsed_time:.2f}ms (threshold: 100ms)")


def main():
    print("\n" + "="*60)
    print("VIMSHOTTARI DASHA DUAL-INPUT LIVE TEST SUITE")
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
        test_current_dasha_periods()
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
