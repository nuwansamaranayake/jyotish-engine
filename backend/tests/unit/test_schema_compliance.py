"""
Unit tests for API specification compliance.

Tests the new schema transformations, planet models, chart structures,
and backward compatibility.
"""

import pytest
from datetime import datetime, date
from pydantic import ValidationError

from src.models.comprehensive_chart import (
    NakshatraInfo, PlanetInChart, Charts, Chart, HouseInfo
)
from src.utils.schema_transformer import (
    get_sign_index,
    get_nakshatra_number,
    transform_planet_data,
    normalize_dasha_dates,
    to_iso_date,
    add_backward_compatibility_fields,
    get_divisional_chart_map,
    get_divisional_chart_descriptions,
    DEFAULT_CHARTS,
    SIGN_TO_INDEX,
    NAKSHATRA_TO_NUMBER
)


class TestSignIndexMapping:
    """Test sign name to index conversions."""
    
    def test_all_signs_mapped(self):
        """Test all 12 zodiac signs have valid indices."""
        signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
                "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
        
        for i, sign in enumerate(signs, 1):
            assert get_sign_index(sign) == i
    
    def test_aries_is_one(self):
        """Test Aries is index 1."""
        assert get_sign_index("Aries") == 1
    
    def test_pisces_is_twelve(self):
        """Test Pisces is index 12."""
        assert get_sign_index("Pisces") == 12
    
    def test_unknown_sign_defaults_to_one(self):
        """Test unknown sign defaults to 1."""
        assert get_sign_index("Unknown") == 1
        assert get_sign_index("InvalidSign") == 1


class TestNakshatraNumberMapping:
    """Test nakshatra name to number conversions."""
    
    def test_ashwini_is_one(self):
        """Test Ashwini is nakshatra 1."""
        assert get_nakshatra_number("Ashwini") == 1
    
    def test_revati_is_twentyseven(self):
        """Test Revati is nakshatra 27."""
        assert get_nakshatra_number("Revati") == 27
    
    def test_shravana_is_twentytwo(self):
        """Test Shravana is nakshatra 22."""
        assert get_nakshatra_number("Shravana") == 22
    
    def test_all_nakshatras_mapped(self):
        """Test all 27 nakshatras are present."""
        assert len(NAKSHATRA_TO_NUMBER) == 27
    
    def test_unknown_nakshatra_defaults_to_one(self):
        """Test unknown nakshatra defaults to 1."""
        assert get_nakshatra_number("Unknown") == 1


class TestNakshatraInfoModel:
    """Test NakshatraInfo Pydantic model."""
    
    def test_valid_nakshatra_info(self):
        """Test creating valid NakshatraInfo."""
        nak = NakshatraInfo(number=22, name="Shravana", pada=3)
        assert nak.number == 22
        assert nak.name == "Shravana"
        assert nak.pada == 3
    
    def test_nakshatra_number_validation(self):
        """Test nakshatra number must be 1-27."""
        with pytest.raises(ValidationError):
            NakshatraInfo(number=0, name="Invalid", pada=1)
        
        with pytest.raises(ValidationError):
            NakshatraInfo(number=28, name="Invalid", pada=1)
    
    def test_pada_validation(self):
        """Test pada must be 1-4."""
        with pytest.raises(ValidationError):
            NakshatraInfo(number=1, name="Ashwini", pada=0)
        
        with pytest.raises(ValidationError):
            NakshatraInfo(number=1, name="Ashwini", pada=5)


class TestPlanetInChartModel:
    """Test updated PlanetInChart model."""
    
    def test_planet_with_new_schema(self):
        """Test planet object with all new fields."""
        planet = PlanetInChart(
            name="Sun",
            planet="Sun",
            longitude=100.5,
            longitude_in_rashi=10.5,
            sign="Leo",
            sign_name="Leo",
            sign_index=5,
            house=5,
            nakshatra=NakshatraInfo(number=10, name="Magha", pada=2),
            is_retrograde=False,
            dignity="Own Sign"
        )
        
        assert planet.name == "Sun"
        assert planet.planet == "Sun"
        assert planet.sign_name == "Leo"
        assert planet.sign_index == 5
        assert planet.nakshatra.number == 10
        assert planet.nakshatra.name == "Magha"
        assert planet.nakshatra.pada == 2
    
    def test_backward_compatibility_fields(self):
        """Test deprecated fields still work."""
        planet = PlanetInChart(
            name="Moon",
            planet="Moon",
            longitude=200.0,
            longitude_in_rashi=20.0,
            sign="Libra",
            sign_name="Libra",
            sign_index=7,
            house=10,
            nakshatra=NakshatraInfo(number=15, name="Swati", pada=1),
            is_retrograde=False,
            dignity="Neutral"
        )
        
        # Both name and planet should exist
        assert planet.name == planet.planet
        assert planet.sign == planet.sign_name


class TestTransformPlanetData:
    """Test planet data transformation function."""
    
    def test_basic_transformation(self):
        """Test basic planet data transformation."""
        input_data = {
            'planet': 'Mars',
            'longitude': 150.0,
            'sign': 'Virgo',
            'house': 3,
            'nakshatra': 'Hasta',
            'pada': 2,
            'is_retrograde': False,
            'dignity': 'Neutral'
        }
        
        result = transform_planet_data(input_data)
        
        assert result['name'] == 'Mars'
        assert result['planet'] == 'Mars'
        assert result['sign_name'] == 'Virgo'
        assert result['sign_index'] == 6
        assert result['nakshatra']['number'] == 13
        assert result['nakshatra']['name'] == 'Hasta'
        assert result['nakshatra']['pada'] == 2
    
    def test_transformation_with_nested_rashi(self):
        """Test transformation when sign is nested in rashi object."""
        input_data = {
            'planet': 'Jupiter',
            'longitude': 300.0,
            'rashi': {
                'rashi_name': 'Aquarius'
            },
            'house': 11,
            'nakshatra': 'Shatabhisha',
            'pada': 4,
            'is_retrograde': False,
            'dignity': 'Neutral'
        }
        
        result = transform_planet_data(input_data)
        
        assert result['sign_name'] == 'Aquarius'
        assert result['sign_index'] == 11


class TestDashaDateNormalization:
    """Test dasha date normalization functions."""
    
    def test_datetime_to_iso(self):
        """Test datetime conversion to ISO date."""
        dt = datetime(2025, 1, 15, 14, 30, 0)
        result = to_iso_date(dt)
        assert result == "2025-01-15"
    
    def test_date_to_iso(self):
        """Test date conversion to ISO."""
        d = date(2025, 3, 20)
        result = to_iso_date(d)
        assert result == "2025-03-20"
    
    def test_iso_string_unchanged(self):
        """Test ISO string remains unchanged."""
        iso_str = "2025-06-10"
        result = to_iso_date(iso_str)
        assert result == "2025-06-10"
    
    def test_iso_datetime_string_truncated(self):
        """Test ISO datetime string truncated to date."""
        iso_dt_str = "2025-06-10T14:30:00"
        result = to_iso_date(iso_dt_str)
        assert result == "2025-06-10"
    
    def test_normalize_nested_dasha_dates(self):
        """Test recursive date normalization."""
        dasha_data = {
            'start_date': datetime(2025, 1, 1),
            'end_date': datetime(2026, 1, 1),
            'timeline': [
                {
                    'start_date': '2025-01-01T00:00:00',
                    'end_date': '2025-06-01T00:00:00'
                },
                {
                    'start_date': datetime(2025, 6, 1),
                    'end_date': datetime(2025, 12, 31)
                }
            ]
        }
        
        result = normalize_dasha_dates(dasha_data)
        
        assert result['start_date'] == '2025-01-01'
        assert result['end_date'] == '2026-01-01'
        assert result['timeline'][0]['start_date'] == '2025-01-01'
        assert result['timeline'][1]['end_date'] == '2025-12-31'


class TestBackwardCompatibility:
    """Test backward compatibility utilities."""
    
    def test_add_compatibility_fields(self):
        """Test adding backward compatibility fields."""
        chart_data = {
            'charts': {
                'd1_lagna': {
                    'planets': [
                        {
                            'name': 'Venus',
                            'sign_name': 'Taurus',
                            'nakshatra': {'number': 4, 'name': 'Rohini', 'pada': 1}
                        }
                    ]
                }
            }
        }
        
        result = add_backward_compatibility_fields(chart_data)
        
        # Check d1_rashi alias added
        assert 'd1_rashi' in result['charts']
        
        # Check planet field added
        planet = result['charts']['d1_lagna']['planets'][0]
        assert 'planet' in planet
        assert planet['planet'] == 'Venus'
        
        # Check sign field added
        assert 'sign' in planet
        assert planet['sign'] == 'Taurus'


class TestChartsModel:
    """Test Charts model with all 12 divisional charts."""
    
    def test_charts_with_all_fields(self):
        """Test Charts model accepts all 12 divisional charts."""
        # Create a minimal chart for testing
        minimal_chart = Chart(
            type="D1",
            description="Test chart",
            planets=[],
            houses=[],
            ascendant=0.0,
            ascendant_sign="Aries"
        )
        
        charts = Charts(
            d1_lagna=minimal_chart,
            d3_drekkana=minimal_chart,
            d6_shashtamsa=minimal_chart,
            d7_saptamsa=minimal_chart,
            d9_navamsa=minimal_chart,
            d10_dasamsa=minimal_chart,
            d12_dwadasamsa=minimal_chart,
            d16_shodasamsa=minimal_chart,
            d20_vimshamsa=minimal_chart,
            d24_chaturvimshamsa=minimal_chart,
            d27_nakshatramsa=minimal_chart,
            d60_shashtiamsa=minimal_chart
        )
        
        assert charts.d1_lagna is not None
        assert charts.d9_navamsa is not None
        assert charts.d60_shashtiamsa is not None
    
    def test_optional_charts_can_be_none(self):
        """Test optional charts can be None."""
        minimal_chart = Chart(
            type="D1",
            description="Test chart",
            planets=[],
            houses=[],
            ascendant=0.0,
            ascendant_sign="Aries"
        )
        
        charts = Charts(
            d1_lagna=minimal_chart,
            d9_navamsa=minimal_chart,
            d10_dasamsa=minimal_chart
        )
        
        # These are optional
        assert charts.d3_drekkana is None
        assert charts.d6_shashtamsa is None


class TestDivisionalChartUtilities:
    """Test divisional chart utility functions."""
    
    def test_chart_map_has_all_12_charts(self):
        """Test chart map includes all 12 verified charts."""
        chart_map = get_divisional_chart_map()
        
        assert len(chart_map) == 12
        assert chart_map['D1'] == 'd1_lagna'
        assert chart_map['D9'] == 'd9_navamsa'
        assert chart_map['D60'] == 'd60_shashtiamsa'
    
    def test_chart_descriptions_has_all_12(self):
        """Test descriptions exist for all 12 charts."""
        descriptions = get_divisional_chart_descriptions()
        
        assert len(descriptions) == 12
        assert 'D1' in descriptions
        assert 'D60' in descriptions
    
    def test_default_charts_list(self):
        """Test DEFAULT_CHARTS contains all 12."""
        assert len(DEFAULT_CHARTS) == 12
        assert 'D1' in DEFAULT_CHARTS
        assert 'D60' in DEFAULT_CHARTS


class TestSignIndexValidation:
    """Test sign_index field validation."""
    
    def test_sign_index_must_be_1_to_12(self):
        """Test sign_index validation range."""
        with pytest.raises(ValidationError):
            PlanetInChart(
                name="Test",
                planet="Test",
                longitude=0,
                longitude_in_rashi=0,
                sign="Aries",
                sign_name="Aries",
                sign_index=0,  # Invalid: too low
                house=1,
                nakshatra=NakshatraInfo(number=1, name="Ashwini", pada=1),
                is_retrograde=False,
                dignity="Neutral"
            )
        
        with pytest.raises(ValidationError):
            PlanetInChart(
                name="Test",
                planet="Test",
                longitude=0,
                longitude_in_rashi=0,
                sign="Aries",
                sign_name="Aries",
                sign_index=13,  # Invalid: too high
                house=1,
                nakshatra=NakshatraInfo(number=1, name="Ashwini", pada=1),
                is_retrograde=False,
                dignity="Neutral"
            )
    
    def test_valid_sign_indices(self):
        """Test all valid sign indices work."""
        for i in range(1, 13):
            planet = PlanetInChart(
                name="Test",
                planet="Test",
                longitude=0,
                longitude_in_rashi=0,
                sign="Aries",
                sign_name="Aries",
                sign_index=i,
                house=1,
                nakshatra=NakshatraInfo(number=1, name="Ashwini", pada=1),
                is_retrograde=False,
                dignity="Neutral"
            )
            assert planet.sign_index == i


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
