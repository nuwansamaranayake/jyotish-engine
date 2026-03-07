"""
Transit Calculator for Vedic Astrology.

Calculates current and future planetary transits, their aspects to natal chart,
and predicts timing for significant events.
"""

from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import logging
import swisseph as swe

logger = logging.getLogger(__name__)


class TransitCalculator:
    """Calculate planetary transits and their effects."""
    
    # Planet speeds (average degrees per day)
    PLANET_SPEEDS = {
        'Sun': 1.0,
        'Moon': 13.2,
        'Mars': 0.5,
        'Mercury': 1.0,
        'Jupiter': 0.08,
        'Venus': 1.0,
        'Saturn': 0.03,
        'Rahu': -0.05,  # Retrograde
        'Ketu': -0.05   # Retrograde
    }
    
    # Orbs for aspects (in degrees)
    ASPECT_ORBS = {
        'conjunction': 8,
        'opposition': 8,
        'trine': 6,
        'square': 6,
        'sextile': 4
    }
    
    def __init__(self, ephemeris_path: str = None):
        """Initialize transit calculator."""
        if ephemeris_path:
            swe.set_ephe_path(ephemeris_path)
    
    def calculate_current_transits(
        self,
        natal_positions: Dict[str, float],
        natal_houses: List[float],
        current_date: datetime = None
    ) -> Dict[str, Any]:
        """
        Calculate current planetary transits and their aspects to natal chart.
        
        Args:
            natal_positions: Natal planetary positions (longitude in degrees)
            natal_houses: Natal house cusps
            current_date: Date for transit calculation (default: now)
            
        Returns:
            Complete transit data with aspects and interpretations
        """
        if current_date is None:
            current_date = datetime.now()
        
        try:
            # Calculate current planetary positions
            current_positions = self._calculate_positions(current_date)
            
            # Calculate aspects to natal chart
            aspects = self._calculate_aspects(current_positions, natal_positions)
            
            # Determine houses transited
            transit_houses = self._calculate_transit_houses(current_positions, natal_houses)
            
            # Generate interpretations
            interpretations = self._generate_transit_interpretations(
                aspects, transit_houses, current_positions, natal_positions
            )
            
            return {
                'date': current_date.isoformat(),
                'current_positions': current_positions,
                'transit_houses': transit_houses,
                'aspects': aspects,
                'interpretations': interpretations,
                'significant_transits': self._identify_significant_transits(aspects)
            }
            
        except Exception as e:
            logger.error(f"Transit calculation failed: {e}", exc_info=True)
            raise
    
    def calculate_future_transits(
        self,
        natal_positions: Dict[str, float],
        natal_houses: List[float],
        start_date: datetime,
        days_ahead: int = 365
    ) -> List[Dict[str, Any]]:
        """
        Calculate future significant transits.
        
        Args:
            natal_positions: Natal planetary positions
            natal_houses: Natal house cusps
            start_date: Starting date for projection
            days_ahead: Number of days to calculate ahead
            
        Returns:
            List of significant transit events
        """
        significant_events = []
        current_date = start_date
        end_date = start_date + timedelta(days=days_ahead)
        
        # Sample at appropriate intervals based on slowest planets
        sample_days = 1  # Daily for fast planets, will aggregate slow planets
        
        previous_aspects = {}
        
        while current_date <= end_date:
            try:
                transits = self.calculate_current_transits(
                    natal_positions, natal_houses, current_date
                )
                
                # Check for aspect formations/separations
                for aspect in transits['aspects']:
                    aspect_key = f"{aspect['transiting_planet']}_{aspect['natal_planet']}_{aspect['aspect_type']}"
                    
                    if aspect_key not in previous_aspects and aspect['is_exact']:
                        # New exact aspect forming
                        significant_events.append({
                            'date': current_date.isoformat(),
                            'event_type': 'aspect',
                            'description': f"{aspect['transiting_planet']} {aspect['aspect_type']} natal {aspect['natal_planet']}",
                            'orb': aspect['orb'],
                            'significance': self._rate_aspect_significance(aspect),
                            'interpretation': aspect.get('interpretation', '')
                        })
                        previous_aspects[aspect_key] = True
                
                # Check for sign changes (especially slow planets)
                if current_date > start_date:
                    for planet, pos in transits['current_positions'].items():
                        prev_transits = self.calculate_current_transits(
                            natal_positions, natal_houses, 
                            current_date - timedelta(days=sample_days)
                        )
                        prev_pos = prev_transits['current_positions'].get(planet)
                        
                        if prev_pos:
                            prev_sign = int(prev_pos / 30)
                            curr_sign = int(pos / 30)
                            
                            if prev_sign != curr_sign and planet in ['Jupiter', 'Saturn', 'Rahu', 'Ketu']:
                                significant_events.append({
                                    'date': current_date.isoformat(),
                                    'event_type': 'sign_change',
                                    'description': f"{planet} enters {self._get_sign_name(curr_sign)}",
                                    'significance': 'high' if planet in ['Saturn', 'Rahu', 'Ketu'] else 'medium',
                                    'interpretation': self._interpret_sign_change(planet, curr_sign)
                                })
                
                current_date += timedelta(days=sample_days)
                
            except Exception as e:
                logger.warning(f"Transit calculation failed for {current_date}: {e}")
                current_date += timedelta(days=sample_days)
                continue
        
        # Sort by significance and date
        significant_events.sort(key=lambda x: (x['date'], x.get('significance', 'low')))
        
        return significant_events
    
    def _calculate_positions(self, date: datetime) -> Dict[str, float]:
        """Calculate current planetary positions."""
        julian_day = swe.julday(date.year, date.month, date.day, 
                                date.hour + date.minute/60.0)
        
        positions = {}
        
        # Calculate planet positions
        planet_ids = {
            'Sun': swe.SUN,
            'Moon': swe.MOON,
            'Mars': swe.MARS,
            'Mercury': swe.MERCURY,
            'Jupiter': swe.JUPITER,
            'Venus': swe.VENUS,
            'Saturn': swe.SATURN
        }
        
        for planet_name, planet_id in planet_ids.items():
            try:
                result = swe.calc_ut(julian_day, planet_id)
                positions[planet_name] = result[0][0]  # Longitude
            except Exception as e:
                logger.warning(f"Could not calculate {planet_name}: {e}")
        
        # Calculate Rahu (mean node)
        try:
            result = swe.calc_ut(julian_day, swe.MEAN_NODE)
            positions['Rahu'] = result[0][0]
            # Ketu is always 180° from Rahu
            positions['Ketu'] = (result[0][0] + 180) % 360
        except Exception as e:
            logger.warning(f"Could not calculate nodes: {e}")
        
        return positions
    
    def _calculate_aspects(
        self,
        current_positions: Dict[str, float],
        natal_positions: Dict[str, float]
    ) -> List[Dict[str, Any]]:
        """Calculate aspects between transiting and natal planets."""
        aspects = []
        
        aspect_types = {
            'conjunction': 0,
            'sextile': 60,
            'square': 90,
            'trine': 120,
            'opposition': 180
        }
        
        for trans_planet, trans_pos in current_positions.items():
            for natal_planet, natal_pos in natal_positions.items():
                # Calculate angular distance
                distance = abs(trans_pos - natal_pos)
                if distance > 180:
                    distance = 360 - distance
                
                # Check each aspect type
                for aspect_name, aspect_angle in aspect_types.items():
                    orb = abs(distance - aspect_angle)
                    max_orb = self.ASPECT_ORBS.get(aspect_name, 6)
                    
                    if orb <= max_orb:
                        is_exact = orb < 1.0
                        is_applying = self._is_aspect_applying(
                            trans_planet, trans_pos, natal_pos, aspect_angle
                        )
                        
                        aspect_data = {
                            'transiting_planet': trans_planet,
                            'natal_planet': natal_planet,
                            'aspect_type': aspect_name,
                            'orb': round(orb, 2),
                            'is_exact': is_exact,
                            'is_applying': is_applying,
                            'strength': self._calculate_aspect_strength(orb, max_orb),
                            'interpretation': self._interpret_aspect(
                                trans_planet, natal_planet, aspect_name
                            )
                        }
                        aspects.append(aspect_data)
        
        # Sort by strength (exact aspects first)
        aspects.sort(key=lambda x: (not x['is_exact'], x['orb']))
        
        return aspects
    
    def _calculate_transit_houses(
        self,
        current_positions: Dict[str, float],
        natal_houses: List[float]
    ) -> Dict[str, int]:
        """Determine which natal house each planet is transiting."""
        transit_houses = {}
        
        for planet, position in current_positions.items():
            house = self._find_house(position, natal_houses)
            transit_houses[planet] = house
        
        return transit_houses
    
    def _find_house(self, longitude: float, house_cusps: List[float]) -> int:
        """Find which house a longitude falls in."""
        # Whole sign system: each sign is a house
        asc_sign = int(house_cusps[0] / 30)
        planet_sign = int(longitude / 30)
        
        house = ((planet_sign - asc_sign) % 12) + 1
        return house
    
    def _is_aspect_applying(
        self,
        planet: str,
        planet_pos: float,
        target_pos: float,
        aspect_angle: float
    ) -> bool:
        """Determine if aspect is applying (getting closer) or separating."""
        speed = self.PLANET_SPEEDS.get(planet, 0.5)
        
        # Calculate where planet will be in 1 day
        future_pos = (planet_pos + speed) % 360
        
        # Calculate current and future angular distances
        current_dist = abs(planet_pos - target_pos)
        if current_dist > 180:
            current_dist = 360 - current_dist
        
        future_dist = abs(future_pos - target_pos)
        if future_dist > 180:
            future_dist = 360 - future_dist
        
        current_orb = abs(current_dist - aspect_angle)
        future_orb = abs(future_dist - aspect_angle)
        
        return future_orb < current_orb
    
    def _calculate_aspect_strength(self, orb: float, max_orb: float) -> str:
        """Calculate aspect strength based on orb."""
        percentage = (orb / max_orb) * 100
        
        if percentage < 20:
            return 'very_strong'
        elif percentage < 50:
            return 'strong'
        elif percentage < 75:
            return 'moderate'
        else:
            return 'weak'
    
    def _interpret_aspect(
        self,
        trans_planet: str,
        natal_planet: str,
        aspect_type: str
    ) -> str:
        """Generate interpretation for an aspect."""
        aspect_meanings = {
            'conjunction': 'activates and energizes',
            'sextile': 'brings opportunities with',
            'square': 'creates tension with',
            'trine': 'harmonizes with',
            'opposition': 'opposes and challenges'
        }
        
        action = aspect_meanings.get(aspect_type, 'aspects')
        
        return f"Transiting {trans_planet} {action} natal {natal_planet}"
    
    def _generate_transit_interpretations(
        self,
        aspects: List[Dict],
        transit_houses: Dict[str, int],
        current_positions: Dict,
        natal_positions: Dict
    ) -> List[Dict[str, Any]]:
        """Generate detailed interpretations for significant transits."""
        interpretations = []
        
        # Focus on strongest aspects
        strong_aspects = [a for a in aspects if a['strength'] in ['very_strong', 'strong']]
        
        for aspect in strong_aspects[:10]:  # Top 10
            interp = {
                'description': aspect['interpretation'],
                'planet': aspect['transiting_planet'],
                'house': transit_houses.get(aspect['transiting_planet'], 0),
                'impact': self._assess_impact(aspect),
                'timing': 'exact now' if aspect['is_exact'] else 
                         ('applying' if aspect['is_applying'] else 'separating'),
                'advice': self._generate_advice(aspect)
            }
            interpretations.append(interp)
        
        return interpretations
    
    def _assess_impact(self, aspect: Dict) -> str:
        """Assess the likely impact of an aspect."""
        if aspect['aspect_type'] in ['conjunction', 'opposition']:
            return 'high'
        elif aspect['aspect_type'] in ['square']:
            return 'medium-high'
        elif aspect['aspect_type'] in ['trine', 'sextile']:
            return 'medium'
        return 'low'
    
    def _generate_advice(self, aspect: Dict) -> str:
        """Generate practical advice for an aspect."""
        if aspect['aspect_type'] == 'square':
            return "Work through challenges; find constructive outlets for tension"
        elif aspect['aspect_type'] == 'opposition':
            return "Seek balance; integrate opposing forces"
        elif aspect['aspect_type'] == 'trine':
            return "Take advantage of opportunities; natural flow"
        elif aspect['aspect_type'] == 'conjunction':
            return "New beginnings; focus energy constructively"
        else:
            return "Be open to opportunities for growth"
    
    def _identify_significant_transits(self, aspects: List[Dict]) -> List[Dict]:
        """Identify the most significant current transits."""
        significant = []
        
        # Saturn, Jupiter, outer planets to personal planets are most significant
        important_planets = ['Saturn', 'Jupiter', 'Rahu', 'Ketu']
        personal_planets = ['Sun', 'Moon', 'Mars', 'Mercury', 'Venus']
        
        for aspect in aspects:
            if (aspect['transiting_planet'] in important_planets and
                aspect['natal_planet'] in personal_planets and
                aspect['strength'] in ['very_strong', 'strong']):
                
                significant.append({
                    'transit': f"{aspect['transiting_planet']} {aspect['aspect_type']} natal {aspect['natal_planet']}",
                    'orb': aspect['orb'],
                    'timing': 'exact' if aspect['is_exact'] else 'close',
                    'significance': 'high',
                    'interpretation': aspect['interpretation']
                })
        
        return significant
    
    def _rate_aspect_significance(self, aspect: Dict) -> str:
        """Rate the significance of an aspect for event prediction."""
        trans = aspect['transiting_planet']
        natal = aspect['natal_planet']
        aspect_type = aspect['aspect_type']
        
        # Saturn and outer planets are most significant
        if trans in ['Saturn', 'Rahu', 'Ketu']:
            if aspect_type in ['conjunction', 'opposition', 'square']:
                return 'very_high'
            return 'high'
        
        # Jupiter transits are important
        if trans == 'Jupiter':
            if aspect_type in ['conjunction', 'trine']:
                return 'high'
            return 'medium'
        
        # Other transits
        if aspect_type == 'conjunction':
            return 'medium'
        
        return 'low'
    
    def _get_sign_name(self, sign_num: int) -> str:
        """Get sign name from sign number."""
        signs = [
            'Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
            'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
        ]
        return signs[sign_num % 12]
    
    def _interpret_sign_change(self, planet: str, sign_num: int) -> str:
        """Interpret a planet's sign change."""
        sign = self._get_sign_name(sign_num)
        
        interpretations = {
            'Saturn': f"Major life restructuring as Saturn enters {sign}; 2.5 year period begins",
            'Jupiter': f"New opportunities and growth in {sign} areas; year-long transit",
            'Rahu': f"Karmic focus shifts to {sign} themes; 18-month period",
            'Ketu': f"Spiritual lessons in {sign} areas; release and detachment"
        }
        
        return interpretations.get(planet, f"{planet} brings new energy to {sign}")
