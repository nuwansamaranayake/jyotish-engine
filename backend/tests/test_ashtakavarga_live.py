"""
Comprehensive Live Tests for Ashtakavarga API

Tests all 4 endpoints with both input methods (birth_data and legacy).
Verifies dual-input support, backward compatibility, and metadata.
"""

import pytest
from httpx import AsyncClient
from datetime import datetime


# Test data
BIRTH_DATA_REQUEST = {
    "name": "Ashtakavarga Test",
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 40.7128,
    "longitude": -74.0060,
    "location_name": "New York",
    "timezone": "America/New_York",
    "ayanamsa_type": "LAHIRI",
    "house_system": "W"
}

LEGACY_DATA = {
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 40.7128,
    "longitude": -74.0060,
    "timezone": "America/New_York",
    "ayanamsa_type": "lahiri"
}


@pytest.mark.asyncio
async def test_1_calculate_with_birth_data(async_client: AsyncClient):
    """Test 1: Complete Ashtakavarga calculation with birth_data (self-contained)"""
    response = await async_client.post(
        "/api/v2/ashtakavarga/calculate",
        json={"birth_data": BIRTH_DATA_REQUEST}
    )
    
    assert response.status_code == 200, f"Failed: {response.text}"
    data = response.json()
    
    # Core structure
    assert data["status"] == "success"
    assert "ashtakavarga" in data
    assert "bhinna_ashtakavarga" in data["ashtakavarga"]
    assert "sarvashtakavarga" in data["ashtakavarga"]
    
    # Metadata verification
    assert "metadata" in data
    assert data["metadata"]["input_type"] == "birth_data"
    assert data["metadata"]["api_version"] == "3.0.0"
    assert data["metadata"]["module"] == "ashtakavarga"
    assert data["metadata"]["endpoint"] == "calculate"
    
    # Bhinna Ashtakavarga for all 7 planets
    bhinna = data["ashtakavarga"]["bhinna_ashtakavarga"]
    expected_planets = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
    for planet in expected_planets:
        assert planet in bhinna, f"{planet} missing from Bhinna Ashtakavarga"
        assert "house_scores" in bhinna[planet]
        assert len(bhinna[planet]["house_scores"]) == 12  # All 12 houses
    
    # Sarvashtakavarga (combined)
    sarva = data["ashtakavarga"]["sarvashtakavarga"]
    assert len(sarva) == 12
    assert all(isinstance(score, (int, float)) for score in sarva.values())
    
    print("✓ Test 1: Complete Ashtakavarga with birth_data PASSED")


@pytest.mark.asyncio
async def test_2_calculate_with_legacy_input(async_client: AsyncClient):
    """Test 2: Complete Ashtakavarga with legacy input (backward compatibility)"""
    response = await async_client.post(
        "/api/v2/ashtakavarga/calculate",
        json=LEGACY_DATA
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "success"
    assert "ashtakavarga" in data
    
    # Metadata shows pre_calculated
    assert data["metadata"]["input_type"] == "pre_calculated"
    assert data["metadata"]["api_version"] == "3.0.0"
    
    print("✓ Test 2: Backward compatibility with legacy input PASSED")


@pytest.mark.asyncio
async def test_3_sarvashtakavarga_only(async_client: AsyncClient):
    """Test 3: Sarvashtakavarga-only endpoint with birth_data"""
    response = await async_client.post(
        "/api/v2/ashtakavarga/sarvashtakavarga",
        json={"birth_data": BIRTH_DATA_REQUEST}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "success"
    assert "sarvashtakavarga" in data
    assert "interpretations" in data
    assert "house_meanings" in data
    
    # Verify metadata
    assert data["metadata"]["input_type"] == "birth_data"
    assert data["metadata"]["endpoint"] == "sarvashtakavarga"
    
    # Verify 12 houses
    sarva = data["sarvashtakavarga"]
    assert len(sarva) == 12
    
    # Verify interpretations
    interp = data["interpretations"]
    assert "planetary_strength" in interp
    assert "house_strength" in interp
    
    print("✓ Test 3: Sarvashtakavarga-only endpoint PASSED")


@pytest.mark.asyncio
async def test_4_bhinna_ashtakavarga_jupiter(async_client: AsyncClient):
    """Test 4: Bhinna Ashtakavarga for Jupiter with birth_data"""
    response = await async_client.post(
        "/api/v2/ashtakavarga/bhinna/Jupiter",
        json={"birth_data": BIRTH_DATA_REQUEST}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "success"
    assert data["planet"] == "Jupiter"
    assert "bhinna_ashtakavarga" in data
    assert "strength_analysis" in data
    assert "interpretation_guide" in data
    
    # Metadata
    assert data["metadata"]["input_type"] == "birth_data"
    assert data["metadata"]["endpoint"] == "bhinna"
    assert data["metadata"]["planet"] == "Jupiter"
    
    # Jupiter-specific data
    bhinna = data["bhinna_ashtakavarga"]
    assert "house_scores" in bhinna
    assert len(bhinna["house_scores"]) == 12
    assert "total_bindus" in bhinna
    assert bhinna["total_bindus"] > 0
    
    print("✓ Test 4: Bhinna Ashtakavarga for Jupiter PASSED")


@pytest.mark.asyncio
async def test_5_bhinna_all_planets(async_client: AsyncClient):
    """Test 5: Bhinna Ashtakavarga for all 7 planets"""
    planets = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
    
    for planet in planets:
        response = await async_client.post(
            f"/api/v2/ashtakavarga/bhinna/{planet}",
            json={"birth_data": BIRTH_DATA_REQUEST}
        )
        
        assert response.status_code == 200, f"{planet} failed"
        data = response.json()
        
        assert data["planet"] == planet
        assert data["metadata"]["planet"] == planet
        assert "bhinna_ashtakavarga" in data
        
        # Each planet has standard bindus
        bhinna = data["bhinna_ashtakavarga"]
        assert "total_bindus" in bhinna
        assert bhinna["total_bindus"] > 0
    
    print("✓ Test 5: Bhinna Ashtakavarga for all 7 planets PASSED")


@pytest.mark.asyncio
async def test_6_transit_predictions(async_client: AsyncClient):
    """Test 6: Transit predictions endpoint"""
    response = await async_client.post(
        "/api/v2/ashtakavarga/transit-predictions",
        json={"birth_data": BIRTH_DATA_REQUEST}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "success"
    assert "transit_predictions" in data
    assert "guidance" in data
    assert "house_meanings" in data
    
    # Metadata
    assert data["metadata"]["input_type"] == "birth_data"
    assert data["metadata"]["endpoint"] == "transit_predictions"
    
    # Transit scores for all houses
    transit = data["transit_predictions"]
    assert len(transit) == 12
    
    # Guidance sections
    guidance = data["guidance"]
    assert "favorable" in guidance
    assert "moderate" in guidance
    assert "challenging" in guidance
    
    print("✓ Test 6: Transit predictions endpoint PASSED")


@pytest.mark.asyncio
async def test_7_invalid_input_validation(async_client: AsyncClient):
    """Test 7: Input validation - both inputs or neither"""
    
    # Test 7a: No input provided
    response = await async_client.post(
        "/api/v2/ashtakavarga/calculate",
        json={}
    )
    assert response.status_code == 422  # Validation error
    
    # Test 7b: Both inputs provided
    response = await async_client.post(
        "/api/v2/ashtakavarga/calculate",
        json={
            "birth_data": BIRTH_DATA_REQUEST,
            **LEGACY_DATA
        }
    )
    assert response.status_code == 422  # Validation error
    
    # Test 7c: Invalid planet name for bhinna
    response = await async_client.post(
        "/api/v2/ashtakavarga/bhinna/InvalidPlanet",
        json={"birth_data": BIRTH_DATA_REQUEST}
    )
    assert response.status_code == 400  # Business logic error
    
    print("✓ Test 7: Input validation PASSED")


# Run all tests
if __name__ == "__main__":
    import asyncio
    from httpx import AsyncClient
    from src.main import app
    
    async def run_all_tests():
        print("\n" + "="*70)
        print("🎯 ASHTAKAVARGA API - COMPREHENSIVE TEST SUITE")
        print("="*70 + "\n")
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            try:
                await test_1_calculate_with_birth_data(client)
                await test_2_calculate_with_legacy_input(client)
                await test_3_sarvashtakavarga_only(client)
                await test_4_bhinna_ashtakavarga_jupiter(client)
                await test_5_bhinna_all_planets(client)
                await test_6_transit_predictions(client)
                await test_7_invalid_input_validation(client)
                
                print("\n" + "="*70)
                print("🎉 ALL 7 TESTS PASSED - ASHTAKAVARGA COMPLETE!")
                print("="*70)
                print("\n✨ Module Status: 100% Self-Contained")
                print("✨ Backward Compatibility: ✓")
                print("✨ API Version: 3.0.0")
                print("✨ Endpoints Tested: 4/4")
                print("✨ Input Methods: 2/2 (birth_data + legacy)")
                print("\n")
                
            except AssertionError as e:
                print(f"\n❌ TEST FAILED: {e}")
                raise
    
    asyncio.run(run_all_tests())
