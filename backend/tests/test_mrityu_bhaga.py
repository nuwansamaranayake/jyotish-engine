"""
Unit Tests for Mrityu Bhaga Service

Tests for Mrityu Bhaga (Degree of Death) analysis.
"""

import pytest
from src.services.mrityu_bhaga_service import MrityuBhagaService
from src.models.mrityu_bhaga import (
    MrityuBhagaProximity, MrityuBhagaSeverity
)


class TestMrityuBhagaService:
    """Test suite for MrityuBhagaService"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.service = MrityuBhagaService()
        
        # Sample planets for testing
        self.sample_planets = [
            {'name': 'Sun', 'longitude': 56.0},  # 26° Taurus (exact Mrityu Bhaga at 12°)
            {'name': 'Moon', 'longitude': 120.5},  # 0.5° Leo
            {'name': 'Mars', 'longitude': 185.2},  # 5.2° Libra
            {'name': 'Mercury', 'longitude': 50.8},  # 20.8° Taurus
            {'name': 'Jupiter', 'longitude': 200.0},  # 20° Libra
            {'name': 'Venus', 'longitude': 60.3},  # 0.3° Gemini
            {'name': 'Saturn', 'longitude': 300.1}  # 0.1° Aquarius (Mrityu Bhaga at 4°)
        ]
    
    def test_traditional_degrees_defined(self):
        """Test that all 12 signs have Mrityu Bhaga degrees"""
        assert len(self.service.MRITYU_BHAGA_DEGREES) == 12
        
        # Verify specific degrees from classical texts
        assert self.service.MRITYU_BHAGA_DEGREES['Aries'] == 26.0
        assert self.service.MRITYU_BHAGA_DEGREES['Taurus'] == 12.0
        assert self.service.MRITYU_BHAGA_DEGREES['Aquarius'] == 4.0
        assert self.service.MRITYU_BHAGA_DEGREES['Pisces'] == 12.0
    
    def test_exact_mrityu_bhaga(self):
        """Test planet exactly on Mrityu Bhaga"""
        # Taurus Mrityu Bhaga is at 12°
        # Create planet at exactly 42° (12° Taurus)
        planets = [{'name': 'Sun', 'longitude': 42.0}]
        
        result = self.service.analyze_chart(planets, orb=1.0)
        
        assert result.count == 1
        assert len(result.affected_planets) == 1
        
        sun_analysis = result.all_planets['Sun']
        assert sun_analysis.is_on_mrityu_bhaga is True
        assert sun_analysis.proximity == MrityuBhagaProximity.EXACT
        assert sun_analysis.severity == MrityuBhagaSeverity.CRITICAL
        assert sun_analysis.distance == 0.0
    
    def test_close_mrityu_bhaga(self):
        """Test planet close to Mrityu Bhaga (within 1°)"""
        # Aries Mrityu Bhaga is at 26°
        # Create planet at 26.8° (0.8° from Mrityu Bhaga)
        planets = [{'name': 'Mars', 'longitude': 26.8}]
        
        result = self.service.analyze_chart(planets, orb=1.0)
        
        mars_analysis = result.all_planets['Mars']
        assert mars_analysis.is_on_mrityu_bhaga is True
        assert mars_analysis.proximity == MrityuBhagaProximity.CLOSE
        assert mars_analysis.severity == MrityuBhagaSeverity.HIGH
        assert 0.0 < mars_analysis.distance <= 1.0
    
    def test_moderate_distance(self):
        """Test planet at moderate distance"""
        # Cancer Mrityu Bhaga is at 25°  
        # Cancer spans 90°-120°, so 23.5° Cancer = 90 + 23.5 = 113.5°
        # Distance from MB: |23.5 - 25| = 1.5°
        # 1.5° is > orb (1.0) but <= 2*orb (2.0) = MODERATE proximity
        planets = [{'name': 'Moon', 'longitude': 113.5}]
        
        result = self.service.analyze_chart(planets, orb=1.0)
        
        moon_analysis = result.all_planets['Moon']
        # With orb=1.0, 1.5° distance should NOT be on Mrityu Bhaga (not within orb)
        # But should have MODERATE proximity (within 2*orb)
        assert moon_analysis.is_on_mrityu_bhaga is False
        assert moon_analysis.proximity == MrityuBhagaProximity.MODERATE
    
    def test_not_on_mrityu_bhaga(self):
        """Test planet far from Mrityu Bhaga"""
        # Gemini Mrityu Bhaga is at 13°
        # Create planet at 70° (10° Gemini, 3° away)
        planets = [{'name': 'Mercury', 'longitude': 70.0}]
        
        result = self.service.analyze_chart(planets, orb=1.0)
        
        mercury_analysis = result.all_planets['Mercury']
        assert mercury_analysis.is_on_mrityu_bhaga is False
        assert mercury_analysis.proximity == MrityuBhagaProximity.NOT_APPLICABLE
        assert mercury_analysis.severity == MrityuBhagaSeverity.NONE
    
    def test_orb_sensitivity(self):
        """Test different orb sizes"""
        # Leo Mrityu Bhaga is at 24°
        # Planet at 145° (25° Leo, 1° from Mrityu Bhaga)
        planets = [{'name': 'Sun', 'longitude': 145.0}]
        
        # With 0.5° orb - should NOT be on Mrityu Bhaga
        result_05 = self.service.analyze_chart(planets, orb=0.5)
        assert result_05.all_planets['Sun'].is_on_mrityu_bhaga is False
        
        # With 1.0° orb - should be on Mrityu Bhaga
        result_10 = self.service.analyze_chart(planets, orb=1.0)
        assert result_10.all_planets['Sun'].is_on_mrityu_bhaga is True
        
        # With 2.0° orb - should be on Mrityu Bhaga
        result_20 = self.service.analyze_chart(planets, orb=2.0)
        assert result_20.all_planets['Sun'].is_on_mrityu_bhaga is True
    
    def test_multiple_planets_affected(self):
        """Test chart with multiple planets on Mrityu Bhaga"""
        planets = [
            {'name': 'Sun', 'longitude': 42.0},  # 12° Taurus (exact)
            {'name': 'Mars', 'longitude': 26.5},  # 26.5° Aries (0.5° from 26°)
            {'name': 'Saturn', 'longitude': 304.0}  # 4° Aquarius (exact)
        ]
        
        result = self.service.analyze_chart(planets, orb=1.0)
        
        assert result.count == 3
        assert len(result.affected_planets) == 3
        assert result.overall_severity in [
            MrityuBhagaSeverity.CRITICAL,
            MrityuBhagaSeverity.HIGH
        ]
    
    def test_overall_severity_calculation(self):
        """Test overall severity assessment"""
        # No planets affected
        result_none = self.service.analyze_chart([], orb=1.0)
        assert result_none.overall_severity == MrityuBhagaSeverity.NONE
        
        # One planet with high severity
        planets_one = [{'name': 'Sun', 'longitude': 42.5}]  # Close to Mrityu Bhaga
        result_one = self.service.analyze_chart(planets_one, orb=1.0)
        assert result_one.overall_severity in [
            MrityuBhagaSeverity.LOW,
            MrityuBhagaSeverity.HIGH
        ]
        
        # Multiple planets with critical severity
        planets_critical = [
            {'name': 'Sun', 'longitude': 42.0},   # 12° Taurus - EXACT at MB
            {'name': 'Moon', 'longitude': 144.0}  # 24° Leo - EXACT at MB (was 145.0)
        ]
        result_critical = self.service.analyze_chart(planets_critical, orb=0.5)
        # Two EXACT placements (CRITICAL severity each) should result in overall CRITICAL
        assert result_critical.overall_severity == MrityuBhagaSeverity.CRITICAL
    
    def test_remedies_provided(self):
        """Test that remedies are provided for affected planets"""
        planets = [{'name': 'Jupiter', 'longitude': 253.0}]  # 13° Sagittarius
        
        result = self.service.analyze_chart(planets, orb=1.0)
        
        if result.count > 0:
            affected = result.affected_planets[0]
            assert len(affected.remedies) > 0
            assert any('Mantra' in remedy for remedy in affected.remedies)
    
    def test_caution_areas_identified(self):
        """Test caution areas are correctly identified"""
        planets = [
            {'name': 'Mercury', 'longitude': 73.0},  # 13° Gemini (exact)
            {'name': 'Venus', 'longitude': 204.0}  # 24° Libra
        ]
        
        result = self.service.analyze_chart(planets, orb=0.5)
        
        if result.count > 0:
            assert len(result.caution_areas) > 0
            # Mercury rules communication/business
            # Venus rules relationships
            assert any('Communication' in area or 'business' in area 
                      for area in result.caution_areas)
    
    def test_timing_guidance(self):
        """Test timing guidance generation"""
        # No planets affected
        result_safe = self.service.analyze_chart([], orb=1.0)
        assert 'favorable' in result_safe.timing_guidance.lower()
        
        # One planet affected
        planets_one = [{'name': 'Sun', 'longitude': 42.0}]
        result_one = self.service.analyze_chart(planets_one, orb=1.0)
        assert 'CAUTION' in result_one.timing_guidance
        
        # Multiple planets affected
        planets_multiple = [
            {'name': 'Sun', 'longitude': 42.0},
            {'name': 'Moon', 'longitude': 145.0},
            {'name': 'Mars', 'longitude': 26.0}
        ]
        result_multiple = self.service.analyze_chart(planets_multiple, orb=1.0)
        assert 'HIGH CAUTION' in result_multiple.timing_guidance or \
               'MODERATE CAUTION' in result_multiple.timing_guidance
    
    def test_remedial_measures(self):
        """Test remedial measures generation"""
        planets = [{'name': 'Saturn', 'longitude': 304.0}]  # 4° Aquarius (exact)
        
        result = self.service.analyze_chart(planets, orb=1.0)
        
        assert len(result.remedial_measures) > 0
        # Should include general and specific measures
        assert any('Maha Mrityunjaya' in measure for measure in result.remedial_measures)
        assert any('Saturn' in measure for measure in result.remedial_measures)
    
    def test_all_signs_covered(self):
        """Test that all 12 signs are handled correctly"""
        # Test one planet in each sign near its Mrityu Bhaga
        test_cases = [
            ('Aries', 26.0, 26.0),
            ('Taurus', 12.0, 42.0),
            ('Gemini', 13.0, 73.0),
            ('Cancer', 25.0, 115.0),
            ('Leo', 24.0, 144.0),
            ('Virgo', 11.0, 161.0),
            ('Libra', 26.0, 206.0),
            ('Scorpio', 14.0, 224.0),
            ('Sagittarius', 13.0, 253.0),
            ('Capricorn', 25.0, 295.0),
            ('Aquarius', 4.0, 304.0),
            ('Pisces', 12.0, 342.0)
        ]
        
        for sign, mb_degree, longitude in test_cases:
            planets = [{'name': 'Test', 'longitude': longitude}]
            result = self.service.analyze_chart(planets, orb=1.0)
            
            analysis = result.all_planets['Test']
            assert analysis.sign == sign
            assert analysis.mrityu_bhaga_degree == mb_degree
            assert analysis.is_on_mrityu_bhaga is True
    
    def test_reference_table(self):
        """Test reference table retrieval"""
        ref = self.service.get_reference_table()
        
        assert 'mrityu_bhaga_degrees' in ref
        assert 'source' in ref
        assert 'note' in ref
        assert len(ref['mrityu_bhaga_degrees']) == 12
    
    def test_interpretation_generation(self):
        """Test interpretation text generation"""
        planets = [{'name': 'Mars', 'longitude': 26.0}]  # 26° Aries (exact)
        
        result = self.service.analyze_chart(planets, orb=0.5)
        
        if result.count > 0:
            affected = result.affected_planets[0]
            assert affected.interpretation is not None
            assert len(affected.interpretation) > 0
            assert 'Mars' in affected.interpretation or 'CRITICAL' in affected.interpretation
    
    def test_metadata_included(self):
        """Test that metadata is included in results"""
        planets = [{'name': 'Sun', 'longitude': 45.0}]
        
        result = self.service.analyze_chart(planets, orb=1.0, chart_id='test_123')
        
        assert result.chart_id == 'test_123'
        assert 'calculated_at' in result.metadata
        assert 'orb_used' in result.metadata
        assert 'methodology' in result.metadata
        assert result.metadata['orb_used'] == 1.0
    
    def test_planet_degree_in_sign_calculation(self):
        """Test correct calculation of degree within sign"""
        # 45° absolute = 15° Taurus
        planets = [{'name': 'Sun', 'longitude': 45.0}]
        
        result = self.service.analyze_chart(planets, orb=1.0)
        
        sun_analysis = result.all_planets['Sun']
        assert sun_analysis.planet_degree_in_sign == 15.0
        assert sun_analysis.sign == 'Taurus'
    
    def test_distance_calculation_accuracy(self):
        """Test accurate distance calculation"""
        # Taurus Mrityu Bhaga at 12°
        # Planet at 42.5° (12.5° Taurus)
        # Distance should be 0.5°
        planets = [{'name': 'Sun', 'longitude': 42.5}]
        
        result = self.service.analyze_chart(planets, orb=1.0)
        
        sun_analysis = result.all_planets['Sun']
        assert sun_analysis.distance == 0.5


class TestMrityuBhagaEdgeCases:
    """Test edge cases and boundary conditions"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.service = MrityuBhagaService()
    
    def test_empty_planets_list(self):
        """Test with no planets"""
        result = self.service.analyze_chart([], orb=1.0)
        
        assert result.count == 0
        assert len(result.affected_planets) == 0
        assert result.overall_severity == MrityuBhagaSeverity.NONE
        assert 'favorable' in result.timing_guidance.lower()
    
    def test_boundary_0_degrees(self):
        """Test planet at 0° Aries"""
        # Aries Mrityu Bhaga is at 26°
        planets = [{'name': 'Sun', 'longitude': 0.0}]
        
        result = self.service.analyze_chart(planets, orb=1.0)
        
        sun_analysis = result.all_planets['Sun']
        assert sun_analysis.sign == 'Aries'
        assert sun_analysis.planet_degree_in_sign == 0.0
    
    def test_boundary_360_degrees(self):
        """Test wraparound at 360°"""
        # 359.5° should be treated as 29.5° Pisces
        planets = [{'name': 'Moon', 'longitude': 359.5}]
        
        result = self.service.analyze_chart(planets, orb=1.0)
        
        moon_analysis = result.all_planets['Moon']
        assert moon_analysis.sign == 'Pisces'
    
    def test_minimum_orb(self):
        """Test with minimum orb (0.5°)"""
        planets = [{'name': 'Sun', 'longitude': 42.3}]  # 0.3° from Mrityu Bhaga
        
        result = self.service.analyze_chart(planets, orb=0.5)
        
        sun_analysis = result.all_planets['Sun']
        assert sun_analysis.is_on_mrityu_bhaga is True
        assert sun_analysis.proximity == MrityuBhagaProximity.EXACT
    
    def test_maximum_orb(self):
        """Test with maximum orb (3.0°)"""
        planets = [{'name': 'Mars', 'longitude': 29.0}]  # 3° from Aries Mrityu Bhaga
        
        result = self.service.analyze_chart(planets, orb=3.0)
        
        mars_analysis = result.all_planets['Mars']
        assert mars_analysis.is_on_mrityu_bhaga is True
    
    def test_all_planets_on_mrityu_bhaga(self):
        """Test extreme case - multiple planets on Mrityu Bhaga"""
        planets = [
            {'name': 'Sun', 'longitude': 42.0},     # 12° Taurus - EXACT (0°)
            {'name': 'Moon', 'longitude': 144.0},   # 24° Leo - EXACT (0°) - fixed from 145.0
            {'name': 'Mars', 'longitude': 26.0},    # 26° Aries - EXACT (0°)
            {'name': 'Mercury', 'longitude': 73.0}, # 13° Gemini - EXACT (0°)
            {'name': 'Jupiter', 'longitude': 253.0} # 13° Sagittarius - EXACT (0°)
        ]
        
        result = self.service.analyze_chart(planets, orb=0.5)
        
        # All 5 planets should now be exactly on Mrityu Bhaga
        assert result.count == len(planets)
        assert result.overall_severity == MrityuBhagaSeverity.CRITICAL
    
    def test_rahu_ketu_handling(self):
        """Test that Rahu and Ketu are handled correctly"""
        planets = [
            {'name': 'Rahu', 'longitude': 42.0},
            {'name': 'Ketu', 'longitude': 222.0}
        ]
        
        result = self.service.analyze_chart(planets, orb=1.0)
        
        assert 'Rahu' in result.all_planets
        assert 'Ketu' in result.all_planets
        
        if result.count > 0:
            # Check remedies are specific to Rahu/Ketu
            for affected in result.affected_planets:
                if affected.planet in ['Rahu', 'Ketu']:
                    assert len(affected.remedies) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
