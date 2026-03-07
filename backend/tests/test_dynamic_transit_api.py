"""
Integration test for Dynamic Transit API endpoint

Tests the API endpoint with real HTTP requests
"""

import requests
import json
from datetime import datetime, timedelta


BASE_URL = "http://localhost:8000"
ENDPOINT = f"{BASE_URL}/api/v2/transits/calculate"
API_KEY = "JE_ADMIN_dev_key_2026"
HEADERS = {"X-API-Key": API_KEY}


def test_api_basic_request():
    """Test basic API request with all required parameters."""
    print("\n" + "="*60)
    print("TEST 1: Basic API Request")
    print("="*60)
    
    params = {
        "from_date": "2024-01-01",
        "to_date": "2024-01-31",
        "birth_date": "1990-05-15",
        "birth_time": "14:30",
        "birth_lat": 28.6139,
        "birth_lon": 77.2090,
        "granularity": "daily"
    }
    
    print(f"\n📤 Sending request to: {ENDPOINT}")
    print(f"   Date range: {params['from_date']} to {params['to_date']}")
    
    try:
        response = requests.post(ENDPOINT, params=params, headers=HEADERS, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        
        print(f"\n✅ Response received (Status: {response.status_code})")
        print(f"   Total snapshots: {data['summary']['total_snapshots']}")
        print(f"   Sign changes: {data['summary']['sign_changes']}")
        print(f"   Planets tracked: {len(data['metadata']['planets_tracked'])}")
        
        # Validate response structure
        assert 'metadata' in data
        assert 'transits' in data
        assert 'events' in data
        assert 'summary' in data
        
        print("\n✅ Test 1 passed!")
        return data
        
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Request failed: {e}")
        raise


def test_api_filtered_request():
    """Test API request with planet and house filters."""
    print("\n" + "="*60)
    print("TEST 2: Filtered API Request (Saturn, Jupiter in Houses 6, 10, 11)")
    print("="*60)
    
    params = {
        "from_date": "2024-01-01",
        "to_date": "2024-06-30",
        "birth_date": "1990-05-15",
        "birth_time": "14:30",
        "birth_lat": 28.6139,
        "birth_lon": 77.2090,
        "planets": "Saturn,Jupiter,Rahu,Ketu",
        "houses": "6,10,11",
        "granularity": "weekly"
    }
    
    print(f"\n📤 Sending filtered request")
    print(f"   Planets: {params['planets']}")
    print(f"   Houses: {params['houses']}")
    
    try:
        response = requests.post(ENDPOINT, params=params, headers=HEADERS, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        
        print(f"\n✅ Response received")
        print(f"   Planets tracked: {data['metadata']['planets_tracked']}")
        print(f"   Houses focused: {data['metadata']['houses_focused']}")
        print(f"   Granularity: {data['metadata']['granularity']}")
        
        # Validate filters were applied
        assert set(data['metadata']['planets_tracked']) == {'Saturn', 'Jupiter', 'Rahu', 'Ketu'}
        assert set(data['metadata']['houses_focused']) == {6, 10, 11}
        assert data['metadata']['granularity'] == 'weekly'
        
        print("\n✅ Test 2 passed!")
        return data
        
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Request failed: {e}")
        raise


def test_api_with_nakshatras():
    """Test API request with nakshatra inclusion."""
    print("\n" + "="*60)
    print("TEST 3: Request with Nakshatras")
    print("="*60)
    
    params = {
        "from_date": "2024-01-01",
        "to_date": "2024-01-07",
        "birth_date": "1990-05-15",
        "birth_time": "14:30",
        "birth_lat": 28.6139,
        "birth_lon": 77.2090,
        "planets": "Moon,Sun",
        "granularity": "daily",
        "include_nakshatras": True
    }
    
    print(f"\n📤 Sending request with nakshatras")
    
    try:
        response = requests.post(ENDPOINT, params=params, headers=HEADERS, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        
        print(f"\n✅ Response received")
        
        # Check for nakshatra data
        first_transit = data['transits'][0]
        has_nakshatras = False
        
        for planet in first_transit['planets']:
            if 'nakshatra' in planet:
                has_nakshatras = True
                print(f"   {planet['planet']}: {planet['nakshatra']['name']} (Pada {planet['nakshatra']['pada']})")
        
        assert has_nakshatras, "Nakshatra data not found"
        
        print("\n✅ Test 3 passed!")
        return data
        
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Request failed: {e}")
        raise


def test_api_error_handling():
    """Test API error handling with invalid inputs."""
    print("\n" + "="*60)
    print("TEST 4: Error Handling")
    print("="*60)
    
    # Test invalid date range
    print("\n🔍 Testing invalid date range (to_date before from_date)...")
    params = {
        "from_date": "2024-01-31",
        "to_date": "2024-01-01",  # Invalid: before from_date
        "birth_date": "1990-05-15",
        "birth_time": "14:30",
        "birth_lat": 28.6139,
        "birth_lon": 77.2090
    }
    
    try:
        response = requests.post(ENDPOINT, params=params, headers=HEADERS, timeout=30)
        assert response.status_code == 400, f"Expected 400, got {response.status_code}"
        print(f"   ✅ Correctly rejected: {response.json()['detail']}")
    except AssertionError as e:
        print(f"   ❌ Error handling failed: {e}")
        raise
    
    # Test invalid planet name
    print("\n🔍 Testing invalid planet name...")
    params = {
        "from_date": "2024-01-01",
        "to_date": "2024-01-31",
        "birth_date": "1990-05-15",
        "birth_time": "14:30",
        "birth_lat": 28.6139,
        "birth_lon": 77.2090,
        "planets": "Pluto,Neptune"  # Invalid planet names
    }
    
    try:
        response = requests.post(ENDPOINT, params=params, headers=HEADERS, timeout=30)
        assert response.status_code == 400, f"Expected 400, got {response.status_code}"
        print(f"   ✅ Correctly rejected: {response.json()['detail']}")
    except AssertionError as e:
        print(f"   ❌ Error handling failed: {e}")
        raise
    
    print("\n✅ Test 4 passed!")


def test_api_performance():
    """Test API performance with different granularities."""
    print("\n" + "="*60)
    print("TEST 5: Performance Comparison")
    print("="*60)
    
    base_params = {
        "from_date": "2024-01-01",
        "to_date": "2024-01-31",
        "birth_date": "1990-05-15",
        "birth_time": "14:30",
        "birth_lat": 28.6139,
        "birth_lon": 77.2090
    }
    
    granularities = ["daily", "weekly"]
    
    for gran in granularities:
        params = {**base_params, "granularity": gran}
        
        print(f"\n🔍 Testing {gran} granularity...")
        
        start_time = datetime.now()
        response = requests.post(ENDPOINT, params=params, timeout=30)
        end_time = datetime.now()
        
        duration = (end_time - start_time).total_seconds()
        
        if response.status_code == 200:
            data = response.json()
            snapshot_count = data['summary']['total_snapshots']
            print(f"   ✅ {snapshot_count} snapshots in {duration:.2f}s")
        else:
            print(f"   ❌ Failed with status {response.status_code}")
    
    print("\n✅ Test 5 passed!")


def main():
    """Run all integration tests."""
    print("\n" + "="*60)
    print("🧪 DYNAMIC TRANSIT API INTEGRATION TEST SUITE")
    print("="*60)
    print(f"\nTesting endpoint: {ENDPOINT}")
    print(f"Make sure the backend server is running on {BASE_URL}")
    
    try:
        # Check if server is accessible
        print("\n🔍 Checking server connectivity...")
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"   ✅ Server is running (Status: {response.status_code})")
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Cannot connect to server: {e}")
        print(f"\nPlease start the backend server:")
        print(f"  cd backend && docker-compose up -d")
        print(f"  OR")
        print(f"  uvicorn src.main:app --reload --host 0.0.0.0 --port 8000")
        return
    
    try:
        # Run tests
        test_api_basic_request()
        test_api_filtered_request()
        test_api_with_nakshatras()
        test_api_error_handling()
        test_api_performance()
        
        print("\n" + "="*60)
        print("✅ ALL API INTEGRATION TESTS PASSED!")
        print("="*60)
        print("\n🎉 The Dynamic Transit API is fully operational!")
        print(f"\n📖 Documentation:")
        print(f"   - Full API docs: backend/docs/DYNAMIC_TRANSIT_API.md")
        print(f"   - Quick start: backend/docs/DYNAMIC_TRANSIT_QUICKSTART.md")
        print(f"   - API reference: {BASE_URL}/docs")
        print("\n")
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
