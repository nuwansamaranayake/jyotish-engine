"""
Shared Divisional Chart Service

This service provides THE canonical method for calculating divisional charts
with complete planet data (house, nakshatra, dignity, etc.).

Used by:
- Divisional Charts API (/api/v1/divisional/calculate)
- Comprehensive Chart Service
- Any other service that needs divisional charts

This ensures all divisional chart calculations use the same logic.
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime

from src.core.chart import Chart
from src.core.divisional_charts import DivisionalChartCalculator
from src.core.planets import PlanetCalculator, RASHI_NAMES

logger = logging.getLogger(__name__)


class DivisionalChartService:
    """
    Service for calculating divisional charts with complete planet data.
    
    This is the SINGLE SOURCE OF TRUTH for divisional chart calculations.
    """
    
    CHART_DIVISIONS = {
        'D1': 1, 'D2': 2, 'D3': 3, 'D4': 4, 'D5': 5, 'D6': 6,
        'D7': 7, 'D9': 9, 'D10': 10, 'D11': 11, 'D12': 12,
        'D16': 16, 'D20': 20, 'D24': 24, 'D27': 27, 'D30': 30,
        'D40': 40, 'D45': 45, 'D60': 60
    }
    
    def __init__(self):
        self.divisional_calc = DivisionalChartCalculator()
        self.planet_calc = PlanetCalculator()
    
    def calculate_divisional_chart(
        self,
        base_chart: Chart,
        chart_type: str
    ) -> Dict:
        """
        Calculate a single divisional chart with complete planet data.
        
        This method creates a complete Chart-like structure for the divisional chart
        with all planet data (house, nakshatra, dignity, rashi, etc.).
        
        Args:
            base_chart: The base D1 chart (Chart object)
            chart_type: Chart identifier (e.g., 'D9', 'D10')
            
        Returns:
            Dictionary with complete chart data including:
            - chart_name, full_name, description, division
            - ascendant, ascendant_sign
            - planetary_positions: Dict with full planet data for each planet
        """
        if chart_type not in self.CHART_DIVISIONS:
            raise ValueError(f"Unknown chart type: {chart_type}")
        
        division = self.CHART_DIVISIONS[chart_type]
        base_chart_data = base_chart.to_dict()
        
        logger.info(f"Calculating {chart_type} with complete planet data")
        
        # Calculate divisional ascendant
        asc_div_pos = self.divisional_calc.calculate_divisional_position(
            base_chart.ascendant,
            division
        )
        divisional_ascendant = asc_div_pos['divisional_longitude']
        divisional_ascendant_sign = asc_div_pos['divisional_rashi_name']
        
        # Calculate nakshatra for divisional ascendant
        asc_nakshatra_info = self._calculate_nakshatra_info(divisional_ascendant)
        
        # Build planetary positions with COMPLETE data
        planetary_positions = {}
        
        # Add Ascendant
        planetary_positions['Ascendant'] = {
            'planet': 'Ascendant',
            'longitude': divisional_ascendant,
            'longitude_in_rashi': asc_div_pos['degrees_in_rashi'],
            'latitude': 0.0,
            'speed': 0.0,
            'is_retrograde': False,
            'rashi': {
                'rashi_number': asc_div_pos['divisional_rashi_number'],
                'rashi_name': divisional_ascendant_sign,
                'rashi_lord': self._get_rashi_lord(asc_div_pos['divisional_rashi_number'] - 1),
                'degrees_in_rashi': asc_div_pos['degrees_in_rashi']
            },
            'nakshatra': asc_nakshatra_info,
            'dignity': 'Natural',
            'is_combusted': False,
            'house': 1  # Ascendant is always in house 1
        }
        
        # Track Rahu's divisional longitude for Ketu calculation
        rahu_div_longitude = None
        
        # Process all planets
        for planet_name, planet_data in base_chart_data['planetary_positions'].items():
            if planet_name == 'Ascendant':
                continue
            
            # Calculate divisional position
            if planet_name == 'Ketu' and rahu_div_longitude is not None:
                # Ketu is always 180° opposite to Rahu
                ketu_div_longitude = (rahu_div_longitude + 180.0) % 360.0
                ketu_rashi_num = int(ketu_div_longitude / 30)
                ketu_degrees_in_rashi = ketu_div_longitude % 30
                
                final_div_longitude = ketu_div_longitude
                final_rashi_name = RASHI_NAMES[ketu_rashi_num]
                final_degrees_in_rashi = ketu_degrees_in_rashi
                final_rashi_number = ketu_rashi_num + 1
            else:
                div_pos = self.divisional_calc.calculate_divisional_position(
                    planet_data['longitude'],
                    division
                )
                
                if planet_name == 'Rahu':
                    rahu_div_longitude = div_pos['divisional_longitude']
                
                final_div_longitude = div_pos['divisional_longitude']
                final_rashi_name = div_pos['divisional_rashi_name']
                final_degrees_in_rashi = div_pos['degrees_in_rashi']
                final_rashi_number = div_pos['divisional_rashi_number']
            
            # Calculate house from divisional ascendant
            planet_house = self._calculate_house_from_ascendant(
                final_div_longitude,
                divisional_ascendant
            )
            
            # Calculate dignity in divisional chart
            divisional_dignity = self._calculate_divisional_dignity(
                planet_name,
                final_rashi_name
            )
            
            # Calculate nakshatra
            div_nakshatra = self._calculate_nakshatra_info(final_div_longitude)
            
            # Build complete planet data
            planetary_positions[planet_name] = {
                'planet': planet_name,
                'longitude': final_div_longitude,
                'longitude_in_rashi': final_degrees_in_rashi,
                'latitude': planet_data.get('latitude', 0.0),
                'speed': planet_data.get('speed', 0.0),
                'is_retrograde': planet_data.get('is_retrograde', False),
                'rashi': {
                    'rashi_number': final_rashi_number,
                    'rashi_name': final_rashi_name,
                    'rashi_lord': self._get_rashi_lord(final_rashi_number - 1),
                    'degrees_in_rashi': final_degrees_in_rashi
                },
                'nakshatra': div_nakshatra,
                'dignity': divisional_dignity,
                'is_combusted': planet_data.get('is_combusted', False),
                'house': planet_house
            }
        
        # Provide an explicit lagna block for parity with comprehensive output and easier UI access
        lagna_info = {
            'longitude': divisional_ascendant,
            'longitude_in_rashi': asc_div_pos['degrees_in_rashi'],
            'rashi_number': asc_div_pos['divisional_rashi_number'],
            'rashi_name': divisional_ascendant_sign,
            'rashi_lord': self._get_rashi_lord(asc_div_pos['divisional_rashi_number'] - 1),
            'nakshatra': asc_nakshatra_info
        }

        return {
            'chart_name': chart_type,
            'full_name': self.divisional_calc.CHART_INFO[chart_type]['name'],
            'description': self.divisional_calc.CHART_INFO[chart_type]['description'],
            'division': division,
            'ascendant': divisional_ascendant,
            'ascendant_sign': divisional_ascendant_sign,
            'lagna': lagna_info,
            'planetary_positions': planetary_positions
        }
    
    def calculate_multiple_divisional_charts(
        self,
        base_chart: Chart,
        chart_types: Optional[List[str]] = None
    ) -> Dict[str, Dict]:
        """
        Calculate multiple divisional charts.
        
        Args:
            base_chart: The base D1 chart
            chart_types: List of chart types (e.g., ['D9', 'D10']) or None for defaults
            
        Returns:
            Dictionary mapping chart type to chart data
        """
        if chart_types is None:
            # Default: verified priority charts
            chart_types = ['D1', 'D3', 'D6', 'D7', 'D9', 'D10', 'D12', 'D16', 'D20', 'D24', 'D27', 'D30', 'D60']
        
        results = {}
        for chart_type in chart_types:
            try:
                results[chart_type] = self.calculate_divisional_chart(base_chart, chart_type)
                logger.info(f"Successfully calculated {chart_type}")
            except Exception as e:
                logger.error(f"Failed to calculate {chart_type}: {e}")
                results[chart_type] = None
        
        return results
    
    def _calculate_house_from_ascendant(self, longitude: float, ascendant: float) -> int:
        """Calculate which house a longitude is in relative to ascendant (Whole Sign system)."""
        planet_sign = int(longitude / 30)
        asc_sign = int(ascendant / 30)
        house_number = ((planet_sign - asc_sign) % 12) + 1
        return house_number
    
    def _calculate_divisional_dignity(self, planet: str, rashi: str) -> str:
        """Calculate planet dignity in a rashi."""
        # Simplified dignity calculation
        # In a real implementation, use the full dignity rules
        EXALTATION = {
            'Sun': 'Aries', 'Moon': 'Taurus', 'Mars': 'Capricorn',
            'Mercury': 'Virgo', 'Jupiter': 'Cancer', 'Venus': 'Pisces',
            'Saturn': 'Libra'
        }
        
        DEBILITATION = {
            'Sun': 'Libra', 'Moon': 'Scorpio', 'Mars': 'Cancer',
            'Mercury': 'Pisces', 'Jupiter': 'Capricorn', 'Venus': 'Virgo',
            'Saturn': 'Aries'
        }
        
        OWN_SIGNS = {
            'Sun': ['Leo'], 'Moon': ['Cancer'], 'Mars': ['Aries', 'Scorpio'],
            'Mercury': ['Gemini', 'Virgo'], 'Jupiter': ['Sagittarius', 'Pisces'],
            'Venus': ['Taurus', 'Libra'], 'Saturn': ['Capricorn', 'Aquarius']
        }
        
        if planet in EXALTATION and EXALTATION[planet] == rashi:
            return 'Exalted'
        elif planet in DEBILITATION and DEBILITATION[planet] == rashi:
            return 'Debilitated'
        elif planet in OWN_SIGNS and rashi in OWN_SIGNS[planet]:
            return 'Own Sign'
        else:
            return 'Natural'
    
    def _calculate_nakshatra_info(self, longitude: float) -> Dict:
        """Calculate nakshatra information for a longitude."""
        from src.core.planets import NAKSHATRA_NAMES, NAKSHATRA_LORDS
        
        nakshatra_span = 360 / 27
        nakshatra_number = int(longitude / nakshatra_span)
        degrees_in_nakshatra = longitude % nakshatra_span
        pada = int(degrees_in_nakshatra / (nakshatra_span / 4)) + 1
        
        return {
            'number': nakshatra_number + 1,
            'name': NAKSHATRA_NAMES[nakshatra_number],
            'lord': NAKSHATRA_LORDS[nakshatra_number],
            'pada': pada,
            'degrees_in_nakshatra': degrees_in_nakshatra
        }
    
    def _get_rashi_lord(self, rashi_index: int) -> str:
        """Get the lord of a rashi."""
        from src.core.planets import RASHI_LORDS
        return RASHI_LORDS[rashi_index]
