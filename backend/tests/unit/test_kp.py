"""
Unit Tests for KP Astrology Module

Tests cover:
- Sub-lord calculations with KP subdivisions
- Cusp calculations with sub-lords
- Planetary significance detection
- Ruling planets calculations
- KP service orchestration
- KP data models validation
"""

import pytest
from datetime import datetime

from src.vedic.kp.kp_calculator import KPSubLordCalculator
# from src.vedic.kp.cusp_calculator import CuspCalculator
from src.vedic.kp.kp_significations import KPSignificatorEngine as SignificanceCalculator
# from src.vedic.kp.ruling_planets import RulingPlanetsCalculator
from src.services.kp_service import KPService
# from src.models.kp_models import (
#     KPChartRequest,
#     KPCuspRequest,
#     KPSignificanceRequest,
#     KPRulingPlanetsRequest,
# )


# ============= TEST FIXTURES =============

@pytest.fixture
def sample_planet_longitude():
    """Sample planet longitude for testing."""
    return 123.456  # 3° Leo 27' 21.6"


@pytest.fixture
def sample_cusps():
    """Sample cusp longitudes for testing."""
    return {
        1: 45.0,   # 15° Taurus
        2: 75.0,   # 15° Gemini
        3: 105.0,  # 15° Cancer
        4: 135.0,  # 15° Leo
        5: 165.0,  # 15° Virgo
        6: 195.0,  # 15° Libra
        7: 225.0,  # 15° Scorpio
        8: 255.0,  # 15° Sagittarius
        9: 285.0,  # 15° Capricorn
        10: 315.0, # 15° Aquarius
        11: 345.0, # 15° Pisces
        12: 15.0,  # 15° Aries
    }


@pytest.fixture
def sample_planet_positions():
    """Sample planetary positions for testing."""
    return {
        'Sun': 120.0,
        'Moon': 45.0,
        'Mars': 180.0,
        'Mercury': 125.0,
        'Jupiter': 240.0,
        'Venus': 90.0,
        'Saturn': 300.0,
        'Rahu': 150.0,
        'Ketu': 330.0,
    }


@pytest.fixture
def kp_calculator():
    """Initialize KP calculator."""
    return KPSubLordCalculator()


@pytest.fixture
def cusp_calculator():
    """Initialize cusp calculator."""
    return KPSubLordCalculator()


@pytest.fixture
def significance_calculator():
    """Initialize significance calculator."""
    return SignificanceCalculator()


# @pytest.fixture
# def ruling_planets_calculator():
#     """Initialize ruling planets calculator."""
#     return RulingPlanetsCalculator()


# ============= KP CALCULATOR TESTS =============

class TestKPCalculator:
    """Test KP Calculator functionality."""
    
    def test_calculate_sub_lord_basic(self, kp_calculator, sample_planet_longitude):
        """Test basic sub-lord calculation."""
        result = kp_calculator.get_sub_lord(sample_planet_longitude)
        
        assert result is not None
        assert result.sub_lord is not None
        assert result.star_lord is not None
        
        # Verify sub-lord is valid planet
        valid_planets = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 
                        'Venus', 'Saturn', 'Rahu', 'Ketu']
        assert result.sub_lord in valid_planets
        assert result.star_lord in valid_planets
    
    def test_calculate_sub_lord_boundary_conditions(self, kp_calculator):
        """Test sub-lord calculation at boundary conditions."""
        # Test at 0 degrees
        result_0 = kp_calculator.calculate_sub_lord(0.0)
        assert result_0 is not None
        
        # Test at 359.99 degrees
        result_359 = kp_calculator.calculate_sub_lord(359.99)
        assert result_359 is not None
        
        # Test at sign boundary (30 degrees)
        result_30 = kp_calculator.calculate_sub_lord(30.0)
        assert result_30 is not None
    
    def test_calculate_sub_lord_invalid_input(self, kp_calculator):
        """Test sub-lord calculation with invalid input."""
        with pytest.raises(ValueError):
            kp_calculator.calculate_sub_lord(-10.0)  # Negative longitude
        
        with pytest.raises(ValueError):
            kp_calculator.calculate_sub_lord(360.5)  # > 360
    
    def test_kp_subdivision_consistency(self, kp_calculator):
        """Test KP subdivision consistency across zodiac."""
        # Test every 5 degrees
        for i in range(72):
            longitude = i * 5.0
            result = kp_calculator.calculate_sub_lord(longitude)
            
            assert result is not None
            assert 0 <= result['kp_position']['sub_sub_index'] < 9
            assert 0 <= result['kp_position']['star_index'] < 27
    
    def test_sub_lord_precision(self, kp_calculator):
        """Test sub-lord calculation precision."""
        # Close longitudes should have same sub-lord
        lon1 = 123.456
        lon2 = 123.457
        
        result1 = kp_calculator.calculate_sub_lord(lon1)
        result2 = kp_calculator.calculate_sub_lord(lon2)
        
        # Very close positions should have same sub-lords
        assert result1['sub_lord'] == result2['sub_lord']
    
    def test_complete_chart_analysis(self, kp_calculator, sample_planet_positions):
        """Test complete KP chart analysis."""
        result = kp_calculator.analyze_chart(sample_planet_positions)
        
        assert result is not None
        assert len(result) == len(sample_planet_positions)
        
        for planet, data in result.items():
            assert 'sub_lord' in data
            assert 'star_lord' in data
            assert 'sign_lord' in data


# ============= CUSP CALCULATOR TESTS =============

class TestCuspCalculator:
    """Test Cusp Calculator functionality."""
    
    def test_calculate_cusp_sub_lord(self, cusp_calculator):
        """Test cusp sub-lord calculation."""
        cusp_longitude = 45.0  # 15° Taurus
        
        # Uses get_sub_lord internally
        result = cusp_calculator.get_sub_lord(cusp_longitude)
        
        assert result is not None
        assert result.sub_lord is not None
        assert result.star_lord is not None
    
    def test_calculate_all_cusps(self, cusp_calculator, sample_cusps):
        """Test calculation for all 12 cusps."""
        result = cusp_calculator.calculate_all_cusps(sample_cusps)
        
        assert result is not None
        assert len(result) == 12
        
        for house_num in range(1, 13):
            assert house_num in result
            assert 'sub_lord' in result[house_num]
            assert 'star_lord' in result[house_num]
            assert 'sign_lord' in result[house_num]
    
    def test_cusp_sub_lord_sequence(self, cusp_calculator):
        """Test sub-lord changes across cusp sequence."""
        # Test cusps at equal intervals
        cusps = {i: i * 30.0 for i in range(1, 13)}
        result = cusp_calculator.calculate_all_cusps(cusps)
        
        # All cusps should have valid sub-lords
        sub_lords = [result[i]['sub_lord'] for i in range(1, 13)]
        assert len(sub_lords) == 12
        assert all(sl is not None for sl in sub_lords)
    
    def test_cusp_invalid_input(self, cusp_calculator):
        """Test cusp calculation with invalid input."""
        with pytest.raises(ValueError):
            cusp_calculator.calculate_cusp_sub_lord(-5.0)
        
        with pytest.raises(ValueError):
            cusp_calculator.calculate_cusp_sub_lord(365.0)


# ============= SIGNIFICANCE CALCULATOR TESTS =============

class TestSignificanceCalculator:
    """Test Significance Calculator functionality."""
    
    def test_planet_significance_basic(self, significance_calculator, 
                                       sample_planet_positions, sample_cusps):
        """Test basic planet significance calculation."""
        result = significance_calculator.calculate_planet_significance(
            planet='Sun',
            planet_longitude=sample_planet_positions['Sun'],
            cusps=sample_cusps,
            all_planets=sample_planet_positions
        )
        
        assert result is not None
        assert 'planet' in result
        assert 'houses_owned' in result
        assert 'houses_occupied' in result
        assert 'house_cusps_ruled' in result
        assert result['planet'] == 'Sun'
        
        # Sun owns one sign (Leo - 5)
        assert len(result['houses_owned']) > 0
    
    def test_all_planets_significance(self, significance_calculator,
                                      sample_planet_positions, sample_cusps):
        """Test significance calculation for all planets."""
        result = significance_calculator.calculate_all_planets_significance(
            sample_planet_positions,
            sample_cusps
        )
        
        assert result is not None
        assert len(result) == len(sample_planet_positions)
        
        for planet_name in sample_planet_positions.keys():
            assert planet_name in result
            assert 'houses_owned' in result[planet_name]
    
    def test_house_significators(self, significance_calculator,
                                  sample_planet_positions, sample_cusps):
        """Test house significators calculation."""
        house_num = 5  # 5th house
        
        result = significance_calculator.get_house_significators(
            house_num,
            sample_planet_positions,
            sample_cusps
        )
        
        assert result is not None
        assert 'house' in result
        assert 'significators' in result
        assert result['house'] == house_num
        
        # Should have at least some significators
        assert len(result['significators']) > 0
    
    def test_all_houses_significators(self, significance_calculator,
                                       sample_planet_positions, sample_cusps):
        """Test significators for all houses."""
        result = significance_calculator.get_all_houses_significators(
            sample_planet_positions,
            sample_cusps
        )
        
        assert result is not None
        assert len(result) == 12
        
        for house_num in range(1, 13):
            assert house_num in result
            assert 'significators' in result[house_num]
    
    def test_connected_houses(self, significance_calculator):
        """Test connected houses calculation."""
        # Test marriage houses (2, 7, 11)
        result = significance_calculator.get_connected_houses(7)
        
        assert result is not None
        assert 7 in result
        # Connected houses for 7th should include 2nd and 11th
        assert 2 in result or 11 in result


# ============= RULING PLANETS TESTS =============

class TestRulingPlanetsCalculator:
    """Test Ruling Planets Calculator functionality."""
    
    def test_calculate_ruling_planets_basic(self, ruling_planets_calculator):
        """Test basic ruling planets calculation."""
        test_datetime = datetime(2024, 1, 15, 10, 30, 0)
        ascendant = 45.0  # 15° Taurus
        moon = 120.0  # 0° Leo
        
        result = ruling_planets_calculator.calculate_ruling_planets(
            test_datetime,
            ascendant,
            moon
        )
        
        assert result is not None
        assert 'day_lord' in result
        assert 'ascendant_lord' in result
        assert 'ascendant_star_lord' in result
        assert 'ascendant_sub_lord' in result
        assert 'moon_star_lord' in result
        assert 'moon_sub_lord' in result
    
    def test_day_lord_calculation(self, ruling_planets_calculator):
        """Test day lord calculation for each day of week."""
        # Test each day of week
        expected_day_lords = {
            0: 'Moon',     # Monday
            1: 'Mars',     # Tuesday
            2: 'Mercury',  # Wednesday
            3: 'Jupiter',  # Thursday
            4: 'Venus',    # Friday
            5: 'Saturn',   # Saturday
            6: 'Sun',      # Sunday
        }
        
        for day_num, expected_lord in expected_day_lords.items():
            test_date = datetime(2024, 1, 8 + day_num, 12, 0, 0)  # Week starting Monday
            day_lord = ruling_planets_calculator._get_day_lord(test_date)
            assert day_lord == expected_lord
    
    def test_ruling_planets_consistency(self, ruling_planets_calculator):
        """Test ruling planets consistency."""
        test_datetime = datetime(2024, 6, 15, 14, 30, 0)
        ascendant = 90.0
        moon = 180.0
        
        # Calculate multiple times - should be consistent
        result1 = ruling_planets_calculator.calculate_ruling_planets(
            test_datetime, ascendant, moon
        )
        result2 = ruling_planets_calculator.calculate_ruling_planets(
            test_datetime, ascendant, moon
        )
        
        assert result1 == result2


# ============= KP SERVICE TESTS =============

class TestKPService:
    """Test KP Service orchestration."""
    
    def test_generate_kp_analysis(self, sample_planet_positions, sample_cusps):
        """Test complete KP analysis generation."""
        result = KPService.generate_kp_analysis(
            sample_planet_positions,
            sample_cusps,
            datetime(2024, 1, 15, 10, 30, 0)
        )
        
        assert result is not None
        assert hasattr(result, 'planet_sub_lords')
        assert hasattr(result, 'cusp_sub_lords')
        assert hasattr(result, 'house_significators')
        assert hasattr(result, 'ruling_planets')
        
        # Check planet_sub_lords structure
        assert len(result.planet_sub_lords) == len(sample_planet_positions)
        
        # Check cusp_sub_lords structure
        assert len(result.cusp_sub_lords) == 12
        
        # Check house_significators structure
        assert len(result.house_significators) == 12
    
    def test_query_sub_lord(self):
        """Test sub-lord query."""
        longitude = 123.456
        result = KPService.query_sub_lord(longitude)
        
        assert result is not None
        assert hasattr(result, 'sub_lord')
        assert hasattr(result, 'star_lord')
        assert hasattr(result, 'sign_lord')
    
    def test_query_house_significators(self, sample_planet_positions, sample_cusps):
        """Test house significators query."""
        house_num = 7
        result = KPService.query_house_significators(
            house_num,
            sample_planet_positions,
            sample_cusps
        )
        
        assert result is not None
        assert hasattr(result, 'house')
        assert hasattr(result, 'significators')
        assert result.house == house_num
    
    def test_kp_service_error_handling(self):
        """Test KP service error handling."""
        # Invalid longitude
        with pytest.raises(ValueError):
            KPService.query_sub_lord(-10.0)
        
        # Invalid house number
        with pytest.raises(ValueError):
            KPService.query_house_significators(13, {}, {})


# ============= KP MODELS TESTS =============

class TestKPModels:
    """Test KP Pydantic models."""
    
    def test_kp_chart_request_valid(self):
        """Test valid KP chart request."""
        request = KPChartRequest(
            birth_datetime="2024-01-15T10:30:00",
            latitude=28.6139,
            longitude=77.2090,
            timezone="Asia/Kolkata",
            location_name="New Delhi",
            name="Test Person"
        )
        
        assert request.birth_datetime == "2024-01-15T10:30:00"
        assert request.latitude == 28.6139
        assert request.longitude == 77.2090
        assert request.name == "Test Person"
    
    def test_kp_chart_request_defaults(self):
        """Test KP chart request with defaults."""
        request = KPChartRequest(
            birth_datetime="2024-01-15T10:30:00",
            latitude=28.6139,
            longitude=77.2090,
            timezone="Asia/Kolkata",
            location_name="New Delhi"
        )
        
        assert request.name == "Native"
        assert request.include_ruling_planets is True
    
    def test_kp_cusp_request_valid(self):
        """Test valid KP cusp request."""
        request = KPCuspRequest(cusp_longitude=45.0)
        
        assert request.cusp_longitude == 45.0
    
    def test_kp_significance_request_valid(self):
        """Test valid KP significance request."""
        request = KPSignificanceRequest(
            planet_positions={'Sun': 120.0},
            cusps={1: 45.0},
            house=7
        )
        
        assert request.house == 7
        assert 'Sun' in request.planet_positions


# ============= INTEGRATION TESTS =============

class TestKPIntegration:
    """Integration tests for KP module."""
    
    def test_full_kp_workflow(self, sample_planet_positions, sample_cusps):
        """Test complete KP analysis workflow."""
        test_datetime = datetime(2024, 1, 15, 10, 30, 0)
        
        # Step 1: Generate complete KP analysis
        analysis = KPService.generate_kp_analysis(
            sample_planet_positions,
            sample_cusps,
            test_datetime
        )
        
        assert analysis is not None
        
        # Step 2: Query specific sub-lord
        sun_longitude = sample_planet_positions['Sun']
        sub_lord_info = KPService.query_sub_lord(sun_longitude)
        
        assert sub_lord_info is not None
        
        # Step 3: Query house significators
        house_7_sigs = KPService.query_house_significators(
            7,
            sample_planet_positions,
            sample_cusps
        )
        
        assert house_7_sigs is not None
        
        # Verify consistency between analyses
        assert sub_lord_info.sub_lord in analysis.planet_sub_lords['Sun'].sub_lord
    
    def test_kp_predictive_analysis(self, sample_planet_positions, sample_cusps):
        """Test KP predictive analysis for specific events."""
        # Test marriage prediction (houses 2, 7, 11)
        sig_calc = SignificanceCalculator()
        
        house_7_sigs = sig_calc.get_house_significators(
            7,
            sample_planet_positions,
            sample_cusps
        )
        
        house_2_sigs = sig_calc.get_house_significators(
            2,
            sample_planet_positions,
            sample_cusps
        )
        
        house_11_sigs = sig_calc.get_house_significators(
            11,
            sample_planet_positions,
            sample_cusps
        )
        
        # Should have significators for marriage houses
        assert len(house_7_sigs['significators']) > 0
        assert len(house_2_sigs['significators']) > 0
        assert len(house_11_sigs['significators']) > 0


# ============= PERFORMANCE TESTS =============

class TestKPPerformance:
    """Performance tests for KP calculations."""
    
    def test_sub_lord_calculation_performance(self, kp_calculator):
        """Test sub-lord calculation performance."""
        import time
        
        # Calculate 360 sub-lords (1° intervals)
        start_time = time.time()
        for i in range(360):
            kp_calculator.calculate_sub_lord(float(i))
        end_time = time.time()
        
        elapsed = end_time - start_time
        # Should complete in reasonable time (< 1 second)
        assert elapsed < 1.0
    
    def test_full_chart_analysis_performance(self, sample_planet_positions, sample_cusps):
        """Test full chart analysis performance."""
        import time
        
        start_time = time.time()
        KPService.generate_kp_analysis(
            sample_planet_positions,
            sample_cusps,
            datetime(2024, 1, 15, 10, 30, 0)
        )
        end_time = time.time()
        
        elapsed = end_time - start_time
        # Full analysis should be fast (< 0.5 seconds)
        assert elapsed < 0.5


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
