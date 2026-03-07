"""
Test script for Dynamic Transit Calculator

Tests the core functionality of the dynamic transit calculator
with various configurations and filters.
"""

import sys
from pathlib import Path
from datetime import datetime

# Add backend src to path
backend_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(backend_path))

from vedic.dynamic_transits import DynamicTransitCalculator, Granularity


def test_basic_transit_calculation():
    """Test basic transit calculation without filters."""
    print("\n" + "="*60)
    print("TEST 1: Basic Transit Calculation (All Planets, All Houses)")
    print("="*60)
    
    # Initialize calculator
    calc = DynamicTransitCalculator(ayanamsa='Lahiri')
    
    # Sample natal chart data (example positions)
    natal_positions = {
        'Sun': 120.5,      # Leo
        'Moon': 245.3,     # Sagittarius
        'Mars': 78.2,      # Gemini
        'Mercury': 135.7,  # Leo
        'Jupiter': 310.4,  # Aquarius
        'Venus': 95.6,     # Cancer
        'Saturn': 190.8,   # Libra
        'Rahu': 22.3,      # Aries
        'Ketu': 202.3      # Scorpio
    }
    
    natal_houses = [
        0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330
    ]
    
    # Calculate transits for a 2-month period
    from_date = datetime(2023, 6, 1)
    to_date = datetime(2023, 8, 1)
    
    result = calc.calculate_transits(
        from_date=from_date,
        to_date=to_date,
        natal_positions=natal_positions,
        natal_houses=natal_houses,
        granularity=Granularity.DAILY
    )
    
    # Display results
    print(f"\n📊 Metadata:")
    print(f"   Period: {result['metadata']['from_date']} to {result['metadata']['to_date']}")
    print(f"   Ayanamsa: {result['metadata']['ayanamsa']}")
    print(f"   Granularity: {result['metadata']['granularity']}")
    print(f"   Planets tracked: {len(result['metadata']['planets_tracked'])}")
    
    print(f"\n📈 Summary:")
    print(f"   Total snapshots: {result['summary']['total_snapshots']}")
    print(f"   Total events: {result['summary']['total_events']}")
    print(f"   Sign changes: {result['summary']['sign_changes']}")
    
    print(f"\n🌟 First Transit Snapshot:")
    first_transit = result['transits'][0]
    print(f"   Date: {first_transit['date']}")
    for planet_info in first_transit['planets'][:3]:  # Show first 3 planets
        print(f"   {planet_info['planet']}: {planet_info['sign']} "
              f"(House {planet_info['house']}) "
              f"{'R' if planet_info['is_retrograde'] else ''}")
    
    if first_transit.get('aspects'):
        print(f"\n   Active Aspects: {len(first_transit['aspects'])}")
        for aspect in first_transit['aspects'][:3]:  # Show first 3 aspects
            print(f"      {aspect['transiting_planet']} {aspect['aspect_type']} "
                  f"{aspect['natal_planet']} (orb: {aspect['orb']}°)")
    
    print("\n✅ Test 1 passed!\n")
    return result


def test_filtered_transit_calculation():
    """Test transit calculation with planet and house filters."""
    print("\n" + "="*60)
    print("TEST 2: Filtered Transit Calculation (Saturn, Jupiter in Houses 6, 10, 11)")
    print("="*60)
    
    calc = DynamicTransitCalculator(ayanamsa='Lahiri')
    
    natal_positions = {
        'Sun': 120.5,
        'Moon': 245.3,
        'Mars': 78.2,
        'Mercury': 135.7,
        'Jupiter': 310.4,
        'Venus': 95.6,
        'Saturn': 190.8,
        'Rahu': 22.3,
        'Ketu': 202.3
    }
    
    natal_houses = [0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330]
    
    from_date = datetime(2023, 6, 1)
    to_date = datetime(2023, 12, 31)
    
    # Filter to specific planets and houses
    result = calc.calculate_transits(
        from_date=from_date,
        to_date=to_date,
        natal_positions=natal_positions,
        natal_houses=natal_houses,
        planets=['Saturn', 'Jupiter', 'Rahu', 'Ketu'],
        houses=[6, 10, 11],
        granularity=Granularity.WEEKLY
    )
    
    print(f"\n📊 Metadata:")
    print(f"   Planets tracked: {result['metadata']['planets_tracked']}")
    print(f"   Houses focused: {result['metadata']['houses_focused']}")
    print(f"   Granularity: {result['metadata']['granularity']}")
    
    print(f"\n📈 Summary:")
    print(f"   Total snapshots: {result['summary']['total_snapshots']}")
    print(f"   Total events: {result['summary']['total_events']}")
    
    print(f"\n🔄 Sign Change Events:")
    for event in result['events'][:5]:
        print(f"   {event['date']}: {event['planet']} "
              f"{event['from_sign']} → {event['to_sign']} "
              f"({event['significance']})")
    
    print("\n✅ Test 2 passed!\n")
    return result


def test_granularity_variations():
    """Test different granularity levels."""
    print("\n" + "="*60)
    print("TEST 3: Granularity Variations")
    print("="*60)
    
    calc = DynamicTransitCalculator(ayanamsa='Lahiri')
    
    natal_positions = {
        'Sun': 120.5,
        'Moon': 245.3,
        'Saturn': 190.8
    }
    
    natal_houses = [0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330]
    
    from_date = datetime(2023, 6, 1)
    to_date = datetime(2023, 6, 30)
    
    granularities = [Granularity.DAILY, Granularity.WEEKLY]
    
    for gran in granularities:
        result = calc.calculate_transits(
            from_date=from_date,
            to_date=to_date,
            natal_positions=natal_positions,
            natal_houses=natal_houses,
            planets=['Sun', 'Moon', 'Saturn'],
            granularity=gran
        )
        
        print(f"\n   Granularity: {gran.value}")
        print(f"   Snapshots: {result['summary']['total_snapshots']}")
    
    print("\n✅ Test 3 passed!\n")


def test_nakshatra_inclusion():
    """Test transit calculation with nakshatra information."""
    print("\n" + "="*60)
    print("TEST 4: Transit Calculation with Nakshatras")
    print("="*60)
    
    calc = DynamicTransitCalculator(ayanamsa='Lahiri')
    
    natal_positions = {
        'Moon': 245.3,
        'Sun': 120.5
    }
    
    natal_houses = [0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330]
    
    from_date = datetime(2023, 6, 1)
    to_date = datetime(2023, 6, 7)
    
    result = calc.calculate_transits(
        from_date=from_date,
        to_date=to_date,
        natal_positions=natal_positions,
        natal_houses=natal_houses,
        planets=['Moon', 'Sun'],
        granularity=Granularity.DAILY,
        include_nakshatras=True
    )
    
    print(f"\n🌙 Transit with Nakshatra Data:")
    first_transit = result['transits'][0]
    for planet_info in first_transit['planets']:
        if 'nakshatra' in planet_info:
            print(f"   {planet_info['planet']}: {planet_info['sign']} "
                  f"| {planet_info['nakshatra']['name']} "
                  f"(Pada {planet_info['nakshatra']['pada']})")
    
    print("\n✅ Test 4 passed!\n")


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("🧪 DYNAMIC TRANSIT CALCULATOR TEST SUITE")
    print("="*60)
    
    try:
        # Run tests
        test_basic_transit_calculation()
        test_filtered_transit_calculation()
        test_granularity_variations()
        test_nakshatra_inclusion()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS PASSED!")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
