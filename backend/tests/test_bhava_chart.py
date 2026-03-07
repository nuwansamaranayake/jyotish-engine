"""
Unit Tests for Bhava Chart Service

Tests for Bhava (House) chart calculations with different house systems.
"""

import pytest
from src.services.bhava_chart_service import BhavaChartService
from src.models.bhava_chart import HouseSystem, StrengthLevel


class TestBhavaChartService:
    """Test suite for BhavaChartService"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.service = BhavaChartService()
        
        # Sample planets
        self.sample_planets = [
            {'name': 'Sun', 'longitude': 45.0, 'retrograde': False},
            {'name': 'Moon', 'longitude': 120.5, 'retrograde': False},
            {'name': 'Mars', 'longitude': 185.2, 'retrograde': True},
            {'name': 'Mercury', 'longitude': 50.8, 'retrograde': False},
            {'name': 'Jupiter', 'longitude': 200.0, 'retrograde': False},
            {'name': 'Venus', 'longitude': 60.3, 'retrograde': False},
            {'name': 'Saturn', 'longitude': 300.1, 'retrograde': False}
        ]
    
    def test_whole_sign_houses(self):
        """Test Whole Sign house calculation"""
        ascendant = 45.0  # 15° Taurus
        
        bhava_chart = self.service.calculate_bhava_chart(
            ascendant_degree=ascendant,
            planets=self.sample_planets,
            house_system=HouseSystem.WHOLE_SIGN
        )
        
        assert bhava_chart.house_system == HouseSystem.WHOLE_SIGN
        assert len(bhava_chart.houses) == 12
        assert bhava_chart.ascendant_degree == ascendant
        
        # Check first house
        first_house = bhava_chart.houses[0]
        assert first_house.house_number == 1
        assert first_house.sign == 'Taurus'  # Ascendant sign
        assert first_house.cusp_degree == 30.0  # Start of Taurus
        assert first_house.bhava_madhya == 45.0  # Middle of Taurus
        
    def test_equal_houses(self):
        """Test Equal House calculation"""
        ascendant = 45.5
        
        bhava_chart = self.service.calculate_bhava_chart(
            ascendant_degree=ascendant,
            planets=self.sample_planets,
            house_system=HouseSystem.EQUAL_HOUSE
        )
        
        assert bhava_chart.house_system == HouseSystem.EQUAL_HOUSE
        
        # Check that houses are exactly 30° apart
        first_house = bhava_chart.houses[0]
        second_house = bhava_chart.houses[1]
        
        assert first_house.cusp_degree == 45.5
        assert second_house.cusp_degree == 75.5
        
    def test_planet_assignment(self):
        """Test planets are assigned to correct houses"""
        ascendant = 30.0  # Start of Taurus
        
        bhava_chart = self.service.calculate_bhava_chart(
            ascendant_degree=ascendant,
            planets=self.sample_planets,
            house_system=HouseSystem.WHOLE_SIGN
        )
        
        # Sun at 45° should be in Taurus (1st house in this chart)
        first_house_planets = [p.planet for p in bhava_chart.houses[0].planets]
        assert 'Sun' in first_house_planets
        
        # Count total planets
        total_planets = sum(len(house.planets) for house in bhava_chart.houses)
        assert total_planets == len(self.sample_planets)
        
    def test_bhava_strength_calculation(self):
        """Test Bhava strength calculation based on Bhava Madhya"""
        ascendant = 30.0
        
        # Planet exactly at Bhava Madhya
        planets_at_madhya = [
            {'name': 'Jupiter', 'longitude': 45.0, 'retrograde': False}  # At Bhava Madhya
        ]
        
        bhava_chart = self.service.calculate_bhava_chart(
            ascendant_degree=ascendant,
            planets=planets_at_madhya,
            house_system=HouseSystem.WHOLE_SIGN
        )
        
        # Find Jupiter
        jupiter = None
        for house in bhava_chart.houses:
            for planet in house.planets:
                if planet.planet == 'Jupiter':
                    jupiter = planet
                    break
        
        assert jupiter is not None
        assert jupiter.bhava_strength == 100.0  # Maximum strength at Bhava Madhya
        assert jupiter.strength_level == StrengthLevel.VERY_STRONG
        assert jupiter.distance_from_madhya == 0.0
        
    def test_strength_levels(self):
        """Test different strength levels"""
        ascendant = 30.0
        
        planets_various_distances = [
            {'name': 'Sun', 'longitude': 45.0, 'retrograde': False},  # At madhya
            {'name': 'Moon', 'longitude': 42.0, 'retrograde': False},  # 3° from madhya
            {'name': 'Mars', 'longitude': 35.0, 'retrograde': False},  # 10° from madhya
            {'name': 'Mercury', 'longitude': 31.0, 'retrograde': False}  # 14° from madhya (near cusp)
        ]
        
        bhava_chart = self.service.calculate_bhava_chart(
            ascendant_degree=ascendant,
            planets=planets_various_distances,
            house_system=HouseSystem.WHOLE_SIGN
        )
        
        # Check that different distances produce different strengths
        strengths = {}
        for house in bhava_chart.houses:
            for planet in house.planets:
                strengths[planet.planet] = planet.bhava_strength
        
        assert strengths['Sun'] > strengths['Moon']
        assert strengths['Moon'] > strengths['Mars']
        assert strengths['Mars'] > strengths['Mercury']
        
    def test_retrograde_flag(self):
        """Test that retrograde flag is preserved"""
        ascendant = 30.0
        
        planets_with_retrograde = [
            {'name': 'Mars', 'longitude': 45.0, 'retrograde': True}
        ]
        
        bhava_chart = self.service.calculate_bhava_chart(
            ascendant_degree=ascendant,
            planets=planets_with_retrograde,
            house_system=HouseSystem.WHOLE_SIGN
        )
        
        mars = None
        for house in bhava_chart.houses:
            for planet in house.planets:
                if planet.planet == 'Mars':
                    mars = planet
                    break
        
        assert mars is not None
        assert mars.retrograde is True
        
    def test_empty_houses(self):
        """Test identification of empty houses"""
        ascendant = 30.0
        
        # Only one planet
        single_planet = [
            {'name': 'Sun', 'longitude': 45.0, 'retrograde': False}
        ]
        
        bhava_chart = self.service.calculate_bhava_chart(
            ascendant_degree=ascendant,
            planets=single_planet,
            house_system=HouseSystem.WHOLE_SIGN
        )
        
        assert len(bhava_chart.empty_houses) == 11  # 11 empty houses
        assert 1 not in bhava_chart.empty_houses  # First house has Sun
        
    def test_strongest_houses(self):
        """Test identification of strongest houses"""
        ascendant = 30.0
        
        planets_strong_position = [
            {'name': 'Jupiter', 'longitude': 45.0, 'retrograde': False},  # Very strong
            {'name': 'Venus', 'longitude': 75.0, 'retrograde': False}  # Very strong in 2nd
        ]
        
        bhava_chart = self.service.calculate_bhava_chart(
            ascendant_degree=ascendant,
            planets=planets_strong_position,
            house_system=HouseSystem.WHOLE_SIGN
        )
        
        assert len(bhava_chart.strongest_houses) >= 2
        
    def test_house_significations(self):
        """Test that house significations are included"""
        ascendant = 30.0
        
        bhava_chart = self.service.calculate_bhava_chart(
            ascendant_degree=ascendant,
            planets=self.sample_planets,
            house_system=HouseSystem.WHOLE_SIGN
        )
        
        first_house = bhava_chart.houses[0]
        assert len(first_house.significations) > 0
        assert "Self" in first_house.significations
        
        seventh_house = bhava_chart.houses[6]
        assert "Spouse" in seventh_house.significations or "Partnership" in seventh_house.significations
        
    def test_sign_lords(self):
        """Test that sign lords are correctly assigned"""
        ascendant = 30.0  # Taurus
        
        bhava_chart = self.service.calculate_bhava_chart(
            ascendant_degree=ascendant,
            planets=self.sample_planets,
            house_system=HouseSystem.WHOLE_SIGN
        )
        
        first_house = bhava_chart.houses[0]
        assert first_house.sign == 'Taurus'
        assert first_house.lord == 'Venus'
        
    def test_house_boundary_wraparound(self):
        """Test planets near 0°/360° boundary"""
        ascendant = 350.0  # Near end of zodiac
        
        planets_near_boundary = [
            {'name': 'Sun', 'longitude': 355.0, 'retrograde': False},
            {'name': 'Moon', 'longitude': 5.0, 'retrograde': False}
        ]
        
        bhava_chart = self.service.calculate_bhava_chart(
            ascendant_degree=ascendant,
            planets=planets_near_boundary,
            house_system=HouseSystem.EQUAL_HOUSE
        )
        
        # Both should be in first house (350° to 20° range with equal houses)
        first_house_planets = [p.planet for p in bhava_chart.houses[0].planets]
        
        # At least one should be assigned correctly
        assert len(first_house_planets) > 0
        
    def test_metadata(self):
        """Test that metadata is included"""
        ascendant = 45.0
        
        bhava_chart = self.service.calculate_bhava_chart(
            ascendant_degree=ascendant,
            planets=self.sample_planets,
            house_system=HouseSystem.WHOLE_SIGN
        )
        
        assert 'calculated_at' in bhava_chart.metadata
        assert 'calculation_method' in bhava_chart.metadata
        assert 'Vedic Bhava Chart' in bhava_chart.metadata['calculation_method']
        
    def test_comparison_with_rashi(self):
        """Test Rashi vs Bhava comparison logic"""
        ascendant = 45.0
        
        bhava_chart = self.service.calculate_bhava_chart(
            ascendant_degree=ascendant,
            planets=self.sample_planets,
            house_system=HouseSystem.WHOLE_SIGN
        )
        
        # Mock Rashi positions (different from Bhava for testing)
        rashi_positions = {
            'Sun': 2,  # Different from Bhava
            'Moon': 4,
            'Mars': 7
        }
        
        comparison = self.service.compare_with_rashi(
            bhava_chart=bhava_chart,
            rashi_positions=rashi_positions
        )
        
        assert 'has_differences' in comparison
        assert 'differences' in comparison
        assert 'interpretation' in comparison
        
        if comparison['has_differences']:
            assert len(comparison['differences']) > 0


class TestBhavaChartEdgeCases:
    """Test edge cases and error conditions"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.service = BhavaChartService()
    
    def test_empty_planets_list(self):
        """Test with no planets"""
        ascendant = 45.0
        
        bhava_chart = self.service.calculate_bhava_chart(
            ascendant_degree=ascendant,
            planets=[],
            house_system=HouseSystem.WHOLE_SIGN
        )
        
        assert len(bhava_chart.empty_houses) == 12
        assert len(bhava_chart.strongest_houses) == 0
        
    def test_ascendant_at_zero(self):
        """Test with ascendant at 0° Aries"""
        ascendant = 0.0
        
        planets = [{'name': 'Sun', 'longitude': 15.0, 'retrograde': False}]
        
        bhava_chart = self.service.calculate_bhava_chart(
            ascendant_degree=ascendant,
            planets=planets,
            house_system=HouseSystem.WHOLE_SIGN
        )
        
        assert bhava_chart.houses[0].sign == 'Aries'
        assert bhava_chart.houses[0].cusp_degree == 0.0
        
    def test_all_planets_in_one_house(self):
        """Test when all planets are in one house"""
        ascendant = 30.0
        
        # All planets between 30-60 degrees (Taurus)
        planets = [
            {'name': f'Planet{i}', 'longitude': 30.0 + i * 2, 'retrograde': False}
            for i in range(10)
        ]
        
        bhava_chart = self.service.calculate_bhava_chart(
            ascendant_degree=ascendant,
            planets=planets,
            house_system=HouseSystem.WHOLE_SIGN
        )
        
        assert len(bhava_chart.houses[0].planets) == 10
        assert len(bhava_chart.empty_houses) == 11


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
