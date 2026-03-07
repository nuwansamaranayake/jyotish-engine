"""
Timing Fusion Engine

Multi-system convergence detector for marriage timing predictions.

Integrates predictions from:
- KP (Cuspal sub-lords analysis)
- Vimshottari Dasha (particularly Venus/Jupiter periods)
- Transits (Saturn/Jupiter conjunctions, 7th lord transits)
- Jaimini Chara Dasha periods
- Yogini Dasha periods

Produces high-confidence windows where multiple systems agree.
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class ConvergenceStrength(Enum):
    """Convergence strength levels."""
    VERY_STRONG = "Very Strong"  # 4+ systems agree
    STRONG = "Strong"             # 3 systems agree
    MODERATE = "Moderate"         # 2 systems agree
    WEAK = "Weak"                 # 1 system only


@dataclass
class TimingWindow:
    """A time window for potential marriage."""
    start_date: datetime
    end_date: datetime
    systems_supporting: List[str]
    convergence_strength: ConvergenceStrength
    confidence_score: float  # 0-100
    description: str
    key_factors: List[str] = field(default_factory=list)


@dataclass
class TimingFusionResult:
    """Complete timing fusion analysis result."""
    high_probability_windows: List[TimingWindow]
    moderate_probability_windows: List[TimingWindow]
    low_probability_windows: List[TimingWindow]
    
    # System-specific timings
    kp_windows: List[Dict]
    vimshottari_windows: List[Dict]
    transit_windows: List[Dict]
    jaimini_windows: List[Dict]
    yogini_windows: List[Dict]
    
    # Overall assessment
    strongest_window: Optional[TimingWindow]
    total_windows_analyzed: int
    convergence_found: bool


class TimingFusionEngine:
    """
    Multi-system timing convergence analyzer.
    
    Identifies marriage timing windows where multiple Vedic
    astrology systems show agreement.
    """
    
    def __init__(self, chart_data: Dict):
        """Initialize with complete chart data."""
        self.chart_data = chart_data
        self.kp_analysis = chart_data.get('kp_analysis', {})
        self.dashas = chart_data.get('dashas', {})
        self.transits = chart_data.get('transits', {})
    
    def analyze_timing_windows(
        self,
        start_year: Optional[int] = None,
        end_year: Optional[int] = None
    ) -> TimingFusionResult:
        """
        Analyze timing windows for marriage.
        
        Args:
            start_year: Starting year for analysis (default: current year)
            end_year: Ending year for analysis (default: +10 years)
        """
        logger.info("Starting timing fusion analysis")
        
        # Set defaults
        if start_year is None:
            start_year = datetime.now().year
        if end_year is None:
            end_year = start_year + 10
        
        # Extract windows from each system
        kp_windows = self._extract_kp_windows(start_year, end_year)
        vimshottari_windows = self._extract_vimshottari_windows(start_year, end_year)
        transit_windows = self._extract_transit_windows(start_year, end_year)
        jaimini_windows = self._extract_jaimini_windows(start_year, end_year)
        yogini_windows = self._extract_yogini_windows(start_year, end_year)
        
        # Find convergences
        all_windows = self._find_convergences(
            kp_windows, vimshottari_windows, transit_windows,
            jaimini_windows, yogini_windows
        )
        
        # Categorize by probability
        high_prob = [w for w in all_windows if w.confidence_score >= 75]
        moderate_prob = [w for w in all_windows if 50 <= w.confidence_score < 75]
        low_prob = [w for w in all_windows if w.confidence_score < 50]
        
        # Find strongest window
        strongest = max(all_windows, key=lambda w: w.confidence_score) if all_windows else None
        
        # Check if any convergence found
        convergence_found = any(
            w.convergence_strength in [ConvergenceStrength.STRONG, ConvergenceStrength.VERY_STRONG]
            for w in all_windows
        )
        
        return TimingFusionResult(
            high_probability_windows=high_prob,
            moderate_probability_windows=moderate_prob,
            low_probability_windows=low_prob,
            kp_windows=kp_windows,
            vimshottari_windows=vimshottari_windows,
            transit_windows=transit_windows,
            jaimini_windows=jaimini_windows,
            yogini_windows=yogini_windows,
            strongest_window=strongest,
            total_windows_analyzed=len(all_windows),
            convergence_found=convergence_found
        )
    
    def _extract_kp_windows(self, start_year: int, end_year: int) -> List[Dict]:
        """Extract marriage timing windows from KP analysis."""
        windows = []
        
        # Look for 7th cusp sub-lord timings
        cusp_7 = self.kp_analysis.get('cusps', {}).get('cusp_7', {})
        sublord = cusp_7.get('sublord')
        
        if not sublord:
            return windows
        
        # Get sublord dasha periods (would need full dasha timeline)
        vimshottari = self.dashas.get('vimshottari', {})
        timeline = vimshottari.get('full_timeline', [])
        
        for period in timeline:
            # Check if this period's ruler matches 7th sublord
            if period.get('planet') == sublord:
                start = self._parse_date(period.get('start'))
                end = self._parse_date(period.get('end'))
                
                if start and end and start_year <= start.year <= end_year:
                    windows.append({
                        'start': start,
                        'end': end,
                        'planet': sublord,
                        'level': period.get('level', 'Mahadasha'),
                        'description': f"KP: {sublord} period (7th cusp sublord)"
                    })
        
        return windows
    
    def _extract_vimshottari_windows(self, start_year: int, end_year: int) -> List[Dict]:
        """Extract marriage windows from Vimshottari Dasha."""
        windows = []
        
        vimshottari = self.dashas.get('vimshottari', {})
        timeline = vimshottari.get('full_timeline', [])
        
        # Marriage-friendly planets: Venus, Jupiter, Mercury
        marriage_planets = ['Venus', 'Jupiter', 'Mercury']
        
        for period in timeline:
            planet = period.get('planet')
            if planet not in marriage_planets:
                continue
            
            start = self._parse_date(period.get('start'))
            end = self._parse_date(period.get('end'))
            
            if start and end and start_year <= start.year <= end_year:
                level = period.get('level', 'Mahadasha')
                windows.append({
                    'start': start,
                    'end': end,
                    'planet': planet,
                    'level': level,
                    'description': f"Vimshottari: {planet} {level}"
                })
        
        return windows
    
    def _extract_transit_windows(self, start_year: int, end_year: int) -> List[Dict]:
        """Extract marriage windows from transit analysis."""
        windows = []
        
        # Major transits that trigger marriage:
        # 1. Jupiter transit over 7th house or Venus
        # 2. Saturn completing return or favorable transit
        # 3. Rahu-Ketu axis shift to 1/7 or 2/8
        
        # This would require ephemeris data - placeholder for now
        # In production, integrate with Swiss Ephemeris
        
        logger.info("Transit window extraction requires ephemeris integration")
        return windows
    
    def _extract_jaimini_windows(self, start_year: int, end_year: int) -> List[Dict]:
        """Extract marriage windows from Jaimini Chara Dasha."""
        windows = []
        
        jaimini = self.dashas.get('chara_dasha', {})
        timeline = jaimini.get('full_timeline', [])
        
        # Marriage-relevant signs: 7th house, UL, 2nd from UL
        # Would need to identify these from Jaimini analysis
        
        for period in timeline:
            start = self._parse_date(period.get('start'))
            end = self._parse_date(period.get('end'))
            
            if start and end and start_year <= start.year <= end_year:
                sign = period.get('sign')
                windows.append({
                    'start': start,
                    'end': end,
                    'sign': sign,
                    'description': f"Jaimini: {sign} Chara Dasha"
                })
        
        return windows
    
    def _extract_yogini_windows(self, start_year: int, end_year: int) -> List[Dict]:
        """Extract marriage windows from Yogini Dasha."""
        windows = []
        
        yogini = self.dashas.get('yogini_dasha', {})
        timeline = yogini.get('full_timeline', [])
        
        # Favorable Yoginis for marriage: Siddha, Sankata (moderate)
        favorable_yoginis = ['Siddha']
        
        for period in timeline:
            yogini_name = period.get('yogini')
            if yogini_name not in favorable_yoginis:
                continue
            
            start = self._parse_date(period.get('start'))
            end = self._parse_date(period.get('end'))
            
            if start and end and start_year <= start.year <= end_year:
                windows.append({
                    'start': start,
                    'end': end,
                    'yogini': yogini_name,
                    'description': f"Yogini: {yogini_name} Dasha"
                })
        
        return windows
    
    def _find_convergences(
        self,
        kp_windows: List[Dict],
        vimshottari_windows: List[Dict],
        transit_windows: List[Dict],
        jaimini_windows: List[Dict],
        yogini_windows: List[Dict]
    ) -> List[TimingWindow]:
        """Find time periods where multiple systems converge."""
        all_system_windows = [
            ('KP', kp_windows),
            ('Vimshottari', vimshottari_windows),
            ('Transits', transit_windows),
            ('Jaimini', jaimini_windows),
            ('Yogini', yogini_windows)
        ]
        
        convergence_windows = []
        
        # Create unified timeline
        all_dates = set()
        for system_name, windows in all_system_windows:
            for window in windows:
                all_dates.add(window['start'])
                all_dates.add(window['end'])
        
        if not all_dates:
            return []
        
        sorted_dates = sorted(all_dates)
        
        # Check each time segment for overlaps
        for i in range(len(sorted_dates) - 1):
            segment_start = sorted_dates[i]
            segment_end = sorted_dates[i + 1]
            
            # Find which systems support this segment
            supporting_systems = []
            factors = []
            
            for system_name, windows in all_system_windows:
                for window in windows:
                    if window['start'] <= segment_start and window['end'] >= segment_end:
                        supporting_systems.append(system_name)
                        factors.append(window['description'])
                        break
            
            if len(supporting_systems) >= 2:  # At least 2 systems agree
                # Determine convergence strength
                if len(supporting_systems) >= 4:
                    strength = ConvergenceStrength.VERY_STRONG
                    confidence = 90 + len(supporting_systems)
                elif len(supporting_systems) == 3:
                    strength = ConvergenceStrength.STRONG
                    confidence = 75
                else:
                    strength = ConvergenceStrength.MODERATE
                    confidence = 55
                
                description = f"{len(supporting_systems)} systems converge: {', '.join(supporting_systems)}"
                
                convergence_windows.append(TimingWindow(
                    start_date=segment_start,
                    end_date=segment_end,
                    systems_supporting=supporting_systems,
                    convergence_strength=strength,
                    confidence_score=min(confidence, 100),
                    description=description,
                    key_factors=factors
                ))
        
        return convergence_windows
    
    def _parse_date(self, date_str: Optional[str]) -> Optional[datetime]:
        """Parse date string to datetime."""
        if not date_str:
            return None
        
        try:
            # Try multiple formats
            for fmt in ['%Y-%m-%d', '%Y-%m-%d %H:%M:%S', '%d-%m-%Y']:
                try:
                    return datetime.strptime(date_str, fmt)
                except ValueError:
                    continue
            return None
        except Exception as e:
            logger.error(f"Error parsing date {date_str}: {e}")
            return None


def analyze_marriage_timing(
    chart_data: Dict,
    start_year: Optional[int] = None,
    end_year: Optional[int] = None
) -> TimingFusionResult:
    """Convenience function for timing fusion analysis."""
    engine = TimingFusionEngine(chart_data)
    return engine.analyze_timing_windows(start_year, end_year)
