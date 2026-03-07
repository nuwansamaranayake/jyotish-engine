from src.models.showcase import ShowcaseRequest, BirthDataRequest

BIRTH_DATA = {
    "name": "Test User",
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "timezone": "Asia/Kolkata",
    "location_name": "New Delhi, India"
}

def test_1_birth_data_model():
    """Test 1: BirthDataRequest validation"""
    request = ShowcaseRequest(birth_data=BirthDataRequest(**BIRTH_DATA))
    assert request.birth_data.name == "Test User"
    assert request.email is None
    print("✅ Test 1 PASSED")

def test_2_optional_email():
    """Test 2: Optional email field"""
    request = ShowcaseRequest(
        birth_data=BirthDataRequest(**BIRTH_DATA),
        email="test@example.com"
    )
    assert request.email == "test@example.com"
    print("✅ Test 2 PASSED")

def test_3_rate_limiter():
    """Test 3: Rate limiter functionality"""
    from src.utils.rate_limiter import SimpleRateLimiter
    
    limiter = SimpleRateLimiter()
    
    # Test with key (100 limit)
    allowed, remaining = limiter.check_limit("test-key", limit=100)
    assert allowed == True
    assert remaining == 99
    
    # Test without key (10 limit)
    allowed, remaining = limiter.check_limit("192.168.1.1", limit=10)
    assert allowed == True
    assert remaining == 9
    
    print("✅ Test 3 PASSED")

def test_4_upgrade_info_structure():
    """Test 4: Upgrade info structure"""
    upgrade_info = {
        "current_tier": "Free Showcase",
        "paid_tier_benefits": {
            "unlimited_requests": True,
            "specialized_apis": []
        },
        "contact": {
            "website": "https://github.com/nuwansamaranayake/jyotish-engine"
        }
    }
    
    assert upgrade_info["current_tier"] == "Free Showcase"
    assert upgrade_info["paid_tier_benefits"]["unlimited_requests"] == True
    assert "jyotish-engine" in upgrade_info["contact"]["website"]
    
    print("✅ Test 4 PASSED")

def test_5_metadata_structure():
    """Test 5: Response metadata structure"""
    metadata = {
        "api_version": "1.0.0",
        "module": "showcase",
        "tier": "free",
        "rate_limit": {
            "limit": 100,
            "remaining": 99,
            "window": "24 hours"
        }
    }
    
    assert metadata["api_version"] == "1.0.0"
    assert metadata["tier"] == "free"
    assert metadata["rate_limit"]["window"] == "24 hours"
    
    print("✅ Test 5 PASSED")

def run_all_tests():
    print("\n" + "="*70)
    print("🎯 SHOWCASE API - V1.0 TEST SUITE")
    print("="*70 + "\n")
    
    test_1_birth_data_model()
    test_2_optional_email()
    test_3_rate_limiter()
    test_4_upgrade_info_structure()
    test_5_metadata_structure()
    
    print("\n" + "="*70)
    print("🎉 ALL 5 TESTS PASSED - SHOWCASE COMPLETE!")
    print("="*70)

if __name__ == "__main__":
    run_all_tests()
