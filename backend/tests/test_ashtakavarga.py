"""
Test Ashtakavarga calculations for accuracy and completeness.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import datetime
from src.core.chart import Chart
from src.vedic.ashtakavarga import AshtakavargaCalculator


def test_ashtakavarga_calculation():
    """Test complete Ashtakavarga calculation."""
    
    print("=" * 80)
    print("ASHTAKAVARGA CALCULATION TEST")
    print("=" * 80)
    
    # Test birth data
    birth_dt = datetime(1990, 6, 15, 14, 30)
    lat = 19.0760
    lon = 72.8777
    tz = "Asia/Kolkata"
    
    print(f"\nBirth Data:")
    print(f"  Date: {birth_dt.strftime('%Y-%m-%d %H:%M')}")
    print(f"  Location: Mumbai, India ({lat}, {lon})")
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
        location_name="Mumbai, India",
        ayanamsa_type="lahiri",
        house_system="W",
        name="Ashtakavarga Test Chart"
    )
    
    chart_data = chart.calculate()
    
    print("\nPlanetary Positions:")
    for planet_name, position in chart_data['planetary_positions'].items():
        if planet_name not in ["Ascendant", "Rahu", "Ketu"]:
            house = position.get('house', 'N/A')
            rashi = position.get('rashi', {}).get('name', 'N/A')
            print(f"  {planet_name:8s}: House {house:2s}, {rashi}")
    
    # Prepare planetary positions
    print("\n" + "-" * 80)
    print("STEP 2: Calculating Ashtakavarga")
    print("-" * 80)
    
    planetary_positions = {}
    for planet_name, position in chart_data['planetary_positions'].items():
        if planet_name not in ["Ascendant", "Rahu", "Ketu"]:
            planetary_positions[planet_name] = position
    
    # Calculate Ashtakavarga
    calc = AshtakavargaCalculator()
    ashtakavarga = calc.calculate_complete_ashtakavarga(planetary_positions)
    
    # Display Bhinna Ashtakavarga
    print("\n" + "=" * 80)
    print("BHINNA ASHTAKAVARGA (Individual Planet Contributions)")
    print("=" * 80)
    
    for planet, data in ashtakavarga['bhinna_ashtakavarga'].items():
        print(f"\n{planet} Ashtakavarga:")
        print(f"  Planet in House: {data['planet_house']}")
        print(f"  Total Bindus: {data['total_bindus']}")
        print(f"  House-wise scores:")
        for house in range(1, 13):
            score = data['house_scores'][house]
            print(f"    House {house:2d}: {score} bindus")
    
    # Display Sarvashtakavarga
    print("\n" + "=" * 80)
    print("SARVASHTAKAVARGA (Combined Scores)")
    print("=" * 80)
    
    sarva = ashtakavarga['sarvashtakavarga']
    print(f"\nTotal Bindus: {sarva['total_bindus']}")
    print(f"\nHouse-wise Combined Scores:")
    
    for house in range(1, 13):
        score = sarva['house_scores'][house]
        interp = sarva['house_interpretations'][house]
        strength = interp['strength']
        interpretation = interp['interpretation']
        print(f"  House {house:2d}: {score:2d} bindus [{strength:12s}] - {interpretation}")
    
    # Display Interpretations
    print("\n" + "=" * 80)
    print("INTERPRETATIONS")
    print("=" * 80)
    
    interp = ashtakavarga['interpretations']
    
    print(f"\nOverall Chart Strength:")
    print(f"  {interp['overall']}")
    
    print(f"\nStrongest Houses (Top 3):")
    for house_info in interp['strongest_houses']:
        print(f"  House {house_info['house']:2d}: {house_info['score']} bindus - {house_info['meaning']}")
    
    print(f"\nWeakest Houses (Bottom 3):")
    for house_info in interp['weakest_houses']:
        print(f"  House {house_info['house']:2d}: {house_info['score']} bindus - {house_info['meaning']}")
        print(f"    → {house_info['recommendation']}")
    
    print(f"\nPlanetary Strength Analysis:")
    for planet, strength in interp['planetary_strength'].items():
        print(f"  {planet:8s}: {strength['total_bindus']:2d}/{strength['standard']:2d} bindus " +
              f"({strength['percentage']:5.1f}%) - {strength['strength']}")
    
    # Display Transit Scores
    print("\n" + "=" * 80)
    print("TRANSIT PREDICTIONS")
    print("=" * 80)
    
    print("\nHouse-wise Transit Guidance:")
    for house in range(1, 13):
        transit = ashtakavarga['transit_scores'][house]
        print(f"  House {house:2d}: {transit['score']:2d} bindus - {transit['transit_result']:12s}")
        print(f"    → {transit['recommendation']}")
    
    # Validation
    print("\n" + "=" * 80)
    print("VALIDATION")
    print("=" * 80)
    
    # Check total bindus for each planet
    standards = {
        "Sun": 49, "Moon": 49, "Mars": 39, "Mercury": 54,
        "Jupiter": 56, "Venus": 52, "Saturn": 39
    }
    
    print("\nBhinna Ashtakavarga Totals:")
    for planet in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]:
        if planet in ashtakavarga['bhinna_ashtakavarga']:
            actual = ashtakavarga['bhinna_ashtakavarga'][planet]['total_bindus']
            standard = standards[planet]
            print(f"  {planet:8s}: {actual:2d} bindus (standard: {standard:2d})")
    
    # Check Sarvashtakavarga total (should be sum of all Bhinna)
    bhinna_total = sum(data['total_bindus'] for data in ashtakavarga['bhinna_ashtakavarga'].values())
    sarva_total = sarva['total_bindus']
    
    print(f"\nSarvashtakavarga Total: {sarva_total} bindus")
    print(f"Sum of Bhinna Ashtakavarga: {bhinna_total} bindus")
    print(f"Match: {'✓ PASS' if bhinna_total == sarva_total else '✗ FAIL'}")
    
    # Standard expected Sarvashtakavarga total is 337
    print(f"\nStandard Expected: 337 bindus")
    print(f"Actual: {sarva_total} bindus")
    print(f"Difference: {sarva_total - 337:+d} bindus")
    
    if 310 <= sarva_total <= 365:
        print("Status: ✓ Within normal range (310-365)")
    else:
        print("Status: ⚠ Outside expected range")
    
    print("\n" + "=" * 80)
    print("TEST COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    test_ashtakavarga_calculation()
