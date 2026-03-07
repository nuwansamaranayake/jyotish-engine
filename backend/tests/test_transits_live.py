"""
Comprehensive Live Tests for Transits Self-Contained API

Tests dual-input support: birth_data OR legacy fields
"""

import pytest
import httpx
import time
from datetime import datetime, timedelta

# Test configuration
BASE_URL = "http://localhost:8000/api/v2"
TIMEOUT = 30.0

# Test birth data (consistent across all tests)
BIRTH_DATA = {
    "name": "Transits Test",
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "timezone": "Asia/Kolkata",
    "location_name": "New Delhi, India",
    "ayanamsa_type": "LAHIRI"
}

# Legacy format (backward compatibility)
LEGACY_DATA = {
    "birth_date": "1990-06-15",
    "birth_time": "14:30",
    "birth_lat": 28.6139,
    "birth_lon": 77.2090,
    "transit_date": "2026-01-15",
    "transit_time": "12:00",
    "ayanamsha": "lahiri"
}


@pytest.fixture
def client():
    """HTTP client fixture."""
    return httpx.Client(base_url=BASE_URL, timeout=TIMEOUT)


# ============= TEST 1: birth_data Input (Self-Contained) =============

def test_transits_with_birth_data(client):
    """Test transits calculation using birth_data (self-contained)."""
    print("\n" + "="*80)
    print("TEST 1: Transits with birth_data (Self-Contained)")
    print("="*80)
    
    payload = {
        "birth_data": BIRTH_DATA,
        "transit_date": "2026-01-15T12:00:00"
    }
    
    start_time = time.time()
    response = client.post("/transits/current", json=payload)
    elapsed = (time.time() - start_time) * 1000
    
    print(f"✓ Response time: {elapsed:.2f}ms")
    print(f"✓ Status code: {response.status_code}")
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
    
    data = response.json()
    
    # Verify self-contained metadata
    assert 'metadata' in data, "Missing metadata"
    assert data['metadata']['input_type'] == 'birth_data', "Should be birth_data input"
    assert data['metadata']['api_version'] == '3.0.0', "Should be API v3.0.0"
    assert data['metadata']['module'] == 'transits', "Should be transits module"
    print(f"✓ Metadata: input_type={data['metadata']['input_type']}, api_version={data['metadata']['api_version']}")
    
    # Verify transit data structure
    assert 'planetary_positions' in data, "Missing planetary positions"
    assert 'aspects_to_natal' in data, "Missing aspects to natal"
    assert 'house_transits' in data, "Missing house transits"
    assert 'overall_energy' in data, "Missing overall energy"
    print(f"✓ Planetary positions: {len(data['planetary_positions'])} planets")
    print(f"✓ Aspects to natal: {len(data['aspects_to_natal'])} aspects")
    print(f"✓ House transits: {len(data['house_transits'])} house transits")
    print(f"✓ Overall energy: {data['overall_energy']}")
    
    # Verify specific transiting planet data
    if data['planetary_positions']:
        planet = data['planetary_positions'][0]
        assert 'planet' in planet, "Missing planet name"
        assert 'longitude' in planet, "Missing longitude"
        assert 'sign' in planet, "Missing sign"
        assert 'nakshatra' in planet, "Missing nakshatra"
        assert 'house_from_natal_ascendant' in planet, "Missing house from ascendant"
        print(f"✓ Sample planet: {planet['planet']} in {planet['sign']} (House {planet['house_from_natal_ascendant']})")
    
    print(f"\n✅ TEST 1 PASSED - birth_data input works perfectly!")
    return True


# ============= TEST 2: Legacy Fields (Backward Compatible) =============

def test_transits_with_legacy_fields(client):
    """Test transits calculation using legacy fields (backward compatible)."""
    print("\n" + "="*80)
    print("TEST 2: Transits with Legacy Fields (Backward Compatible)")
    print("="*80)
    
    start_time = time.time()
    response = client.post("/transits/current", json=LEGACY_DATA)
    elapsed = (time.time() - start_time) * 1000
    
    print(f"✓ Response time: {elapsed:.2f}ms")
    print(f"✓ Status code: {response.status_code}")
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
    
    data = response.json()
    
    # Verify metadata indicates pre_calculated
    assert 'metadata' in data, "Missing metadata"
    assert data['metadata']['input_type'] == 'pre_calculated', "Should be pre_calculated input"
    print(f"✓ Metadata: input_type={data['metadata']['input_type']} (backward compatible)")
    
    # Verify same structure as birth_data test
    assert 'planetary_positions' in data, "Missing planetary positions"
    assert 'aspects_to_natal' in data, "Missing aspects"
    print(f"✓ Planetary positions: {len(data['planetary_positions'])} planets")
    print(f"✓ Backward compatibility maintained!")
    
    print(f"\n✅ TEST 2 PASSED - Legacy fields work perfectly!")
    return True


# ============= TEST 3: Missing Input Validation =============

def test_transits_missing_input(client):
    """Test validation when neither birth_data nor legacy fields provided."""
    print("\n" + "="*80)
    print("TEST 3: Missing Input Validation")
    print("="*80)
    
    payload = {}  # Empty payload
    
    response = client.post("/transits/current", json=payload)
    
    print(f"✓ Status code: {response.status_code}")
    
    assert response.status_code == 422, f"Expected 422 validation error, got {response.status_code}"
    
    data = response.json()
    print(f"✓ Validation error message: {data.get('detail', 'No detail')}")
    
    print(f"\n✅ TEST 3 PASSED - Validation works correctly!")
    return True


# ============= TEST 4: Both Inputs Validation =============

def test_transits_both_inputs(client):
    """Test validation when both birth_data AND legacy fields provided."""
    print("\n" + "="*80)
    print("TEST 4: Both Inputs Validation")
    print("="*80)
    
    payload = {
        "birth_data": BIRTH_DATA,
        "birth_date": "1990-06-15",  # Should conflict
        "transit_date": "2026-01-15"
    }
    
    response = client.post("/transits/current", json=payload)
    
    print(f"✓ Status code: {response.status_code}")
    
    assert response.status_code == 422, f"Expected 422 validation error, got {response.status_code}"
    
    data = response.json()
    print(f"✓ Validation error message: {data.get('detail', 'No detail')}")
    
    print(f"\n✅ TEST 4 PASSED - Validation prevents conflicts!")
    return True


# ============= TEST 5: Consistency Between Input Methods =============

def test_transits_results_consistency(client):
    """Test that birth_data and legacy fields produce consistent results."""
    print("\n" + "="*80)
    print("TEST 5: Results Consistency Between Input Methods")
    print("="*80)
    
    # Test with birth_data
    payload1 = {
        "birth_data": BIRTH_DATA,
        "transit_date": "2026-01-15T12:00:00"
    }
    response1 = client.post("/transits/current", json=payload1)
    assert response1.status_code == 200
    data1 = response1.json()
    
    # Test with legacy fields (same birth data)
    payload2 = LEGACY_DATA.copy()
    response2 = client.post("/transits/current", json=payload2)
    assert response2.status_code == 200
    data2 = response2.json()
    
    # Compare results
    assert len(data1['planetary_positions']) == len(data2['planetary_positions']), \
        "Planet count mismatch"
    
    # Compare first planet's position (should be very close)
    planet1 = next((p for p in data1['planetary_positions'] if p['planet'] == 'Sun'), None)
    planet2 = next((p for p in data2['planetary_positions'] if p['planet'] == 'Sun'), None)
    
    if planet1 and planet2:
        lon_diff = abs(planet1['longitude'] - planet2['longitude'])
        print(f"✓ Sun longitude difference: {lon_diff:.4f}°")
        assert lon_diff < 0.1, f"Longitude difference too large: {lon_diff}°"
        
        assert planet1['sign'] == planet2['sign'], "Sign mismatch"
        print(f"✓ Sun sign consistent: {planet1['sign']}")
    
    print(f"\n✅ TEST 5 PASSED - Results are consistent!")
    return True


# ============= TEST 6: Current Transit (No Date Specified) =============

def test_transits_current_no_date(client):
    """Test current transits calculation (defaults to now)."""
    print("\n" + "="*80)
    print("TEST 6: Current Transits (No Date Specified)")
    print("="*80)
    
    payload = {
        "birth_data": BIRTH_DATA
        # No transit_date - should default to now
    }
    
    start_time = time.time()
    response = client.post("/transits/current", json=payload)
    elapsed = (time.time() - start_time) * 1000
    
    print(f"✓ Response time: {elapsed:.2f}ms")
    print(f"✓ Status code: {response.status_code}")
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    
    data = response.json()
    
    assert 'planetary_positions' in data, "Missing planetary positions"
    assert 'metadata' in data, "Missing metadata"
    
    # Verify transit datetime is recent (within last minute)
    transit_dt = datetime.fromisoformat(data['metadata']['transit_datetime'].replace('Z', '+00:00'))
    now = datetime.utcnow()
    time_diff = abs((now - transit_dt.replace(tzinfo=None)).total_seconds())
    
    print(f"✓ Transit datetime: {data['metadata']['transit_datetime']}")
    print(f"✓ Time difference from now: {time_diff:.1f} seconds")
    
    assert time_diff < 60, f"Transit time too old: {time_diff} seconds"
    
    print(f"\n✅ TEST 6 PASSED - Current transit works!")
    return True


# ============= TEST 7: Performance Test =============

def test_transits_performance(client):
    """Test transit calculation performance."""
    print("\n" + "="*80)
    print("TEST 7: Performance Test (< 150ms target)")
    print("="*80)
    
    payload = {
        "birth_data": BIRTH_DATA,
        "transit_date": "2026-01-15T12:00:00"
    }
    
    # Run multiple times to get average
    times = []
    for i in range(5):
        start_time = time.time()
        response = client.post("/transits/current", json=payload)
        elapsed = (time.time() - start_time) * 1000
        times.append(elapsed)
        assert response.status_code == 200
    
    avg_time = sum(times) / len(times)
    min_time = min(times)
    max_time = max(times)
    
    print(f"✓ Average: {avg_time:.2f}ms")
    print(f"✓ Min: {min_time:.2f}ms")
    print(f"✓ Max: {max_time:.2f}ms")
    
    assert avg_time < 150, f"Average time {avg_time:.2f}ms exceeds 150ms target"
    
    print(f"\n✅ TEST 7 PASSED - Performance excellent!")
    return True


# ============= RUN ALL TESTS =============

if __name__ == "__main__":
    print("\n" + "="*80)
    print("TRANSITS SELF-CONTAINED API - COMPREHENSIVE TEST SUITE")
    print("="*80)
    
    client = httpx.Client(base_url=BASE_URL, timeout=TIMEOUT)
    
    tests = [
        ("birth_data Input", test_transits_with_birth_data),
        ("Legacy Fields", test_transits_with_legacy_fields),
        ("Missing Input Validation", test_transits_missing_input),
        ("Both Inputs Validation", test_transits_both_inputs),
        ("Results Consistency", test_transits_results_consistency),
        ("Current Transit (No Date)", test_transits_current_no_date),
        ("Performance", test_transits_performance),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            test_func(client)
            results.append((test_name, "PASSED", None))
        except Exception as e:
            results.append((test_name, "FAILED", str(e)))
            print(f"\n❌ {test_name} FAILED: {e}")
    
    # Final summary
    print("\n" + "="*80)
    print("FINAL TEST SUMMARY")
    print("="*80)
    
    passed = sum(1 for _, status, _ in results if status == "PASSED")
    failed = sum(1 for _, status, _ in results if status == "FAILED")
    
    for test_name, status, error in results:
        symbol = "✅" if status == "PASSED" else "❌"
        print(f"{symbol} {test_name}: {status}")
        if error:
            print(f"   Error: {error}")
    
    print(f"\nTotal: {passed}/{len(tests)} tests passed")
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED! Transits is now self-contained! 🎉")
    else:
        print(f"\n⚠️  {failed} test(s) failed. Please review.")
    
    client.close()
