"""
Transit Analysis Service

Enterprise-grade service layer for advanced transit analysis features.
Implements business logic with SOLID principles, comprehensive error handling,
and defensive programming practices.
"""

import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import swisseph as swe

from ..vedic.transits import TransitCalculator
from ..models.transit_extended import (
    RetrogradePeriodDetail,
    RetrogradeStatus,
    PlanetEnum,
    TransitToNatalAspect,
    HouseTransitDetail,
    SignificantDateEvent
)


logger = logging.getLogger(__name__)


class TransitAnalysisService:
    """
    Service for advanced transit analysis operations.
    
    Encapsulates complex transit calculations and interpretations
    with proper error handling and logging.
    """
    
    # Planet Swiss Ephemeris IDs
    PLANET_IDS = {
        "Sun": swe.SUN,
        "Moon": swe.MOON,
        "Mercury": swe.MERCURY,
        "Venus": swe.VENUS,
        "Mars": swe.MARS,
        "Jupiter": swe.JUPITER,
        "Saturn": swe.SATURN,
        "Rahu": swe.MEAN_NODE,
        "Ketu": -1  # Calculated as Rahu + 180°
    }
    
    # Retrograde-capable planets
    RETROGRADE_PLANETS = ["Mercury", "Venus", "Mars", "Jupiter", "Saturn"]
    
    # Vedic signs
    VEDIC_SIGNS = [
        "Aries", "Taurus", "Gemini", "Cancer",
        "Leo", "Virgo", "Libra", "Scorpio",
        "Sagittarius", "Capricorn", "Aquarius", "Pisces"
    ]
    
    def __init__(self, ayanamsa: str = "lahiri"):
        """
        Initialize the service.
        
        Args:
            ayanamsa: Ayanamsa system to use
        """
        self.ayanamsa = ayanamsa
        self.transit_calculator = TransitCalculator(ayanamsa_type=ayanamsa.upper())
        
        logger.info(f"TransitAnalysisService initialized with ayanamsa: {ayanamsa}")
    
    def calculate_retrograde_schedule(
        self,
        start_date: datetime,
        end_date: datetime,
        planets: Optional[List[str]] = None
    ) -> List[RetrogradePeriodDetail]:
        """
        Calculate retrograde periods for specified planets within date range.
        
        Args:
            start_date: Start of date range
            end_date: End of date range
            planets: Specific planets to check (default: all retrograde-capable)
        
        Returns:
            List of retrograde period details
        
        Raises:
            ValueError: If date range is invalid
        """
        if end_date <= start_date:
            raise ValueError("end_date must be after start_date")
        
        if planets is None:
            planets = self.RETROGRADE_PLANETS.copy()
        
        # Validate planets
        invalid_planets = set(planets) - set(self.RETROGRADE_PLANETS)
        if invalid_planets:
            raise ValueError(f"Invalid planets for retrograde: {invalid_planets}")
        
        logger.info(
            f"Calculating retrograde schedule for {planets} "
            f"from {start_date.date()} to {end_date.date()}"
        )
        
        all_periods = []
        
        for planet in planets:
            try:
                periods = self._find_retrograde_periods(planet, start_date, end_date)
                all_periods.extend(periods)
                logger.debug(f"Found {len(periods)} retrograde periods for {planet}")
            except Exception as e:
                logger.error(f"Error calculating retrograde for {planet}: {e}", exc_info=True)
                # Continue with other planets instead of failing completely
        
        # Sort by start date
        all_periods.sort(key=lambda p: p.retrograde_start_date)
        
        logger.info(f"Total retrograde periods found: {len(all_periods)}")
        return all_periods
    
    def _find_retrograde_periods(
        self,
        planet: str,
        start_date: datetime,
        end_date: datetime
    ) -> List[RetrogradePeriodDetail]:
        """
        Find all retrograde periods for a specific planet.
        
        Uses binary search to efficiently locate station points.
        
        Args:
            planet: Planet name
            start_date: Start date
            end_date: End date
        
        Returns:
            List of retrograde periods
        """
        planet_id = self.PLANET_IDS[planet]
        periods = []
        
        # Sample daily to detect retrograde boundaries
        current_date = start_date
        retrograde_start = None
        
        while current_date <= end_date:
            jd = swe.julday(
                current_date.year,
                current_date.month,
                current_date.day,
                current_date.hour + current_date.minute / 60.0
            )
            
            try:
                result = swe.calc_ut(jd, planet_id, swe.FLG_SIDEREAL | swe.FLG_SPEED)
                speed = result[0][3]  # Daily motion in degrees
                
                is_retrograde = speed < 0
                
                if is_retrograde and retrograde_start is None:
                    # Entering retrograde - refine the exact date
                    retrograde_start = self._refine_station_date(
                        planet_id,
                        current_date - timedelta(days=1),
                        current_date,
                        going_retrograde=True
                    )
                
                elif not is_retrograde and retrograde_start is not None:
                    # Exiting retrograde - refine the exact date
                    retrograde_end = self._refine_station_date(
                        planet_id,
                        current_date - timedelta(days=1),
                        current_date,
                        going_retrograde=False
                    )
                    
                    # Create period detail
                    period = self._create_period_detail(
                        planet,
                        retrograde_start,
                        retrograde_end
                    )
                    periods.append(period)
                    
                    retrograde_start = None
            
            except Exception as e:
                logger.warning(f"Error calculating position for {planet} on {current_date}: {e}")
            
            current_date += timedelta(days=1)
        
        # Handle case where retrograde extends beyond end_date
        if retrograde_start is not None:
            # Find actual end date (up to 1 year ahead)
            extended_end = end_date + timedelta(days=365)
            temp_date = end_date
            
            while temp_date <= extended_end:
                jd = swe.julday(temp_date.year, temp_date.month, temp_date.day, 12.0)
                try:
                    result = swe.calc_ut(jd, planet_id, swe.FLG_SIDEREAL | swe.FLG_SPEED)
                    if result[0][3] >= 0:  # Back to direct motion
                        retrograde_end = self._refine_station_date(
                            planet_id,
                            temp_date - timedelta(days=1),
                            temp_date,
                            going_retrograde=False
                        )
                        period = self._create_period_detail(planet, retrograde_start, retrograde_end)
                        periods.append(period)
                        break
                except Exception:
                    pass
                
                temp_date += timedelta(days=1)
        
        return periods
    
    def _refine_station_date(
        self,
        planet_id: int,
        date1: datetime,
        date2: datetime,
        going_retrograde: bool,
        tolerance_hours: float = 1.0
    ) -> datetime:
        """
        Refine exact station date using binary search.
        
        Args:
            planet_id: Swiss Ephemeris planet ID
            date1: Earlier date
            date2: Later date
            going_retrograde: True if entering retrograde, False if exiting
            tolerance_hours: Acceptable tolerance in hours
        
        Returns:
            Refined station date
        """
        while (date2 - date1).total_seconds() > tolerance_hours * 3600:
            mid_date = date1 + (date2 - date1) / 2
            
            jd = swe.julday(
                mid_date.year,
                mid_date.month,
                mid_date.day,
                mid_date.hour + mid_date.minute / 60.0
            )
            
            try:
                result = swe.calc_ut(jd, planet_id, swe.FLG_SIDEREAL | swe.FLG_SPEED)
                speed = result[0][3]
                
                is_retrograde = speed < 0
                
                if is_retrograde == going_retrograde:
                    date2 = mid_date
                else:
                    date1 = mid_date
            
            except Exception as e:
                logger.warning(f"Error refining station date: {e}")
                break
        
        return date1 + (date2 - date1) / 2
    
    def _create_period_detail(
        self,
        planet: str,
        start_date: datetime,
        end_date: datetime
    ) -> RetrogradePeriodDetail:
        """
        Create detailed retrograde period information.
        
        Args:
            planet: Planet name
            start_date: Retrograde start date
            end_date: Retrograde end date
        
        Returns:
            Detailed retrograde period
        """
        planet_id = self.PLANET_IDS[planet]
        
        # Get positions at start and end
        jd_start = swe.julday(
            start_date.year, start_date.month, start_date.day,
            start_date.hour + start_date.minute / 60.0
        )
        jd_end = swe.julday(
            end_date.year, end_date.month, end_date.day,
            end_date.hour + end_date.minute / 60.0
        )
        
        try:
            start_pos = swe.calc_ut(jd_start, planet_id, swe.FLG_SIDEREAL)[0][0]
            end_pos = swe.calc_ut(jd_end, planet_id, swe.FLG_SIDEREAL)[0][0]
        except Exception as e:
            logger.error(f"Error getting positions for {planet}: {e}")
            start_pos = 0.0
            end_pos = 0.0
        
        start_sign = self._get_sign(start_pos)
        end_sign = self._get_sign(end_pos)
        
        duration_days = (end_date - start_date).days
        
        # Calculate shadow periods (approximation)
        # Pre-shadow: planet moves through degrees it will retrograde over
        # Post-shadow: planet moves back through retrograde degrees
        shadow_start = start_date - timedelta(days=duration_days)
        shadow_end = end_date + timedelta(days=duration_days)
        
        # Get interpretation
        areas_affected, advice = self._get_retrograde_interpretation(planet)
        
        return RetrogradePeriodDetail(
            planet=PlanetEnum(planet),
            status=RetrogradeStatus.RETROGRADE,
            retrograde_start_date=start_date.strftime("%Y-%m-%d"),
            retrograde_end_date=end_date.strftime("%Y-%m-%d"),
            duration_days=duration_days,
            start_longitude=start_pos,
            end_longitude=end_pos,
            start_sign=start_sign,
            end_sign=end_sign,
            shadow_period_start=shadow_start.strftime("%Y-%m-%d"),
            shadow_period_end=shadow_end.strftime("%Y-%m-%d"),
            areas_affected=areas_affected,
            advice=advice
        )
    
    def _get_sign(self, longitude: float) -> str:
        """Convert longitude to Vedic sign name."""
        sign_index = int(longitude / 30)
        return self.VEDIC_SIGNS[sign_index % 12]
    
    def _get_retrograde_interpretation(self, planet: str) -> Tuple[List[str], str]:
        """
        Get interpretation for planet retrograde.
        
        Args:
            planet: Planet name
        
        Returns:
            Tuple of (areas_affected, advice)
        """
        interpretations = {
            "Mercury": (
                ["Communication", "Technology", "Travel", "Contracts", "Learning"],
                "Review rather than initiate. Back up data. Clarify communications. "
                "Avoid signing major contracts if possible."
            ),
            "Venus": (
                ["Relationships", "Finances", "Aesthetics", "Values", "Creativity"],
                "Reflect on relationships and values. Avoid major financial decisions. "
                "Reassess what brings you joy."
            ),
            "Mars": (
                ["Energy", "Action", "Conflict", "Passion", "Initiative"],
                "Channel aggression constructively. Review strategies before acting. "
                "Patience with delays in projects."
            ),
            "Jupiter": (
                ["Growth", "Wisdom", "Expansion", "Philosophy", "Higher Learning"],
                "Reflect on beliefs and life direction. Internal spiritual growth. "
                "Reassess long-term goals."
            ),
            "Saturn": (
                ["Responsibility", "Structure", "Discipline", "Karma", "Limitations"],
                "Review commitments and structures. Address karmic lessons. "
                "Strengthen foundations through introspection."
            )
        }
        
        return interpretations.get(planet, (["General life areas"], "Time for reflection and review."))
    
    def calculate_current_retrogrades(self, date: datetime) -> List[str]:
        """
        Get list of planets currently retrograde.
        
        Args:
            date: Date to check
        
        Returns:
            List of planet names currently retrograde
        """
        retrogrades = []
        
        jd = swe.julday(date.year, date.month, date.day, 12.0)
        
        for planet in self.RETROGRADE_PLANETS:
            planet_id = self.PLANET_IDS[planet]
            
            try:
                result = swe.calc_ut(jd, planet_id, swe.FLG_SIDEREAL | swe.FLG_SPEED)
                speed = result[0][3]
                
                if speed < 0:
                    retrogrades.append(planet)
            
            except Exception as e:
                logger.warning(f"Error checking retrograde status for {planet}: {e}")
        
        return retrogrades
    
    def find_next_retrograde(
        self,
        current_date: datetime,
        planets: Optional[List[str]] = None
    ) -> Optional[RetrogradePeriodDetail]:
        """
        Find the next upcoming retrograde period.
        
        Args:
            current_date: Starting date
            planets: Planets to check (default: all)
        
        Returns:
            Next retrograde period or None
        """
        # Search up to 1 year ahead
        search_end = current_date + timedelta(days=365)
        
        periods = self.calculate_retrograde_schedule(
            current_date,
            search_end,
            planets
        )
        
        # Filter to only future periods
        future_periods = [
            p for p in periods
            if datetime.strptime(p.retrograde_start_date, "%Y-%m-%d") > current_date
        ]
        
        return future_periods[0] if future_periods else None
