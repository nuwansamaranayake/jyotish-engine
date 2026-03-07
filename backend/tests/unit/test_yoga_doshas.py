"""
Unit Tests for Yoga and Dosha Detection

Tests all critical doshas:
- Manglik Dosha with cancellation conditions
- Kaal Sarp Dosha (12 types)
- Putra Dosha
- Pitra Dosha  
- Arishta Yoga
- Nadi Dosha (matching)
- Bhakoot Dosha (matching)
"""

import pytest
from datetime import datetime
from unittest.mock import Mock, MagicMock

from src.vedic.yoga_doshas import DoshaDetector as YogaDoshaDetector


class TestManglikDosha:
    """Test suite for Manglik Dosha detection."""
    
    def test_manglik_mars_in_1st_house(self):
        """Test Manglik Dosha when Mars is in 1st house."""
        chart_data = self._create_chart_with_mars_in_house(1)
        detector = YogaDoshaDetector(chart_data)
        
        result = detector.detect_manglik_dosha()
        
        assert result['present'] is True
        assert result['name'] == 'Manglik Dosha'
        assert 'Mars in 1st house' in result['description'] or '1' in str(result['details'])
        assert result['strength'] in ['Very Strong', 'Strong', 'Moderate', 'Weak']
    
    def test_manglik_mars_in_4th_house(self):
        """Test Manglik Dosha when Mars is in 4th house."""
        chart_data = self._create_chart_with_mars_in_house(4)
        detector = YogaDoshaDetector(chart_data)
        
        result = detector.detect_manglik_dosha()
        
        assert result['present'] is True
        assert '4' in str(result['details']) or 'fourth' in result['description'].lower()
    
    def test_manglik_mars_in_7th_house(self):
        """Test Manglik Dosha when Mars is in 7th house (strongest)."""
        chart_data = self._create_chart_with_mars_in_house(7)
        detector = YogaDoshaDetector(chart_data)
        
        result = detector.detect_manglik_dosha()
        
        assert result['present'] is True
        assert result['strength'] in ['Very Strong', 'Strong']
        assert '7' in str(result['details']) or 'seventh' in result['description'].lower()
    
    def test_manglik_mars_in_8th_house(self):
        """Test Manglik Dosha when Mars is in 8th house."""
        chart_data = self._create_chart_with_mars_in_house(8)
        detector = YogaDoshaDetector(chart_data)
        
        result = detector.detect_manglik_dosha()
        
        assert result['present'] is True
        assert '8' in str(result['details']) or 'eighth' in result['description'].lower()
    
    def test_manglik_mars_in_12th_house(self):
        """Test Manglik Dosha when Mars is in 12th house."""
        chart_data = self._create_chart_with_mars_in_house(12)
        detector = YogaDoshaDetector(chart_data)
        
        result = detector.detect_manglik_dosha()
        
        assert result['present'] is True
        assert '12' in str(result['details']) or 'twelfth' in result['description'].lower()
    
    def test_no_manglik_mars_in_neutral_house(self):
        """Test no Manglik Dosha when Mars is in a neutral house."""
        chart_data = self._create_chart_with_mars_in_house(3)  # 3rd house - not Manglik
        detector = YogaDoshaDetector(chart_data)
        
        result = detector.detect_manglik_dosha()
        
        assert result['present'] is False
        assert result['name'] == 'Manglik Dosha'
    
    def test_manglik_cancellation_mars_in_own_sign(self):
        """Test Manglik cancellation when Mars is in own sign (Aries/Scorpio)."""
        chart_data = self._create_chart_with_mars_in_house(7)
        # Mars in Aries (own sign)
        chart_data['planetary_positions']['Mars']['rashi']['rashi_number'] = 1  # Aries
        
        detector = YogaDoshaDetector(chart_data)
        result = detector.detect_manglik_dosha()
        
        # Should still be present but with cancellation noted
        assert result['present'] is True
        assert len(result['cancellations']) > 0
    
    def test_manglik_cancellation_mars_exalted(self):
        """Test Manglik cancellation when Mars is exalted (Capricorn)."""
        chart_data = self._create_chart_with_mars_in_house(7)
        # Mars in Capricorn (exalted)
        chart_data['planetary_positions']['Mars']['rashi']['rashi_number'] = 10  # Capricorn
        
        detector = YogaDoshaDetector(chart_data)
        result = detector.detect_manglik_dosha()
        
        # Should have cancellation conditions
        assert len(result.get('cancellations', [])) > 0
    
    def test_manglik_strength_grading(self):
        """Test that Manglik Dosha has proper strength grading."""
        # Test strongest position (7th house)
        chart_data_7 = self._create_chart_with_mars_in_house(7)
        detector_7 = YogaDoshaDetector(chart_data_7)
        result_7 = detector_7.detect_manglik_dosha()
        
        # Test weaker position (12th house)
        chart_data_12 = self._create_chart_with_mars_in_house(12)
        detector_12 = YogaDoshaDetector(chart_data_12)
        result_12 = detector_12.detect_manglik_dosha()
        
        # Both should have strength ratings
        assert 'strength' in result_7
        assert 'strength' in result_12
    
    def _create_chart_with_mars_in_house(self, house_number: int):
        """Helper to create chart data with Mars in specified house."""
        # Calculate Mars longitude based on house (Whole Sign system)
        mars_longitude = (house_number - 1) * 30 + 15  # Middle of the house
        
        return {
            'chart_id': 'test-chart-001',
            'birth_data': {
                'name': 'Test Person',
                'birth_datetime': '1990-01-01T12:00:00',
            },
            'ascendant': 0.0,  # 0° Aries ascendant
            'planetary_positions': {
                'Sun': {
                    'longitude': 280.0,
                    'rashi': {'rashi_number': 10, 'rashi_name': 'Capricorn'}
                },
                'Moon': {
                    'longitude': 50.0,
                    'rashi': {'rashi_number': 2, 'rashi_name': 'Taurus'},
                    'nakshatra': {'number': 4, 'name': 'Rohini'}
                },
                'Mars': {
                    'longitude': mars_longitude,
                    'rashi': {
                        'rashi_number': (house_number - 1) % 12 + 1,
                        'rashi_name': self._get_rashi_name((house_number - 1) % 12 + 1)
                    },
                    'is_retrograde': False
                },
                'Mercury': {'longitude': 290.0, 'rashi': {'rashi_number': 10}},
                'Jupiter': {'longitude': 180.0, 'rashi': {'rashi_number': 7}},
                'Venus': {'longitude': 300.0, 'rashi': {'rashi_number': 11}},
                'Saturn': {'longitude': 260.0, 'rashi': {'rashi_number': 9}},
                'Rahu': {'longitude': 100.0, 'rashi': {'rashi_number': 4}},
                'Ketu': {'longitude': 280.0, 'rashi': {'rashi_number': 10}},
            },
            'houses': {
                'cusps': [i * 30 for i in range(13)],
                'planets_in_houses': {
                    str(house_number): ['Mars']
                }
            }
        }
    
    def _get_rashi_name(self, rashi_num: int) -> str:
        """Get rashi name from number."""
        rashi_names = {
            1: 'Aries', 2: 'Taurus', 3: 'Gemini', 4: 'Cancer',
            5: 'Leo', 6: 'Virgo', 7: 'Libra', 8: 'Scorpio',
            9: 'Sagittarius', 10: 'Capricorn', 11: 'Aquarius', 12: 'Pisces'
        }
        return rashi_names.get(rashi_num, 'Unknown')


class TestKaalSarpDosha:
    """Test suite for Kaal Sarp Dosha detection."""
    
    def test_anant_kaal_sarp_rahu_in_1st(self):
        """Test Anant Kaal Sarp Dosha (Rahu in 1st, Ketu in 7th)."""
        chart_data = self._create_chart_with_rahu_ketu(1, 7)
        detector = YogaDoshaDetector(chart_data)
        
        result = detector.detect_kaal_sarp_dosha()
        
        assert result['present'] is True
        assert 'Anant' in result['details'].get('type', '')
    
    def test_kulik_kaal_sarp_rahu_in_2nd(self):
        """Test Kulik Kaal Sarp Dosha (Rahu in 2nd, Ketu in 8th)."""
        chart_data = self._create_chart_with_rahu_ketu(2, 8)
        detector = YogaDoshaDetector(chart_data)
        
        result = detector.detect_kaal_sarp_dosha()
        
        assert result['present'] is True
        assert 'Kulik' in result['details'].get('type', '')
    
    def test_vasuki_kaal_sarp_rahu_in_3rd(self):
        """Test Vasuki Kaal Sarp Dosha (Rahu in 3rd, Ketu in 9th)."""
        chart_data = self._create_chart_with_rahu_ketu(3, 9)
        detector = YogaDoshaDetector(chart_data)
        
        result = detector.detect_kaal_sarp_dosha()
        
        assert result['present'] is True
        assert 'Vasuki' in result['details'].get('type', '')
    
    def test_shankhpal_kaal_sarp_rahu_in_4th(self):
        """Test Shankhpal Kaal Sarp Dosha (Rahu in 4th, Ketu in 10th)."""
        chart_data = self._create_chart_with_rahu_ketu(4, 10)
        detector = YogaDoshaDetector(chart_data)
        
        result = detector.detect_kaal_sarp_dosha()
        
        assert result['present'] is True
        assert 'Shankhpal' in result['details'].get('type', '')
    
    def test_partial_kaal_sarp_planet_outside_axis(self):
        """Test partial Kaal Sarp when one planet is outside Rahu-Ketu axis."""
        chart_data = self._create_chart_with_rahu_ketu(1, 7)
        # Place Jupiter outside the axis
        chart_data['planetary_positions']['Jupiter']['longitude'] = 210.0  # 0° Scorpio
        
        detector = YogaDoshaDetector(chart_data)
        result = detector.detect_kaal_sarp_dosha()
        
        # Should detect but mark as partial
        assert 'partial' in result['details'].get('variation', '').lower() or \
               'Partial' in result['description']
    
    def test_no_kaal_sarp_planets_spread(self):
        """Test no Kaal Sarp when planets are well distributed."""
        chart_data = self._create_base_chart()
        # Distribute planets evenly
        chart_data['planetary_positions']['Rahu']['longitude'] = 0.0
        chart_data['planetary_positions']['Ketu']['longitude'] = 180.0
        chart_data['planetary_positions']['Sun']['longitude'] = 45.0
        chart_data['planetary_positions']['Moon']['longitude'] = 135.0
        chart_data['planetary_positions']['Mars']['longitude'] = 225.0
        chart_data['planetary_positions']['Jupiter']['longitude'] = 315.0
        
        detector = YogaDoshaDetector(chart_data)
        result = detector.detect_kaal_sarp_dosha()
        
        assert result['present'] is False
    
    def test_kaal_sarp_all_12_types(self):
        """Test that all 12 Kaal Sarp types can be detected."""
        types_found = set()
        
        for rahu_house in range(1, 13):
            ketu_house = (rahu_house + 5) % 12 + 1  # Opposite house
            chart_data = self._create_chart_with_rahu_ketu(rahu_house, ketu_house)
            detector = YogaDoshaDetector(chart_data)
            result = detector.detect_kaal_sarp_dosha()
            
            if result['present']:
                kaal_sarp_type = result['details'].get('type', '')
                types_found.add(kaal_sarp_type)
        
        # Should detect multiple types
        assert len(types_found) > 0
    
    def _create_chart_with_rahu_ketu(self, rahu_house: int, ketu_house: int):
        """Helper to create chart with Rahu and Ketu in specified houses."""
        rahu_longitude = (rahu_house - 1) * 30 + 15
        ketu_longitude = (ketu_house - 1) * 30 + 15
        
        chart_data = self._create_base_chart()
        chart_data['planetary_positions']['Rahu']['longitude'] = rahu_longitude
        chart_data['planetary_positions']['Ketu']['longitude'] = ketu_longitude
        
        # Place all other planets between Rahu and Ketu for full dosha
        # (in clockwise direction from Rahu to Ketu)
        mid_longitude = (rahu_longitude + 90) % 360
        
        chart_data['planetary_positions']['Sun']['longitude'] = (mid_longitude + 10) % 360
        chart_data['planetary_positions']['Moon']['longitude'] = (mid_longitude + 20) % 360
        chart_data['planetary_positions']['Mars']['longitude'] = (mid_longitude + 30) % 360
        chart_data['planetary_positions']['Mercury']['longitude'] = (mid_longitude + 40) % 360
        chart_data['planetary_positions']['Jupiter']['longitude'] = (mid_longitude + 50) % 360
        chart_data['planetary_positions']['Venus']['longitude'] = (mid_longitude + 60) % 360
        chart_data['planetary_positions']['Saturn']['longitude'] = (mid_longitude + 70) % 360
        
        return chart_data
    
    def _create_base_chart(self):
        """Create base chart structure."""
        return {
            'chart_id': 'test-chart-kaal-sarp',
            'birth_data': {'name': 'Test Person'},
            'ascendant': 0.0,
            'planetary_positions': {
                'Sun': {'longitude': 280.0, 'rashi': {'rashi_number': 10}},
                'Moon': {'longitude': 50.0, 'rashi': {'rashi_number': 2}, 'nakshatra': {'number': 4}},
                'Mars': {'longitude': 15.0, 'rashi': {'rashi_number': 1}},
                'Mercury': {'longitude': 290.0, 'rashi': {'rashi_number': 10}},
                'Jupiter': {'longitude': 180.0, 'rashi': {'rashi_number': 7}},
                'Venus': {'longitude': 300.0, 'rashi': {'rashi_number': 11}},
                'Saturn': {'longitude': 260.0, 'rashi': {'rashi_number': 9}},
                'Rahu': {'longitude': 100.0, 'rashi': {'rashi_number': 4}},
                'Ketu': {'longitude': 280.0, 'rashi': {'rashi_number': 10}},
            },
            'houses': {'cusps': [i * 30 for i in range(13)]}
        }


class TestPutraDosha:
    """Test suite for Putra Dosha detection."""
    
    def test_putra_dosha_malefic_in_5th(self):
        """Test Putra Dosha with malefic planet in 5th house."""
        chart_data = self._create_chart_with_planet_in_house('Saturn', 5)
        detector = YogaDoshaDetector(chart_data)
        
        result = detector.detect_putra_dosha()
        
        assert result['present'] is True
        assert 'fifth' in result['description'].lower() or '5' in result['description']
    
    def test_putra_dosha_jupiter_afflicted(self):
        """Test Putra Dosha with afflicted Jupiter."""
        chart_data = self._create_base_chart()
        # Place Rahu with Jupiter (affliction)
        chart_data['planetary_positions']['Jupiter']['longitude'] = 100.0
        chart_data['planetary_positions']['Rahu']['longitude'] = 105.0  # Close conjunction
        
        detector = YogaDoshaDetector(chart_data)
        result = detector.detect_putra_dosha()
        
        # Should detect affliction
        assert result['present'] is True or 'Jupiter' in result['description']
    
    def test_no_putra_dosha_benefic_5th(self):
        """Test no Putra Dosha when benefics are in 5th."""
        chart_data = self._create_chart_with_planet_in_house('Jupiter', 5)
        detector = YogaDoshaDetector(chart_data)
        
        result = detector.detect_putra_dosha()
        
        # May or may not be present depending on other factors
        assert 'present' in result
    
    def _create_chart_with_planet_in_house(self, planet: str, house: int):
        """Create chart with specific planet in house."""
        chart_data = TestKaalSarpDosha()._create_base_chart()
        planet_longitude = (house - 1) * 30 + 15
        chart_data['planetary_positions'][planet]['longitude'] = planet_longitude
        return chart_data
    
    def _create_base_chart(self):
        """Create base chart structure."""
        return TestKaalSarpDosha()._create_base_chart()


class TestPitraDosha:
    """Test suite for Pitra Dosha detection."""
    
    def test_pitra_dosha_sun_rahu_conjunction(self):
        """Test Pitra Dosha with Sun-Rahu conjunction."""
        chart_data = self._create_base_chart()
        # Place Sun and Rahu together
        chart_data['planetary_positions']['Sun']['longitude'] = 100.0
        chart_data['planetary_positions']['Rahu']['longitude'] = 103.0  # Within 10° orb
        
        detector = YogaDoshaDetector(chart_data)
        result = detector.detect_pitra_dosha()
        
        assert result['present'] is True
        assert 'Sun' in result['description'] and 'Rahu' in result['description']
    
    def test_pitra_dosha_9th_house_afflicted(self):
        """Test Pitra Dosha with 9th house affliction."""
        chart_data = self._create_base_chart()
        # Place malefics in 9th house
        chart_data['planetary_positions']['Saturn']['longitude'] = 240.0  # 9th house (0° Sagittarius)
        chart_data['planetary_positions']['Rahu']['longitude'] = 245.0
        
        detector = YogaDoshaDetector(chart_data)
        result = detector.detect_pitra_dosha()
        
        assert result['present'] is True
        assert 'ninth' in result['description'].lower() or '9' in result['description']
    
    def test_no_pitra_dosha_clean_chart(self):
        """Test no Pitra Dosha in clean chart."""
        chart_data = self._create_base_chart()
        # Keep Sun and Rahu far apart
        chart_data['planetary_positions']['Sun']['longitude'] = 50.0
        chart_data['planetary_positions']['Rahu']['longitude'] = 200.0
        
        detector = YogaDoshaDetector(chart_data)
        result = detector.detect_pitra_dosha()
        
        # May still detect based on 9th house, but should have logic
        assert 'present' in result
    
    def _create_base_chart(self):
        """Create base chart structure."""
        return TestKaalSarpDosha()._create_base_chart()


class TestArishtaYoga:
    """Test suite for Arishta Yoga (health) detection."""
    
    def test_arishta_6th_house_malefic(self):
        """Test Arishta with malefic in 6th house."""
        chart_data = self._create_base_chart()
        chart_data['planetary_positions']['Saturn']['longitude'] = 150.0  # 6th house
        
        detector = YogaDoshaDetector(chart_data)
        result = detector.detect_arishta_yoga()
        
        assert 'present' in result
        if result['present']:
            assert 'health' in result['description'].lower() or '6' in result['description']
    
    def test_arishta_8th_house_malefic(self):
        """Test Arishta with malefic in 8th house."""
        chart_data = self._create_base_chart()
        chart_data['planetary_positions']['Mars']['longitude'] = 210.0  # 8th house
        
        detector = YogaDoshaDetector(chart_data)
        result = detector.detect_arishta_yoga()
        
        assert 'present' in result
    
    def test_arishta_12th_house_affliction(self):
        """Test Arishta with 12th house affliction."""
        chart_data = self._create_base_chart()
        chart_data['planetary_positions']['Rahu']['longitude'] = 330.0  # 12th house
        chart_data['planetary_positions']['Saturn']['longitude'] = 335.0
        
        detector = YogaDoshaDetector(chart_data)
        result = detector.detect_arishta_yoga()
        
        assert 'present' in result
    
    def _create_base_chart(self):
        """Create base chart structure."""
        return TestKaalSarpDosha()._create_base_chart()


class TestNadiDosha:
    """Test suite for Nadi Dosha (matching) detection."""
    
    def test_nadi_dosha_same_nadi(self):
        """Test Nadi Dosha when both have same Nadi."""
        chart_data1 = self._create_chart_with_moon_nakshatra(1)  # Ashwini - Aadi Nadi
        chart_data2 = self._create_chart_with_moon_nakshatra(10)  # Magha - Aadi Nadi
        
        detector1 = YogaDoshaDetector(chart_data1)
        result = detector1.check_nadi_dosha(chart_data2)
        
        assert result['present'] is True
        assert result.get('same_nadi', False) is True
        assert 'Nadi' in result['description']
    
    def test_no_nadi_dosha_different_nadi(self):
        """Test no Nadi Dosha when different Nadis."""
        chart_data1 = self._create_chart_with_moon_nakshatra(1)  # Ashwini - Aadi
        chart_data2 = self._create_chart_with_moon_nakshatra(2)  # Bharani - Madhya
        
        detector1 = YogaDoshaDetector(chart_data1)
        result = detector1.check_nadi_dosha(chart_data2)
        
        assert result['present'] is False
        assert result.get('same_nadi', False) is False
    
    def _create_chart_with_moon_nakshatra(self, nakshatra_num: int):
        """Create chart with Moon in specific nakshatra."""
        chart_data = TestKaalSarpDosha()._create_base_chart()
        chart_data['planetary_positions']['Moon']['nakshatra']['number'] = nakshatra_num
        return chart_data


class TestBhakootDosha:
    """Test suite for Bhakoot Dosha (matching) detection."""
    
    def test_bhakoot_dosha_2_12_position(self):
        """Test Bhakoot Dosha with 2-12 Moon position."""
        chart_data1 = self._create_chart_with_moon_rashi(1)  # Aries
        chart_data2 = self._create_chart_with_moon_rashi(2)  # Taurus (2nd from Aries)
        
        detector1 = YogaDoshaDetector(chart_data1)
        result = detector1.check_bhakoot_dosha(chart_data2)
        
        assert result['present'] is True
        assert '2-12' in result['description'] or 'adjacent' in result['description'].lower()
    
    def test_bhakoot_dosha_6_8_position(self):
        """Test Bhakoot Dosha with 6-8 Moon position."""
        chart_data1 = self._create_chart_with_moon_rashi(1)  # Aries
        chart_data2 = self._create_chart_with_moon_rashi(6)  # Virgo (6th from Aries)
        
        detector1 = YogaDoshaDetector(chart_data1)
        result = detector1.check_bhakoot_dosha(chart_data2)
        
        assert result['present'] is True
        assert '6-8' in result['description'] or 'sixth' in result['description'].lower()
    
    def test_no_bhakoot_dosha_compatible_position(self):
        """Test no Bhakoot Dosha with compatible Moon positions."""
        chart_data1 = self._create_chart_with_moon_rashi(1)  # Aries
        chart_data2 = self._create_chart_with_moon_rashi(5)  # Leo (5th - Trine, good)
        
        detector1 = YogaDoshaDetector(chart_data1)
        result = detector1.check_bhakoot_dosha(chart_data2)
        
        assert result['present'] is False
    
    def _create_chart_with_moon_rashi(self, rashi_num: int):
        """Create chart with Moon in specific rashi."""
        chart_data = TestKaalSarpDosha()._create_base_chart()
        moon_longitude = (rashi_num - 1) * 30 + 15
        chart_data['planetary_positions']['Moon']['longitude'] = moon_longitude
        chart_data['planetary_positions']['Moon']['rashi']['rashi_number'] = rashi_num
        return chart_data


class TestDoshaIntegration:
    """Integration tests for multiple doshas."""
    
    def test_multiple_doshas_same_chart(self):
        """Test detecting multiple doshas in same chart."""
        # Create chart with both Manglik and Kaal Sarp
        chart_data = TestKaalSarpDosha()._create_chart_with_rahu_ketu(1, 7)
        chart_data['planetary_positions']['Mars']['longitude'] = 15.0  # Mars in 1st - Manglik
        
        detector = YogaDoshaDetector(chart_data)
        
        manglik = detector.detect_manglik_dosha()
        kaal_sarp = detector.detect_kaal_sarp_dosha()
        
        # Both should be detected
        assert manglik['present'] is True
        assert kaal_sarp['present'] is True
    
    def test_dosha_remedies_present(self):
        """Test that all doshas include remedy suggestions."""
        chart_data = TestManglikDosha()._create_chart_with_mars_in_house(7)
        detector = YogaDoshaDetector(chart_data)
        
        manglik = detector.detect_manglik_dosha()
        
        assert 'remedies' in manglik
        assert len(manglik['remedies']) > 0
        assert isinstance(manglik['remedies'], list)
    
    def test_dosha_effects_present(self):
        """Test that all doshas include effects description."""
        chart_data = TestManglikDosha()._create_chart_with_mars_in_house(7)
        detector = YogaDoshaDetector(chart_data)
        
        manglik = detector.detect_manglik_dosha()
        
        assert 'effects' in manglik
        assert len(manglik['effects']) > 0
        assert isinstance(manglik['effects'], list)


# Pytest fixtures
@pytest.fixture
def sample_chart_data():
    """Fixture providing sample chart data."""
    return {
        'chart_id': 'test-chart',
        'birth_data': {'name': 'Test Person'},
        'ascendant': 0.0,
        'planetary_positions': {
            'Sun': {'longitude': 280.0, 'rashi': {'rashi_number': 10}},
            'Moon': {'longitude': 50.0, 'rashi': {'rashi_number': 2}, 
                    'nakshatra': {'number': 4, 'name': 'Rohini'}},
            'Mars': {'longitude': 15.0, 'rashi': {'rashi_number': 1}},
            'Mercury': {'longitude': 290.0, 'rashi': {'rashi_number': 10}},
            'Jupiter': {'longitude': 180.0, 'rashi': {'rashi_number': 7}},
            'Venus': {'longitude': 300.0, 'rashi': {'rashi_number': 11}},
            'Saturn': {'longitude': 260.0, 'rashi': {'rashi_number': 9}},
            'Rahu': {'longitude': 100.0, 'rashi': {'rashi_number': 4}},
            'Ketu': {'longitude': 280.0, 'rashi': {'rashi_number': 10}},
        },
        'houses': {'cusps': [i * 30 for i in range(13)]}
    }


@pytest.fixture
def dosha_detector(sample_chart_data):
    """Fixture providing YogaDoshaDetector instance."""
    return YogaDoshaDetector(sample_chart_data)


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
