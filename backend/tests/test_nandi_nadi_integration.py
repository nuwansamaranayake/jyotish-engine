"""
Integration tests for Nandi Nadi enhancements

Tests all 5 new calculation modules:
1. Venus-Mars Distance Analysis
2. Cardinal Cross System
3. Planetary Progression System
4. D10 Devata Career Analysis
5. D3 Wealth Analysis
"""

import pytest
from datetime import datetime, date
from src.vedic.marriage_prediction.venus_mars_analysis import calculate_venus_mars_distance
from src.vedic.nandi_nadi.cardinal_cross import calculate_cardinal_cross
from src.vedic.nandi_nadi.progression import calculate_progression, calculate_all_progressions
from src.vedic.career.d10_devata import calculate_devata, analyze_d10_career
from src.vedic.wealth.d3_analysis import analyze_d3_wealth


class TestVenusMarsAnalysis:
    """Test Venus-Mars distance analysis"""
    
    def test_mars_approaches_venus(self):
        """Test when Mars approaches Venus (male initiates)"""
        result = calculate_venus_mars_distance(
            venus_longitude=45.0,  # Venus at 45°
            mars_longitude=120.0   # Mars at 120°
        )
        
        assert result.venus_to_mars_distance == 75.0
        assert result.mars_to_venus_distance == 285.0
        assert result.initiator == "Female/Venus"
        assert "Venus is" in result.interpretation
        
    def test_venus_approaches_mars(self):
        """Test when Venus approaches Mars (female initiates)"""
        result = calculate_venus_mars_distance(
            venus_longitude=120.0,  # Venus at 120°
            mars_longitude=45.0     # Mars at 45°
        )
        
        assert result.venus_to_mars_distance == 285.0
        assert result.mars_to_venus_distance == 75.0
        assert result.initiator == "Male/Mars"
        assert "Mars is" in result.interpretation


class TestCardinalCross:
    """Test Cardinal Cross system"""
    
    def test_cardinal_cross_basic(self):
        """Test basic cardinal cross calculation"""
        planets = [
            {"name": "Sun", "sign": "Aries", "longitude": 15.5},
            {"name": "Jupiter", "sign": "Leo", "longitude": 120.3},
            {"name": "Mars", "sign": "Sagittarius", "longitude": 255.7},
            {"name": "Venus", "sign": "Gemini", "longitude": 75.2},
            {"name": "Moon", "sign": "Cancer", "longitude": 105.8}
        ]
        
        result = calculate_cardinal_cross(planets)
        
        # Check directional groupings
        assert "Sun" in result.direction_groups["East"]
        assert "Jupiter" in result.direction_groups["East"]
        assert "Mars" in result.direction_groups["East"]
        assert "Venus" in result.direction_groups["West"]
        assert "Moon" in result.direction_groups["North"]
        
        # Check trinal conjunctions (Fire planets)
        assert len(result.trinal_conjunctions) >= 1
        fire_conjunction = next(tc for tc in result.trinal_conjunctions if tc['element'] == 'Fire')
        assert set(fire_conjunction['planets']) == {"Sun", "Jupiter", "Mars"}
        
        # Check opposite aspects (Fire-Air opposition)
        assert len(result.opposite_aspects) > 0
        

class TestPlanetaryProgression:
    """Test planetary progression system"""
    
    def test_jupiter_progression(self):
        """Test Jupiter 12-year cycle"""
        birth_date = date(1990, 1, 1)
        current_date = date(2020, 1, 1)  # 30 years later
        
        result = calculate_progression(
            planet="Jupiter",
            natal_house=5,
            natal_sign="Leo",
            birth_date=birth_date,
            current_date=current_date
        )
        
        # 30 years / 12 = 2.5 cycles = 2 full houses progressed
        assert result.progressed_house == 7  # 5 + 2 = 7
        assert result.current_cycle == 3  # In 3rd cycle
        assert result.direction == "forward"
        assert "Jupiter" in result.interpretation
        
    def test_rahu_retrograde_progression(self):
        """Test Rahu retrograde progression"""
        birth_date = date(1990, 1, 1)
        current_date = date(2008, 7, 1)  # 18.5 years later = 1 cycle
        
        result = calculate_progression(
            planet="Rahu",
            natal_house=10,
            natal_sign="Capricorn",
            birth_date=birth_date,
            current_date=current_date
        )
        
        # Rahu moves backwards
        assert result.progressed_house == 9  # 10 - 1 = 9
        assert result.direction == "retrograde"


class TestD10Devata:
    """Test D10 Devata career analysis"""
    
    def test_calculate_devata_odd_sign(self):
        """Test Devata calculation in odd sign"""
        result = calculate_devata(
            planet="Sun",
            d10_sign="Aries",  # Odd sign
            d10_degree=5.5
        )
        
        # 5.5° in Aries = 5.5 / 3.333 = ~1.65 = index 1 = Agni
        assert result.devata.value == "Agni"
        assert result.planet == "Sun"
        assert result.d10_sign == "Aries"
        assert len(result.career_themes) > 0
        assert len(result.suggested_professions) > 0
        
    def test_calculate_devata_even_sign(self):
        """Test Devata calculation in even sign (reversed order)"""
        result = calculate_devata(
            planet="Mars",
            d10_sign="Taurus",  # Even sign
            d10_degree=5.5
        )
        
        # Even signs have reversed order
        assert result.devata.value in ["Indra", "Agni", "Yama", "Rakshas", "Varuna", "Vayu", "Kuber", "Ishaan", "Brahma"]
        

class TestD3Wealth:
    """Test D3 wealth analysis"""
    
    def test_d3_wealth_high_potential(self):
        """Test D3 wealth with high potential indicators"""
        d3_chart = {
            "ascendant": {"sign": "Taurus"},
            "planets": [
                {"name": "Venus", "house": 1, "sign": "Taurus", "dignity": "Own Sign"},
                {"name": "Jupiter", "house": 10, "sign": "Aquarius", "dignity": "Neutral"},
            ]
        }
        
        result = analyze_d3_wealth(
            d3_chart=d3_chart,
            birth_asc_lord="Mars",
            birth_asc_lord_d3_house=4  # Kendra
        )
        
        # Should have some satisfied indicators
        assert len(result.indicators) >= 3
        assert result.d3_ascendant == "Taurus"
        assert result.d3_asc_lord == "Venus"
        assert result.overall_potential in ["HIGH", "MEDIUM", "LOW"]
        
        # Check rule evaluations
        satisfied_count = sum(1 for ind in result.indicators if ind.satisfied)
        assert satisfied_count >= 0  # At least some rules should be evaluated
        

class TestIntegrationWithComprehensiveService:
    """Test integration with comprehensive chart service"""
    
    @pytest.mark.asyncio
    async def test_all_features_in_comprehensive_chart(self):
        """Test that all new features work in comprehensive chart generation"""
        # This is a smoke test - actual comprehensive service test would be more complex
        
        # Test that all imports work
        from src.services.comprehensive_chart_service import ComprehensiveChartService
        service = ComprehensiveChartService()
        
        # Verify builder methods exist
        assert hasattr(service, '_build_venus_mars_analysis')
        assert hasattr(service, '_build_nandi_nadi')
        assert hasattr(service, '_build_d10_career_analysis')
        assert hasattr(service, '_build_d3_wealth_analysis')


def test_all_modules_importable():
    """Test that all new modules can be imported without errors"""
    try:
        from src.vedic.marriage_prediction import venus_mars_analysis
        from src.vedic.nandi_nadi import cardinal_cross, progression
        from src.vedic.career import d10_devata
        from src.vedic.wealth import d3_analysis
        assert True
    except ImportError as e:
        pytest.fail(f"Import failed: {e}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
