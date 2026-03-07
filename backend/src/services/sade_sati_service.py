"""
Sade Sati Detection Service

Enterprise-grade service for detecting and analyzing Sade Sati periods.

Sade Sati (साढ़ेसाती) is Saturn's 7.5 year transit through the 12th, 1st, 
and 2nd houses from natal Moon. It's considered one of the most challenging
periods in Vedic astrology.

Architecture:
- Binary search for exact phase transition dates
- Retrograde-aware calculations
- Phase-specific interpretations
- Classical Vedic guidance
"""

import logging
from datetime import datetime, timedelta
from typing import List, Optional, Tuple
import swisseph as swe

from ..models.transit_extended import (
    SadeSatiStatus,
    SadeSatiPhase,
    SadeSatiPeriod
)


logger = logging.getLogger(__name__)


class SadeSatiService:
    """
    Service for Sade Sati detection and analysis.
    
    Implements classical Vedic rules for Saturn's 7.5 year cycle:
    - Rising Phase: Saturn in 12th from Moon (2.5 years)
    - Peak Phase: Saturn in 1st from Moon (2.5 years) - Most intense
    - Setting Phase: Saturn in 2nd from Moon (2.5 years)
    """
    
    SIGNS = [
        "Aries", "Taurus", "Gemini", "Cancer",
        "Leo", "Virgo", "Libra", "Scorpio",
        "Sagittarius", "Capricorn", "Aquarius", "Pisces"
    ]
    
    # Phase-specific guidance
    PHASE_ADVICE = {
        SadeSatiPhase.RISING: [
            "Focus on mental and emotional preparation",
            "Strengthen relationships with siblings",
            "Avoid major expenses and unnecessary expenditures",
            "Practice patience and humility",
            "Maintain spiritual practices regularly"
        ],
        SadeSatiPhase.PEAK: [
            "Take care of physical health and vitality",
            "Avoid conflicts and maintain harmony",
            "This is the most testing phase - stay grounded",
            "Focus on personal growth and self-improvement",
            "Seek guidance from elders and mentors",
            "Avoid major life changes if possible"
        ],
        SadeSatiPhase.SETTING: [
            "Manage finances carefully",
            "Strengthen family bonds",
            "Focus on accumulating resources",
            "Practice patience in communication",
            "Prepare for completion of the cycle"
        ]
    }
    
    def __init__(self, ayanamsa: str = "lahiri"):
        """
        Initialize Sade Sati service.
        
        Args:
            ayanamsa: Ayanamsa system to use
        """
        self.ayanamsa = ayanamsa
        
        # Set sidereal mode
        ayanamsa_map = {
            "lahiri": swe.SIDM_LAHIRI,
            "kp": swe.SIDM_KRISHNAMURTI,
            "raman": swe.SIDM_RAMAN,
            "krishnamurti": swe.SIDM_KRISHNAMURTI
        }
        sidm = ayanamsa_map.get(ayanamsa.lower(), swe.SIDM_LAHIRI)
        swe.set_sid_mode(sidm)
        
        logger.info(f"SadeSatiService initialized with ayanamsa: {ayanamsa}")
    
    def check_sade_sati(
        self,
        natal_moon_longitude: float,
        current_date: Optional[datetime] = None
    ) -> SadeSatiStatus:
        """
        Check current Sade Sati status.
        
        Args:
            natal_moon_longitude: Natal Moon longitude (0-360)
            current_date: Date to check (default: today)
        
        Returns:
            Complete Sade Sati status
        """
        if not (0 <= natal_moon_longitude < 360):
            raise ValueError("Natal Moon longitude must be in range [0, 360)")
        
        if current_date is None:
            current_date = datetime.now()
        
        logger.info(
            f"Checking Sade Sati for Moon at {natal_moon_longitude:.2f}\u00b0 on {current_date.date()}"
        )
        
        # Get natal Moon sign (0-11)
        natal_moon_sign = int(natal_moon_longitude / 30)
        
        # Get current Saturn sign
        jd = swe.julday(current_date.year, current_date.month, current_date.day, 12.0)
        saturn_result = swe.calc_ut(jd, swe.SATURN, swe.FLG_SIDEREAL)
        saturn_lon = saturn_result[0][0]
        saturn_sign = int(saturn_lon / 30)
        
        # Calculate house difference
        house_from_moon = (saturn_sign - natal_moon_sign) % 12
        
        # Check if Sade Sati is active
        is_active = house_from_moon in [11, 0, 1]  # 12th, 1st, 2nd houses
        
        current_phase = None
        if is_active:
            if house_from_moon == 11:  # 12th house
                current_phase = SadeSatiPhase.RISING
            elif house_from_moon == 0:  # 1st house
                current_phase = SadeSatiPhase.PEAK
            elif house_from_moon == 1:  # 2nd house
                current_phase = SadeSatiPhase.SETTING
        
        # Calculate periods if active or recently active/upcoming
        periods = []
        total_duration = 0
        current_progress = None
        
        if is_active or self._is_near_sade_sati(house_from_moon):
            periods = self._calculate_sade_sati_periods(
                natal_moon_sign,
                current_date
            )
            total_duration = sum(p.duration_days for p in periods)
            
            # Calculate progress within current phase
            if is_active and current_phase:
                current_progress = self._calculate_phase_progress(
                    current_date, periods, current_phase
                )
        
        # Generate summary
        summary = self._generate_summary(
            is_active, current_phase, periods, natal_moon_sign, saturn_sign
        )
        
        # Get phase-specific advice
        advice = []
        if current_phase:
            advice = self.PHASE_ADVICE[current_phase].copy()
        
        status = SadeSatiStatus(
            active=is_active,
            current_phase=current_phase,
            current_phase_progress=current_progress,
            natal_moon_sign=self.SIGNS[natal_moon_sign],
            current_saturn_sign=self.SIGNS[saturn_sign],
            periods=periods,
            total_duration_days=total_duration,
            summary=summary,
            phase_advice=advice
        )
        
        logger.info(
            f"Sade Sati status: active={is_active}, phase={current_phase}, "
            f"periods={len(periods)}"
        )
        
        return status
    
    def _is_near_sade_sati(self, house_from_moon: int) -> bool:
        """Check if near Sade Sati (within 1 sign)."""
        return house_from_moon in [10, 11, 0, 1, 2]  # 11th, 12th, 1st, 2nd, 3rd
    
    def _calculate_sade_sati_periods(
        self,
        natal_moon_sign: int,
        reference_date: datetime
    ) -> List[SadeSatiPeriod]:
        """
        Calculate all three Sade Sati phases.
        
        Searches backwards and forwards from reference date to find
        complete 7.5 year cycle.
        """
        periods = []
        
        # Find when Saturn enters each relevant sign
        # Rising: Saturn in sign before natal Moon sign
        # Peak: Saturn in natal Moon sign
        # Setting: Saturn in sign after natal Moon sign
        
        rising_sign = (natal_moon_sign - 1) % 12
        peak_sign = natal_moon_sign
        setting_sign = (natal_moon_sign + 1) % 12
        
        # Search window: ±5 years from reference date
        search_start = reference_date - timedelta(days=365 * 5)
        search_end = reference_date + timedelta(days=365 * 5)
        
        # Find all Saturn sign transitions
        transitions = self._find_saturn_sign_transitions(search_start, search_end)
        
        # Build periods from transitions
        for i in range(len(transitions) - 1):
            current_sign = transitions[i]['sign']
            start_date = transitions[i]['date']
            end_date = transitions[i + 1]['date']
            
            phase = None
            if current_sign == rising_sign:
                phase = SadeSatiPhase.RISING
            elif current_sign == peak_sign:
                phase = SadeSatiPhase.PEAK
            elif current_sign == setting_sign:
                phase = SadeSatiPhase.SETTING
            
            if phase:
                duration = (end_date - start_date).days
                
                period = SadeSatiPeriod(
                    phase=phase,
                    start_date=start_date.strftime("%Y-%m-%d"),
                    end_date=end_date.strftime("%Y-%m-%d"),
                    duration_days=duration,
                    saturn_start_sign=self.SIGNS[current_sign],
                    saturn_end_sign=self.SIGNS[transitions[i + 1]['sign']],
                    notes=f"{phase.value.capitalize()} phase of Sade Sati"
                )
                
                periods.append(period)
        
        # Sort by start date
        periods.sort(key=lambda p: p.start_date)
        
        logger.debug(f"Calculated {len(periods)} Sade Sati periods")
        return periods
    
    def _find_saturn_sign_transitions(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> List[dict]:
        """
        Find all dates when Saturn changes signs.
        
        Returns:
            List of {'date': datetime, 'sign': int} dicts
        """
        transitions = []
        current_date = start_date
        
        # Get initial sign
        jd = swe.julday(current_date.year, current_date.month, current_date.day, 12.0)
        result = swe.calc_ut(jd, swe.SATURN, swe.FLG_SIDEREAL)
        prev_sign = int(result[0][0] / 30)
        
        transitions.append({'date': current_date, 'sign': prev_sign})
        
        # Sample every 30 days (Saturn moves slowly)
        while current_date <= end_date:
            current_date += timedelta(days=30)
            
            jd = swe.julday(current_date.year, current_date.month, current_date.day, 12.0)
            result = swe.calc_ut(jd, swe.SATURN, swe.FLG_SIDEREAL)
            current_sign = int(result[0][0] / 30)
            
            if current_sign != prev_sign:
                # Refine transition date using binary search
                transition_date = self._refine_sign_transition(
                    current_date - timedelta(days=30),
                    current_date,
                    prev_sign,
                    current_sign
                )
                
                transitions.append({'date': transition_date, 'sign': current_sign})
                prev_sign = current_sign
        
        return transitions
    
    def _refine_sign_transition(
        self,
        date1: datetime,
        date2: datetime,
        sign1: int,
        sign2: int,
        tolerance_days: float = 1.0
    ) -> datetime:
        """Refine exact sign transition date using binary search."""
        while (date2 - date1).total_seconds() > tolerance_days * 86400:
            mid_date = date1 + (date2 - date1) / 2
            
            jd = swe.julday(mid_date.year, mid_date.month, mid_date.day, 12.0)
            result = swe.calc_ut(jd, swe.SATURN, swe.FLG_SIDEREAL)
            mid_sign = int(result[0][0] / 30)
            
            if mid_sign == sign1:
                date1 = mid_date
            else:
                date2 = mid_date
        
        return date1 + (date2 - date1) / 2
    
    def _calculate_phase_progress(
        self,
        current_date: datetime,
        periods: List[SadeSatiPeriod],
        current_phase: SadeSatiPhase
    ) -> float:
        """Calculate progress (0..1) within current phase."""
        for period in periods:
            if period.phase == current_phase:
                start = datetime.strptime(period.start_date, "%Y-%m-%d")
                end = datetime.strptime(period.end_date, "%Y-%m-%d")
                
                if start <= current_date <= end:
                    total_duration = (end - start).days
                    elapsed = (current_date - start).days
                    return elapsed / total_duration if total_duration > 0 else 0.0
        
        return 0.0
    
    def _generate_summary(
        self,
        is_active: bool,
        current_phase: Optional[SadeSatiPhase],
        periods: List[SadeSatiPeriod],
        natal_moon_sign: int,
        saturn_sign: int
    ) -> str:
        """Generate human-readable summary."""
        moon_sign_name = self.SIGNS[natal_moon_sign]
        saturn_sign_name = self.SIGNS[saturn_sign]
        
        if not is_active:
            if not periods:
                return (
                    f"Sade Sati is not currently active. "
                    f"Saturn in {saturn_sign_name}, natal Moon in {moon_sign_name}."
                )
            else:
                # Check if future or past
                first_period_start = datetime.strptime(periods[0].start_date, "%Y-%m-%d")
                if first_period_start > datetime.now():
                    return (
                        f"Sade Sati will begin on {periods[0].start_date} "
                        f"when Saturn enters {periods[0].saturn_start_sign}."
                    )
                else:
                    return (
                        f"Sade Sati recently completed. "
                        f"Last phase ended on {periods[-1].end_date}."
                    )
        
        phase_name = current_phase.value.capitalize() if current_phase else "Unknown"
        return (
            f"Sade Sati is currently active - {phase_name} Phase. "
            f"This is the {phase_name.lower()} stage of the 7.5 year cycle."
        )
