"""
Unit Tests for Nadi Astrology Module

Tests cover:
- Amsha calculations (150 and 249 divisions)
- Karmic theme interpretation
- Special amsha detection (Kalpavriksha, Raja Yoga, Moksha, etc.)
- Compatibility analysis
- Theme categories and groupings
- Nadi service orchestration
- Nadi data models validation
"""

import pytest
from typing import Dict

from src.vedic.nadi.nadi_calculator import NadiCalculator
from src.vedic.nadi.nadi_themes import NADI_THEMES, get_theme_interpretation as get_theme_by_number
from src.services.nadi_service import NadiService
from src.models.nadi_models import (
    NadiChartRequest,
    NadiAmshaQueryRequest,
    NadiThemeQueryRequest,
    NadiCategoryQueryRequest,
    NadiCompatibilityRequest,
)


# ============= TEST FIXTURES =============

@pytest.fixture
def sample_longitude_basic():
    """Basic sample longitude for testing."""
    return 123.456  # 3° Leo 27' 21.6"


@pytest.fixture
def sample_longitude_boundary_start():
    """Longitude at zodiac start."""
    return 0.0


@pytest.fixture
def sample_longitude_boundary_end():
    """Longitude near zodiac end."""
    return 359.5


@pytest.fixture
def sample_planet_positions():
    """Sample planetary positions for chart analysis."""
    return {
        'Sun': 120.0,      # 0° Leo
        'Moon': 45.0,      # 15° Taurus
        'Mars': 180.0,     # 0° Libra
        'Mercury': 125.0,  # 5° Leo
        'Jupiter': 240.0,  # 0° Sagittarius
        'Venus': 90.0,     # 0° Cancer
        'Saturn': 300.0,   # 0° Aquarius
        'Rahu': 150.0,     # 0° Virgo
        'Ketu': 330.0,     # 0° Pisces
    }


@pytest.fixture
def nadi_calculator_150():
    """Initialize Nadi calculator with 150 divisions."""
    return NadiCalculator(division=150)


@pytest.fixture
def nadi_calculator_249():
    """Initialize Nadi calculator with 249 divisions."""
    return NadiCalculator(division=249)


# ============= NADI CALCULATOR TESTS =============

class TestNadiCalculator:
    """Test Nadi Calculator functionality."""
    
    def test_calculate_amsha_150_basic(self, nadi_calculator_150, sample_longitude_basic):
        """Test basic 150-fold amsha calculation."""
        result = nadi_calculator_150.calculate_amsha(sample_longitude_basic)
        
        assert result is not None
        assert 'amsha_number' in result
        assert 'theme_number' in result
        assert 'amsha_degree_span' in result
        assert 'special_flags' in result
        
        # Validate amsha number range
        assert 1 <= result['amsha_number'] <= 150
        assert 1 <= result['theme_number'] <= 150
        
        # Validate degree span
        assert result['amsha_degree_span'] == 2.4
    
    def test_calculate_amsha_249_basic(self, nadi_calculator_249, sample_longitude_basic):
        """Test basic 249-fold amsha calculation."""
        result = nadi_calculator_249.calculate_amsha(sample_longitude_basic)
        
        assert result is not None
        assert 'amsha_number' in result
        assert 'theme_number' in result
        
        # Validate amsha number range
        assert 1 <= result['amsha_number'] <= 249
        assert 1 <= result['theme_number'] <= 150  # Theme is still mapped to 150
        
        # Validate degree span (approximately 1.446°)
        assert 1.4 < result['amsha_degree_span'] < 1.5
    
    def test_amsha_boundary_conditions(self, nadi_calculator_150):
        """Test amsha calculation at boundary conditions."""
        # Test at 0 degrees
        result_0 = nadi_calculator_150.calculate_amsha(0.0)
        assert result_0 is not None
        assert result_0['amsha_number'] == 1
        
        # Test at 359.5 degrees
        result_359 = nadi_calculator_150.calculate_amsha(359.5)
        assert result_359 is not None
        assert result_359['amsha_number'] == 150
        
        # Test at sign boundary (30 degrees)
        result_30 = nadi_calculator_150.calculate_amsha(30.0)
        assert result_30 is not None
        assert 1 <= result_30['amsha_number'] <= 150
    
    def test_amsha_invalid_input(self, nadi_calculator_150):
        """Test amsha calculation with invalid input."""
        with pytest.raises(ValueError):
            nadi_calculator_150.calculate_amsha(-10.0)  # Negative
        
        with pytest.raises(ValueError):
            nadi_calculator_150.calculate_amsha(360.5)  # > 360
    
    def test_amsha_consistency_across_zodiac(self, nadi_calculator_150):
        """Test amsha consistency across entire zodiac."""
        # Test every 10 degrees
        for i in range(36):
            longitude = i * 10.0
            result = nadi_calculator_150.calculate_amsha(longitude)
            
            assert result is not None
            assert 1 <= result['amsha_number'] <= 150
            assert 1 <= result['theme_number'] <= 150
    
    def test_get_karmic_theme(self, nadi_calculator_150, sample_longitude_basic):
        """Test karmic theme retrieval."""
        result = nadi_calculator_150.get_karmic_theme(sample_longitude_basic)
        
        assert result is not None
        assert 'amsha_info' in result
        assert 'theme_info' in result
        
        theme = result['theme_info']
        assert 'theme_number' in theme
        assert 'title' in theme
        assert 'description' in theme
        assert 'category' in theme
        assert 'positive_aspects' in theme
        assert 'challenges' in theme
    
    def test_special_flags_detection(self, nadi_calculator_150):
        """Test special amsha flag detection."""
        # Test multiple longitudes to find special amshas
        special_found = False
        
        for i in range(360):
            result = nadi_calculator_150.calculate_amsha(float(i))
            if result['special_flags']:
                special_found = True
                flags = result['special_flags']
                
                # Validate flag types
                valid_flags = ['kalpavriksha', 'raja_yoga', 'moksha', 
                              'pushkara', 'amrita']
                for flag in flags:
                    assert flag in valid_flags
        
        # At least some special amshas should exist
        assert special_found
    
    def test_theme_strength_calculation(self, nadi_calculator_150):
        """Test theme strength calculation."""
        # Test various positions
        positions = [0.0, 90.0, 180.0, 270.0]
        
        for pos in positions:
            result = nadi_calculator_150.get_karmic_theme(pos)
            theme_strength = result.get('theme_strength', 0)
            
            # Strength should be 1-5
            assert 1 <= theme_strength <= 5
    
    def test_compatibility_analysis(self, nadi_calculator_150):
        """Test amsha compatibility analysis."""
        lon1 = 45.0   # Taurus
        lon2 = 225.0  # Scorpio (opposite)
        
        result = nadi_calculator_150.analyze_compatibility(lon1, lon2)
        
        assert result is not None
        assert 'amsha1' in result
        assert 'amsha2' in result
        assert 'compatibility_score' in result
        assert 'reasoning' in result
        
        # Score should be 0-100
        assert 0 <= result['compatibility_score'] <= 100
    
    def test_division_switching(self):
        """Test switching between 150 and 249 divisions."""
        calc_150 = NadiCalculator(division=150)
        calc_249 = NadiCalculator(division=249)
        
        longitude = 123.456
        
        result_150 = calc_150.calculate_amsha(longitude)
        result_249 = calc_249.calculate_amsha(longitude)
        
        # Different amsha numbers expected
        assert result_150['amsha_number'] != result_249['amsha_number']
        
        # But theme might be same or different
        assert 1 <= result_150['theme_number'] <= 150
        assert 1 <= result_249['theme_number'] <= 150


# ============= NADI THEMES TESTS =============

class TestNadiThemes:
    """Test Nadi themes data structure."""
    
    def test_themes_completeness(self):
        """Test that all 150 themes are defined."""
        assert len(NADI_THEMES) == 150
        
        # Check all theme numbers 1-150 exist
        theme_numbers = [theme['theme_number'] for theme in NADI_THEMES]
        assert set(theme_numbers) == set(range(1, 151))
    
    def test_theme_structure(self):
        """Test that each theme has required fields."""
        required_fields = [
            'theme_number', 'title', 'description', 'category',
            'positive_aspects', 'challenges', 'remedies'
        ]
        
        for theme in NADI_THEMES:
            for field in required_fields:
                assert field in theme, f"Theme {theme['theme_number']} missing {field}"
    
    def test_theme_categories(self):
        """Test theme category distribution."""
        valid_categories = [
            'Spiritual Evolution',
            'Material Foundations',
            'Relationships & Connections',
            'Knowledge & Wisdom',
            'Action & Karma',
            'Transformation & Growth',
            'Service & Dharma',
            'Completion & Liberation'
        ]
        
        for theme in NADI_THEMES:
            assert theme['category'] in valid_categories
        
        # Check category distribution (roughly 18-20 themes per category)
        from collections import Counter
        category_counts = Counter(theme['category'] for theme in NADI_THEMES)
        
        for category, count in category_counts.items():
            assert 10 <= count <= 25, f"Category {category} has unusual count: {count}"
    
    def test_get_theme_by_number_valid(self):
        """Test retrieving theme by valid number."""
        theme = get_theme_by_number(1)
        assert theme is not None
        assert theme['theme_number'] == 1
        
        theme_150 = get_theme_by_number(150)
        assert theme_150 is not None
        assert theme_150['theme_number'] == 150
    
    def test_get_theme_by_number_invalid(self):
        """Test retrieving theme by invalid number."""
        with pytest.raises(ValueError):
            get_theme_by_number(0)
        
        with pytest.raises(ValueError):
            get_theme_by_number(151)
        
        with pytest.raises(ValueError):
            get_theme_by_number(-1)
    
    def test_special_amsha_themes(self):
        """Test that special amshas are properly marked."""
        special_types = ['kalpavriksha', 'raja_yoga', 'moksha', 
                        'pushkara', 'amrita']
        
        themes_with_special = [
            theme for theme in NADI_THEMES 
            if 'special_amsha' in theme and theme['special_amsha']
        ]
        
        # At least some themes should be marked special
        assert len(themes_with_special) > 0
        
        for theme in themes_with_special:
            assert theme['special_amsha'] in special_types


# ============= NADI SERVICE TESTS =============

class TestNadiService:
    """Test Nadi Service orchestration."""
    
    def test_generate_nadi_analysis_basic(self, sample_planet_positions):
        """Test basic Nadi analysis generation."""
        result = NadiService.generate_nadi_analysis(
            planet_positions=sample_planet_positions,
            division=150
        )
        
        assert result is not None
        assert hasattr(result, 'division')
        assert hasattr(result, 'planetary_amshas')
        assert hasattr(result, 'dominant_themes')
        assert result.division == 150
        
        # Check planetary amshas
        assert len(result.planetary_amshas) == len(sample_planet_positions)
        
        for planet_name in sample_planet_positions.keys():
            assert planet_name in result.planetary_amshas
    
    def test_generate_nadi_analysis_249(self, sample_planet_positions):
        """Test Nadi analysis with 249 divisions."""
        result = NadiService.generate_nadi_analysis(
            planet_positions=sample_planet_positions,
            division=249
        )
        
        assert result is not None
        assert result.division == 249
        
        # All amshas should be valid for 249 system
        for planet_data in result.planetary_amshas.values():
            assert 1 <= planet_data.amsha_number <= 249
    
    def test_dominant_themes_analysis(self, sample_planet_positions):
        """Test dominant themes identification."""
        result = NadiService.generate_nadi_analysis(
            planet_positions=sample_planet_positions,
            division=150,
            include_dominant_themes=True,
            top_themes_count=5
        )
        
        assert result is not None
        assert hasattr(result, 'dominant_themes')
        
        if result.dominant_themes:
            # Should have up to 5 dominant themes
            assert len(result.dominant_themes) <= 5
            
            for theme in result.dominant_themes:
                assert 'theme_number' in theme
                assert 'frequency' in theme
                assert theme['frequency'] > 0
    
    def test_spiritual_indicators(self, sample_planet_positions):
        """Test spiritual indicators detection."""
        result = NadiService.generate_nadi_analysis(
            planet_positions=sample_planet_positions,
            division=150
        )
        
        assert result is not None
        assert hasattr(result, 'indicators')
        
        indicators = result.indicators
        assert 'spiritual' in indicators
        
        spiritual = indicators['spiritual']
        # Should have count and list of planets
        assert isinstance(spiritual, dict)
    
    def test_material_indicators(self, sample_planet_positions):
        """Test material indicators detection."""
        result = NadiService.generate_nadi_analysis(
            planet_positions=sample_planet_positions,
            division=150
        )
        
        assert result is not None
        indicators = result.indicators
        assert 'material' in indicators
    
    def test_relationship_indicators(self, sample_planet_positions):
        """Test relationship indicators detection."""
        result = NadiService.generate_nadi_analysis(
            planet_positions=sample_planet_positions,
            division=150
        )
        
        assert result is not None
        indicators = result.indicators
        assert 'relationships' in indicators
    
    def test_query_amsha(self):
        """Test amsha query functionality."""
        longitude = 123.456
        result = NadiService.query_amsha(longitude, division=150)
        
        assert result is not None
        assert hasattr(result, 'amsha_number')
        assert hasattr(result, 'theme_number')
        assert hasattr(result, 'theme_title')
        
        assert 1 <= result.amsha_number <= 150
        assert 1 <= result.theme_number <= 150
    
    def test_get_theme_info(self):
        """Test theme information retrieval."""
        theme_number = 7
        result = NadiService.get_theme_info(theme_number)
        
        assert result is not None
        assert hasattr(result, 'theme_number')
        assert hasattr(result, 'title')
        assert hasattr(result, 'description')
        assert hasattr(result, 'category')
        assert result.theme_number == theme_number
    
    def test_get_category_themes(self):
        """Test category themes retrieval."""
        category = 'Spiritual Evolution'
        result = NadiService.get_category_themes(category)
        
        assert result is not None
        assert hasattr(result, 'category')
        assert hasattr(result, 'themes')
        assert result.category == category
        
        # Spiritual Evolution should have themes 1-20
        assert len(result.themes) >= 10
    
    def test_analyze_compatibility(self):
        """Test compatibility analysis."""
        lon1 = 45.0
        lon2 = 135.0
        
        result = NadiService.analyze_compatibility(lon1, lon2, division=150)
        
        assert result is not None
        assert hasattr(result, 'planet1_amsha')
        assert hasattr(result, 'planet2_amsha')
        assert hasattr(result, 'compatibility_score')
        assert hasattr(result, 'compatibility_level')
        assert hasattr(result, 'reasoning')
        
        # Score should be 0-100
        assert 0 <= result.compatibility_score <= 100
        
        # Level should be valid
        valid_levels = ['Poor', 'Below Average', 'Average', 'Good', 'Excellent']
        assert result.compatibility_level in valid_levels
    
    def test_get_special_amshas_info(self):
        """Test special amshas information retrieval."""
        result = NadiService.get_special_amshas_info()
        
        assert result is not None
        assert isinstance(result, list)
        
        # Should have 5 special amsha types
        assert len(result) == 5
        
        special_names = [sa['name'] for sa in result]
        expected_names = ['Kalpavriksha', 'Raja Yoga', 'Moksha', 
                         'Pushkara', 'Amrita']
        
        for name in expected_names:
            assert name in special_names


# ============= NADI MODELS TESTS =============

class TestNadiModels:
    """Test Nadi Pydantic models."""
    
    def test_nadi_chart_request_valid(self):
        """Test valid Nadi chart request."""
        request = NadiChartRequest(
            birth_datetime="2024-01-15T10:30:00",
            latitude=28.6139,
            longitude=77.2090,
            timezone="Asia/Kolkata",
            location_name="New Delhi",
            name="Test Person",
            division=150
        )
        
        assert request.birth_datetime == "2024-01-15T10:30:00"
        assert request.latitude == 28.6139
        assert request.name == "Test Person"
        assert request.division == 150
    
    def test_nadi_chart_request_defaults(self):
        """Test Nadi chart request defaults."""
        request = NadiChartRequest(
            birth_datetime="2024-01-15T10:30:00",
            latitude=28.6139,
            longitude=77.2090,
            timezone="Asia/Kolkata",
            location_name="New Delhi"
        )
        
        assert request.name == "Native"
        assert request.division == 150
        assert request.include_dominant_themes is True
        assert request.top_themes_count == 5
    
    def test_nadi_chart_request_249_division(self):
        """Test Nadi chart request with 249 divisions."""
        request = NadiChartRequest(
            birth_datetime="2024-01-15T10:30:00",
            latitude=28.6139,
            longitude=77.2090,
            timezone="Asia/Kolkata",
            location_name="New Delhi",
            division=249
        )
        
        assert request.division == 249
    
    def test_nadi_amsha_query_request_valid(self):
        """Test valid Nadi amsha query request."""
        request = NadiAmshaQueryRequest(
            longitude=123.456,
            division=150
        )
        
        assert request.longitude == 123.456
        assert request.division == 150
    
    def test_nadi_theme_query_request_valid(self):
        """Test valid Nadi theme query request."""
        request = NadiThemeQueryRequest(theme_number=42)
        
        assert request.theme_number == 42
    
    def test_nadi_category_query_request_valid(self):
        """Test valid Nadi category query request."""
        request = NadiCategoryQueryRequest(
            category='Spiritual Evolution'
        )
        
        assert request.category == 'Spiritual Evolution'
    
    def test_nadi_compatibility_request_valid(self):
        """Test valid Nadi compatibility request."""
        request = NadiCompatibilityRequest(
            planet1_longitude=45.0,
            planet2_longitude=135.0,
            division=150
        )
        
        assert request.planet1_longitude == 45.0
        assert request.planet2_longitude == 135.0
        assert request.division == 150


# ============= INTEGRATION TESTS =============

class TestNadiIntegration:
    """Integration tests for Nadi module."""
    
    def test_full_nadi_workflow(self, sample_planet_positions):
        """Test complete Nadi analysis workflow."""
        # Step 1: Generate complete analysis
        analysis = NadiService.generate_nadi_analysis(
            planet_positions=sample_planet_positions,
            division=150,
            include_dominant_themes=True
        )
        
        assert analysis is not None
        
        # Step 2: Query specific amsha
        sun_longitude = sample_planet_positions['Sun']
        amsha_info = NadiService.query_amsha(sun_longitude, division=150)
        
        assert amsha_info is not None
        
        # Step 3: Get theme details
        theme_info = NadiService.get_theme_info(amsha_info.theme_number)
        
        assert theme_info is not None
        
        # Step 4: Analyze compatibility between planets
        venus_lon = sample_planet_positions['Venus']
        mars_lon = sample_planet_positions['Mars']
        
        compatibility = NadiService.analyze_compatibility(
            venus_lon, mars_lon, division=150
        )
        
        assert compatibility is not None
        assert compatibility.compatibility_score >= 0
    
    def test_nadi_with_special_amshas(self):
        """Test Nadi analysis identifying special amshas."""
        # Create positions that might have special amshas
        positions = {
            'Sun': float(i * 30) for i in range(9)
        }
        positions['Sun'] = 0.0
        
        # Test multiple positions to find special amshas
        special_found = False
        
        for i in range(150):
            lon = i * 2.4  # Test each amsha
            amsha_info = NadiService.query_amsha(lon, division=150)
            
            if amsha_info.special_flags:
                special_found = True
                assert len(amsha_info.special_flags) > 0
        
        # At least some special amshas should exist
        assert special_found
    
    def test_nadi_category_analysis(self):
        """Test analysis of all categories."""
        categories = [
            'Spiritual Evolution',
            'Material Foundations',
            'Relationships & Connections',
            'Knowledge & Wisdom',
            'Action & Karma',
            'Transformation & Growth',
            'Service & Dharma',
            'Completion & Liberation'
        ]
        
        for category in categories:
            category_info = NadiService.get_category_themes(category)
            
            assert category_info is not None
            assert len(category_info.themes) > 0
            
            # All themes should belong to the category
            for theme in category_info.themes:
                assert theme.category == category


# ============= PERFORMANCE TESTS =============

class TestNadiPerformance:
    """Performance tests for Nadi calculations."""
    
    def test_amsha_calculation_performance(self, nadi_calculator_150):
        """Test amsha calculation performance."""
        import time
        
        # Calculate 360 amshas (1° intervals)
        start_time = time.time()
        for i in range(360):
            nadi_calculator_150.calculate_amsha(float(i))
        end_time = time.time()
        
        elapsed = end_time - start_time
        # Should complete quickly (< 1 second)
        assert elapsed < 1.0
    
    def test_full_chart_analysis_performance(self, sample_planet_positions):
        """Test full chart analysis performance."""
        import time
        
        start_time = time.time()
        NadiService.generate_nadi_analysis(
            planet_positions=sample_planet_positions,
            division=150,
            include_dominant_themes=True
        )
        end_time = time.time()
        
        elapsed = end_time - start_time
        # Full analysis should be fast (< 0.5 seconds)
        assert elapsed < 0.5
    
    def test_249_division_performance(self, sample_planet_positions):
        """Test 249 division performance."""
        import time
        
        start_time = time.time()
        NadiService.generate_nadi_analysis(
            planet_positions=sample_planet_positions,
            division=249,
            include_dominant_themes=True
        )
        end_time = time.time()
        
        elapsed = end_time - start_time
        # Should still be fast even with finer divisions
        assert elapsed < 0.5


# ============= EDGE CASES TESTS =============

class TestNadiEdgeCases:
    """Test edge cases and error handling."""
    
    def test_invalid_division(self):
        """Test invalid division values."""
        with pytest.raises(ValueError):
            NadiCalculator(division=100)  # Invalid division
        
        with pytest.raises(ValueError):
            NadiCalculator(division=250)  # Invalid division
    
    def test_empty_planet_positions(self):
        """Test with empty planet positions."""
        with pytest.raises(ValueError):
            NadiService.generate_nadi_analysis(
                planet_positions={},
                division=150
            )
    
    def test_invalid_category_name(self):
        """Test with invalid category name."""
        with pytest.raises(ValueError):
            NadiService.get_category_themes('Invalid Category')
    
    def test_compatibility_same_position(self):
        """Test compatibility of same position."""
        result = NadiService.analyze_compatibility(45.0, 45.0, division=150)
        
        assert result is not None
        # Same position should have high compatibility
        assert result.compatibility_score >= 80


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
