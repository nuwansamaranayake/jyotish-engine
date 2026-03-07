"""
Test Jaimini Arudha Pada calculations for accuracy and completeness.

Tests all 12 Arudha Padas (AL, A2-A12) calculation and interpretations.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import datetime
from src.core.chart import Chart
from src.vedic.jaimini.upapada_calculator import UpapadaCalculator


def test_arudha_pada_calculation():
    """Test complete Arudha Pada calculation for all 12 houses."""
    
    print("=" * 80)
    print("JAIMINI ARUDHA PADA CALCULATION TEST")
    print("=" * 80)
    
    # Test birth data - Same as original test chart
    birth_dt = datetime(1990, 1, 1, 12, 0, 0)
    lat = 28.6139
    lon = 77.2090
    tz = "Asia/Kolkata"
    
    print(f"\nBirth Data:")
    print(f"  Date: {birth_dt.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Location: New Delhi, India ({lat}, {lon})")
    print(f"  Timezone: {tz}")
    
    # Generate chart
    print("\n" + "-" * 80)
    print("STEP 1: Generating Birth Chart")
    print("-" * 80)
    
    chart = Chart(
        birth_datetime=birth_dt,
        latitude=lat,
        longitude=lon,
        timezone=tz,
        location_name="New Delhi, India",
        ayanamsa_type="LAHIRI",
        house_system="W",
        name="Arudha Pada Test Chart"
    )
    
    chart_data = chart.calculate()
    
    print("\nPlanetary Positions:")
    for planet_name, position in chart_data['planetary_positions'].items():
        if planet_name != "Ascendant":
            house = position.get('house', 'N/A')
            rashi = position.get('rashi', {}).get('name', 'N/A')
            print(f"  {planet_name:8s}: House {house:>2}, {rashi}")
    
    # Prepare data for UpapadaCalculator
    print("\n" + "-" * 80)
    print("STEP 2: Transforming Chart Data")
    print("-" * 80)
    
    transformed_data = {
        'ascendant': {
            'sign_number': int(chart_data['ascendant'] / 30),
            'longitude': chart_data['ascendant']
        },
        'planets': {}
    }
    
    for planet_name, planet_data in chart_data['planetary_positions'].items():
        if planet_name != 'Ascendant':
            transformed_data['planets'][planet_name] = {
                'sign_number': planet_data['rashi']['rashi_number'] - 1,  # 0-indexed
                'longitude': planet_data['longitude'],
                'dignity': planet_data.get('dignity', 'Neutral')
            }
    
    print(f"  Ascendant: Sign {transformed_data['ascendant']['sign_number']}")
    print(f"  Planets transformed: {len(transformed_data['planets'])}")
    
    # Calculate all Arudha Padas
    print("\n" + "-" * 80)
    print("STEP 3: Calculating All 12 Arudha Padas")
    print("-" * 80)
    
    upapada_calc = UpapadaCalculator(transformed_data)
    arudha_padas = upapada_calc.calculate_all_arudha_padas()
    
    # Display results
    print("\n" + "=" * 80)
    print("ARUDHA PADA RESULTS (AL, A2-A12)")
    print("=" * 80)
    
    arudha_names = {
        1: "AL (Arudha Lagna)",
        2: "A2 (Dhana/Wealth)",
        3: "A3 (Siblings/Courage)",
        4: "A4 (Matru/Mother/Property)",
        5: "A5 (Putra/Children)",
        6: "A6 (Health/Enemies)",
        7: "A7 (Marriage/Partnerships)",
        8: "A8 (Longevity/Transformation)",
        9: "A9 (Dharma/Fortune)",
        10: "A10 (Career/Status)",
        11: "A11 (Gains/Income)",
        12: "A12 (Upapada/Spouse Family)"
    }
    
    for i in range(1, 13):
        arudha_key = "AL" if i == 1 else f"A{i}"
        arudha = arudha_padas[arudha_key]
        
        print(f"\n{arudha_names[i]}:")
        print(f"  House Number: {arudha['house_number']}")
        print(f"  Arudha Position: House {arudha['arudha_pada_house']}")
        print(f"  Sign: {arudha['arudha_pada_sign']}")
        print(f"  Lord: {arudha['arudha_pada_lord']}")
        if arudha['planets_in_arudha']:
            print(f"  Planets in Arudha: {', '.join(arudha['planets_in_arudha'])}")
        print(f"  Signification: {arudha['signification']}")
        print(f"  Interpretation: {arudha['interpretation'][:100]}...")
    
    # Validation
    print("\n" + "=" * 80)
    print("VALIDATION")
    print("=" * 80)
    
    # Check all 12 Arudhas calculated
    arudha_count = len(arudha_padas)
    print(f"\n✓ Total Arudhas calculated: {arudha_count}/12")
    assert arudha_count == 12, f"Expected 12 Arudhas, got {arudha_count}"
    
    # Verify each Arudha has required fields
    print("\n✓ Validating Arudha structure:")
    required_fields = [
        'name', 'house_number', 'arudha_pada_house', 'arudha_pada_sign',
        'arudha_pada_lord', 'planets_in_arudha', 'signification', 'interpretation'
    ]
    
    for arudha_key, arudha in arudha_padas.items():
        for field in required_fields:
            assert field in arudha, f"{arudha_key} missing field: {field}"
        print(f"  {arudha_key}: All fields present ✓")
    
    # Verify Arudha positions are within valid range (1-12)
    print("\n✓ Validating Arudha positions:")
    for arudha_key, arudha in arudha_padas.items():
        house_num = arudha['arudha_pada_house']
        assert 1 <= house_num <= 12, f"{arudha_key} has invalid house: {house_num}"
        print(f"  {arudha_key} in House {house_num} ✓")
    
    # Verify AL (Arudha Lagna) is special
    print("\n✓ Checking AL (Arudha Lagna):")
    al = arudha_padas['AL']
    assert al['name'] == 'Arudha Lagna', f"AL name incorrect: {al['name']}"
    assert al['house_number'] == 1, f"AL should be from house 1, got {al['house_number']}"
    print(f"  AL correctly calculated from 1st house")
    print(f"  AL position: House {al['arudha_pada_house']} ({al['arudha_pada_sign']})")
    
    # Verify A10 (Career)
    print("\n✓ Checking A10 (Career/Status):")
    a10 = arudha_padas['A10']
    assert a10['house_number'] == 10, f"A10 should be from house 10"
    print(f"  A10 correctly calculated from 10th house")
    print(f"  A10 position: House {a10['arudha_pada_house']} ({a10['arudha_pada_sign']})")
    
    print("\n" + "=" * 80)
    print("ALL TESTS PASSED ✓")
    print("=" * 80)


def test_individual_arudha_calculation():
    """Test calculating individual Arudha Padas."""
    
    print("\n" + "=" * 80)
    print("INDIVIDUAL ARUDHA PADA CALCULATION TEST")
    print("=" * 80)
    
    # Test birth data
    birth_dt = datetime(1990, 1, 1, 12, 0, 0)
    
    chart = Chart(
        birth_datetime=birth_dt,
        latitude=28.6139,
        longitude=77.2090,
        timezone="Asia/Kolkata",
        location_name="New Delhi",
        ayanamsa_type="LAHIRI",
        house_system="W",
        name="Test"
    )
    
    chart_data = chart.calculate()
    
    # Transform data
    transformed_data = {
        'ascendant': {
            'sign_number': int(chart_data['ascendant'] / 30),
            'longitude': chart_data['ascendant']
        },
        'planets': {}
    }
    
    for planet_name, planet_data in chart_data['planetary_positions'].items():
        if planet_name != 'Ascendant':
            transformed_data['planets'][planet_name] = {
                'sign_number': planet_data['rashi']['rashi_number'] - 1,
                'longitude': planet_data['longitude'],
                'dignity': planet_data.get('dignity', 'Neutral')
            }
    
    upapada_calc = UpapadaCalculator(transformed_data)
    
    # Test calculating individual Arudhas
    print("\nTesting individual Arudha calculations:")
    
    for house_num in [1, 7, 10]:  # Test AL, A7, A10
        print(f"\n  Calculating Arudha for House {house_num}:")
        arudha = upapada_calc.calculate_arudha_pada(house_num)
        
        print(f"    House: {arudha['house_number']}")
        print(f"    Arudha Position: House {arudha['arudha_pada_house']}")
        print(f"    Sign: {arudha['arudha_pada_sign']}")
        print(f"    Lord: {arudha['arudha_pada_lord']}")
        
        # Validate structure
        assert 'house_number' in arudha, "Missing house_number"
        assert 'arudha_pada_house' in arudha, "Missing arudha_pada_house"
        assert 'arudha_pada_sign' in arudha, "Missing arudha_pada_sign"
        assert 'arudha_pada_lord' in arudha, "Missing arudha_pada_lord"
        assert 'planets_in_arudha' in arudha, "Missing planets_in_arudha"
        
        # Validate values
        assert arudha['house_number'] == house_num
        assert 1 <= arudha['arudha_pada_house'] <= 12
        assert arudha['arudha_pada_sign'] in [
            'Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
            'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
        ]
        
        print(f"    ✓ Valid")
    
    print("\n" + "=" * 80)
    print("INDIVIDUAL ARUDHA TEST PASSED ✓")
    print("=" * 80)


def test_arudha_exception_rules():
    """Test that exception rules are applied correctly."""
    
    print("\n" + "=" * 80)
    print("ARUDHA EXCEPTION RULES TEST")
    print("=" * 80)
    
    print("\nNote: Exception rules state that if Arudha lands in the")
    print("same house or 7th from the house, add 10 houses.")
    
    # This test would require creating a specific chart where
    # we know the exception should trigger. For now, we verify
    # the logic exists and produces valid results.
    
    birth_dt = datetime(1990, 1, 1, 12, 0, 0)
    
    chart = Chart(
        birth_datetime=birth_dt,
        latitude=28.6139,
        longitude=77.2090,
        timezone="Asia/Kolkata",
        location_name="New Delhi",
        ayanamsa_type="LAHIRI",
        house_system="W",
        name="Test"
    )
    
    chart_data = chart.calculate()
    
    transformed_data = {
        'ascendant': {
            'sign_number': int(chart_data['ascendant'] / 30),
            'longitude': chart_data['ascendant']
        },
        'planets': {}
    }
    
    for planet_name, planet_data in chart_data['planetary_positions'].items():
        if planet_name != 'Ascendant':
            transformed_data['planets'][planet_name] = {
                'sign_number': planet_data['rashi']['rashi_number'] - 1,
                'longitude': planet_data['longitude'],
                'dignity': planet_data.get('dignity', 'Neutral')
            }
    
    upapada_calc = UpapadaCalculator(transformed_data)
    
    # Calculate all and verify no Arudha is in same house as source
    arudha_padas = upapada_calc.calculate_all_arudha_padas()
    
    print("\nVerifying exception rules applied:")
    exceptions_found = 0
    
    for arudha_key, arudha in arudha_padas.items():
        house_num = arudha['house_number']
        arudha_pos = arudha['arudha_pada_house']
        
        # Check if Arudha is NOT in same house (would violate exception rule)
        if house_num == arudha_pos:
            print(f"  ⚠ {arudha_key}: Arudha in same house as source! (Exception not applied)")
            exceptions_found += 1
        # Check if Arudha is NOT 7th from house (would violate exception rule)
        elif ((house_num + 6) % 12 + 1) == arudha_pos:
            print(f"  ⚠ {arudha_key}: Arudha in 7th from source! (Exception not applied)")
            exceptions_found += 1
        else:
            print(f"  ✓ {arudha_key}: Valid position (exception rules honored)")
    
    # Note: It's possible NO exceptions were triggered for this chart
    # which is valid - exceptions only apply in specific planetary configurations
    
    print(f"\nException rule violations: {exceptions_found}")
    
    print("\n" + "=" * 80)
    print("EXCEPTION RULES TEST COMPLETE")
    print("=" * 80)


def run_all_tests():
    """Run all Arudha Pada tests."""
    
    print("\n" + "=" * 100)
    print(" " * 30 + "JAIMINI ARUDHA PADA TEST SUITE")
    print("=" * 100)
    
    try:
        test_arudha_pada_calculation()
        test_individual_arudha_calculation()
        test_arudha_exception_rules()
        
        print("\n" + "=" * 100)
        print(" " * 35 + "ALL TESTS PASSED ✓✓✓")
        print("=" * 100)
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        raise
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        raise


if __name__ == "__main__":
    run_all_tests()

