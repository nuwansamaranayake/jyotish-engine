"""
Integration Test for KP and Nadi Astrology Modules

Verifies that the modules can be imported and basic functionality works.
"""

import pytest
from datetime import datetime


def test_kp_imports():
    """Test that KP modules can be imported."""
    try:
        from src.vedic.kp.kp_calculator import KPSubLordCalculator
        from src.vedic.kp.kp_houses import KPHouseCalculator
        from src.vedic.kp.kp_significations import KPSignificatorEngine
        from src.services.kp_service import KPService
        from src.models.kp_models import KPChartRequest
        assert True
    except ImportError as e:
        pytest.fail(f"Failed to import KP modules: {e}")


def test_nadi_imports():
    """Test that Nadi modules can be imported."""
    try:
        from src.vedic.nadi.nadi_calculator import NadiCalculator
        from src.vedic.nadi.nadi_themes import NADI_THEMES, get_theme_interpretation
        from src.services.nadi_service import NadiService
        from src.models.nadi_models import NadiChartRequest
        assert True
    except ImportError as e:
        pytest.fail(f"Failed to import Nadi modules: {e}")


def test_kp_basic_functionality():
    """Test basic KP calculator functionality."""
    from src.vedic.kp.kp_calculator import KPSubLordCalculator
    
    calculator = KPSubLordCalculator()
    
    # Test sub-lord calculation for a sample longitude
    longitude = 123.456
    result = calculator.calculate_sublord(longitude)
    
    assert result is not None
    assert hasattr(result, 'sublord')
    assert hasattr(result, 'star_lord')
    assert hasattr(result, 'sign_lord')
    
    print(f"✓ KP SubLord for {longitude}°: {result.sublord}")


def test_nadi_basic_functionality():
    """Test basic Nadi calculator functionality."""
    from src.vedic.nadi.nadi_calculator import NadiCalculator
    
    calculator = NadiCalculator(division=150)
    
    # Test amsha calculation for a sample longitude
    longitude = 123.456
    result = calculator.calculate_amsha(longitude)
    
    assert result is not None
    assert hasattr(result, 'amsha_number')
    assert hasattr(result, 'theme_number')
    assert 1 <= result.amsha_number <= 150
    assert 1 <= result.theme_number <= 150
    
    print(f"✓ Nadi Amsha for {longitude}°: Amsha #{result.amsha_number}, Theme #{result.theme_number}")


def test_kp_service():
    """Test KP service functionality."""
    from src.services.kp_service import KPService
    
    # Sample planet positions
    planet_positions = {
        'Sun': 120.0,
        'Moon': 45.0,
        'Mars': 180.0,
    }
    
    # Sample cusps
    cusps = {i: i * 30.0 for i in range(1, 13)}
    
    # Test service can process data
    try:
        result = KPService.generate_kp_analysis(
            planet_positions,
            cusps,
            datetime(2024, 1, 15, 10, 30, 0)
        )
        
        assert result is not None
        assert hasattr(result, 'planet_sub_lords')
        assert hasattr(result, 'cusp_sub_lords')
        
        print(f"✓ KP Service generated analysis for {len(planet_positions)} planets")
    except Exception as e:
        pytest.fail(f"KP Service failed: {e}")


def test_nadi_service():
    """Test Nadi service functionality."""
    from src.services.nadi_service import NadiService
    
    # Sample planet positions
    planet_positions = {
        'Sun': 120.0,
        'Moon': 45.0,
        'Mars': 180.0,
    }
    
    # Test service can process data
    try:
        result = NadiService.generate_nadi_analysis(
            planet_positions,
            division=150
        )
        
        assert result is not None
        assert hasattr(result, 'planetary_amshas')
        assert hasattr(result, 'division')
        assert result.division == 150
        
        print(f"✓ Nadi Service generated analysis for {len(planet_positions)} planets")
    except Exception as e:
        pytest.fail(f"Nadi Service failed: {e}")


def test_nadi_themes_complete():
    """Test that all 150 Nadi themes exist."""
    from src.vedic.nadi.nadi_themes import NADI_THEMES
    
    assert len(NADI_THEMES) == 150, f"Expected 150 themes, got {len(NADI_THEMES)}"
    
    # Verify all theme numbers 1-150 exist
    theme_numbers = [theme['theme_number'] for theme in NADI_THEMES]
    assert set(theme_numbers) == set(range(1, 151))
    
    print(f"✓ All 150 Nadi themes are defined")


def test_kp_nadi_api_endpoints_registered():
    """Test that KP and Nadi API endpoints are registered."""
    from src.main import app
    
    routes = [route.path for route in app.routes]
    
    # Check KP endpoints
    assert any('/kp' in route for route in routes), "KP endpoints not registered"
    
    # Check Nadi endpoints
    assert any('/nadi' in route for route in routes), "Nadi endpoints not registered"
    
    print(f"✓ KP and Nadi API endpoints are registered")
    print(f"  Total routes: {len(routes)}")


if __name__ == '__main__':
    pytest.main([__file__, '-v', '-s'])
