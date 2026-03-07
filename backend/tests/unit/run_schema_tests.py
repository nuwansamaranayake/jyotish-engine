"""
Simple test runner for schema compliance tests (no pytest required).
"""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_path))

from datetime import datetime, date
from src.models.comprehensive_chart import NakshatraInfo, PlanetInChart, Charts, Chart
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


def test_sign_index_mapping():
    """Test sign name to index conversions."""
    print("Testing sign index mapping...")
    
    signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
            "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
    
    for i, sign in enumerate(signs, 1):
        assert get_sign_index(sign) == i, f"Failed for {sign}"
    
    assert get_sign_index("Aries") == 1
    assert get_sign_index("Pisces") == 12
    assert get_sign_index("Unknown") == 1
    
    print("✓ Sign index mapping tests passed")


def test_nakshatra_number_mapping():
    """Test nakshatra name to number conversions."""
    print("Testing nakshatra number mapping...")
    
    assert get_nakshatra_number("Ashwini") == 1
    assert get_nakshatra_number("Revati") == 27
    assert get_nakshatra_number("Shravana") == 22
    assert len(NAKSHATRA_TO_NUMBER) == 27
    assert get_nakshatra_number("Unknown") == 1
    
    print("✓ Nakshatra number mapping tests passed")


def test_nakshatra_info_model():
    """Test NakshatraInfo Pydantic model."""
    print("Testing NakshatraInfo model...")
    
    nak = NakshatraInfo(number=22, name="Shravana", pada=3)
    assert nak.number == 22
    assert nak.name == "Shravana"
    assert nak.pada == 3
    
    print("✓ NakshatraInfo model tests passed")


def test_planet_in_chart_model():
    """Test updated PlanetInChart model."""
    print("Testing PlanetInChart model...")
    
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
    
    # Test backward compatibility
    assert planet.name == planet.planet
    assert planet.sign == planet.sign_name
    
    print("✓ PlanetInChart model tests passed")


def test_transform_planet_data():
    """Test planet data transformation function."""
    print("Testing planet data transformation...")
    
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
    
    print("✓ Planet data transformation tests passed")


def test_dasha_date_normalization():
    """Test dasha date normalization functions."""
    print("Testing dasha date normalization...")
    
    # Test datetime conversion
    dt = datetime(2025, 1, 15, 14, 30, 0)
    assert to_iso_date(dt) == "2025-01-15"
    
    # Test date conversion
    d = date(2025, 3, 20)
    assert to_iso_date(d) == "2025-03-20"
    
    # Test ISO string unchanged
    assert to_iso_date("2025-06-10") == "2025-06-10"
    
    # Test ISO datetime string truncated
    assert to_iso_date("2025-06-10T14:30:00") == "2025-06-10"
    
    # Test nested normalization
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
    
    print("✓ Dasha date normalization tests passed")


def test_backward_compatibility():
    """Test backward compatibility utilities."""
    print("Testing backward compatibility...")
    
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
    
    print("✓ Backward compatibility tests passed")


def test_charts_model():
    """Test Charts model with all 12 divisional charts."""
    print("Testing Charts model...")
    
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
    
    # Test with None values for optional charts
    charts2 = Charts(
        d1_lagna=minimal_chart,
        d9_navamsa=minimal_chart,
        d10_dasamsa=minimal_chart
    )
    
    assert charts2.d3_drekkana is None
    assert charts2.d6_shashtamsa is None
    
    print("✓ Charts model tests passed")


def test_divisional_chart_utilities():
    """Test divisional chart utility functions."""
    print("Testing divisional chart utilities...")
    
    chart_map = get_divisional_chart_map()
    assert len(chart_map) == 12
    assert chart_map['D1'] == 'd1_lagna'
    assert chart_map['D9'] == 'd9_navamsa'
    assert chart_map['D60'] == 'd60_shashtiamsa'
    
    descriptions = get_divisional_chart_descriptions()
    assert len(descriptions) == 12
    assert 'D1' in descriptions
    assert 'D60' in descriptions
    
    assert len(DEFAULT_CHARTS) == 12
    assert 'D1' in DEFAULT_CHARTS
    assert 'D60' in DEFAULT_CHARTS
    
    print("✓ Divisional chart utilities tests passed")


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("Running Schema Compliance Tests")
    print("=" * 60 + "\n")
    
    try:
        test_sign_index_mapping()
        test_nakshatra_number_mapping()
        test_nakshatra_info_model()
        test_planet_in_chart_model()
        test_transform_planet_data()
        test_dasha_date_normalization()
        test_backward_compatibility()
        test_charts_model()
        test_divisional_chart_utilities()
        
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED!")
        print("=" * 60 + "\n")
        return 0
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        return 1
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
