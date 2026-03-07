"""
Eclipse Detection Service

Enterprise-grade service for detecting and analyzing eclipses.

Eclipses in Vedic astrology occur when Sun/Moon align with Rahu/Ketu axis:
- Solar Eclipse: New Moon (Sun-Moon conjunction) near Rahu/Ketu
- Lunar Eclipse: Full Moon (Sun-Moon opposition) near Rahu/Ketu

Architecture:
- Geometric eclipse detection using node proximity
- Severity classification based on distance from nodes
- Natal chart impact analysis
- Vedic remedies and guidance
"""

import logging
from datetime import datetime, timedelta
from typing import List, Optional, Tuple
import swisseph as swe

from ..models.transit_extended import (
    EclipseEvent,
    EclipseImpact,
    EclipseType,
    EclipseSeverity
)


logger = logging.getLogger(__name__)


class EclipseService:
    """
    Service for eclipse detection and analysis.
    
    Implements Vedic rules for eclipse detection:
    - Solar: Sun-Moon conjunction within 18° of Rahu/Ketu
    - Lunar: Sun-Moon opposition within 12° of Rahu/Ketu
    """
    
    # Eclipse proximity thresholds (degrees from node)
    SOLAR_ECLIPSE_RANGE = 18.0   # Max distance for solar eclipse
    LUNAR_ECLIPSE_RANGE = 12.0   # Max distance for lunar eclipse
    
    # Severity thresholds
    TOTAL_THRESHOLD = 5.0        # < 5° = Total/Intense
    PARTIAL_THRESHOLD = 12.0     # 5-12° = Partial
    
    SIGNS = [
        "Aries", "Taurus", "Gemini", "Cancer",
        "Leo", "Virgo", "Libra", "Scorpio",
        "Sagittarius", "Capricorn", "Aquarius", "Pisces"
    ]
    
    # House themes for impact analysis
    HOUSE_THEMES = {
        1: ["Self", "Identity", "Health"],
        2: ["Wealth", "Family", "Speech"],
        3: ["Courage", "Siblings", "Communication"],
        4: ["Home", "Mother", "Emotions"],
        5: ["Children", "Creativity", "Romance"],
        6: ["Health", "Enemies", "Service"],
        7: ["Partnership", "Marriage", "Business"],
        8: ["Transformation", "Longevity", "Occult"],
        9: ["Fortune", "Father", "Spirituality"],
        10: ["Career", "Status", "Achievement"],
        11: ["Gains", "Friends", "Goals"],
        12: ["Loss", "Liberation", "Foreign lands"]
    }
    
    def __init__(self, ayanamsa: str = "lahiri"):
        """
        Initialize eclipse service.
        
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
        
        logger.info(f"EclipseService initialized with ayanamsa: {ayanamsa}")
    
    def detect_eclipses(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> List[EclipseEvent]:
        """
        Detect all eclipses within date range using Swiss Ephemeris.
        
        Args:
            start_date: Start of date range
            end_date: End of date range
        
        Returns:
            List of eclipse events
        """
        if end_date <= start_date:
            raise ValueError("end_date must be after start_date")
        
        logger.info(f"Detecting eclipses from {start_date.date()} to {end_date.date()}")
        
        eclipses = []
        
        # Use Swiss Ephemeris native eclipse search for solar eclipses
        jd_start = swe.julday(start_date.year, start_date.month, start_date.day, 0.0)
        jd_end = swe.julday(end_date.year, end_date.month, end_date.day, 0.0)
        
        # Search for solar eclipses
        jd_current = jd_start
        while jd_current < jd_end:
            try:
                # swe.sol_eclipse_when_glob returns next solar eclipse after given date
                # Returns: (retflag, tret, attr) where tret[0] is maximum eclipse time
                result = swe.sol_eclipse_when_glob(jd_current, swe.FLG_SIDEREAL)
                eclipse_jd = result[1][0]  # Julian day of maximum eclipse
                
                if eclipse_jd > jd_end:
                    break
                    
                # Convert JD to datetime
                year, month, day, hour = swe.revjul(eclipse_jd)
                eclipse_date = datetime(year, month, day, int(hour), int((hour % 1) * 60))
                
                # Get positions at eclipse
                sun_result = swe.calc_ut(eclipse_jd, swe.SUN, swe.FLG_SIDEREAL)
                moon_result = swe.calc_ut(eclipse_jd, swe.MOON, swe.FLG_SIDEREAL)
                rahu_result = swe.calc_ut(eclipse_jd, swe.MEAN_NODE, swe.FLG_SIDEREAL)
                
                sun_lon = sun_result[0][0]
                moon_lon = moon_result[0][0]
                rahu_lon = rahu_result[0][0]
                
                # Check proximity to Rahu/Ketu
                distance_to_rahu = self._angular_distance(sun_lon, rahu_lon)
                ketu_lon = (rahu_lon + 180) % 360
                distance_to_ketu = self._angular_distance(sun_lon, ketu_lon)
                node_distance = min(distance_to_rahu, distance_to_ketu)
                
                # Only include if within Vedic eclipse range
                if node_distance <= self.SOLAR_ECLIPSE_RANGE:
                    severity = self._determine_severity(node_distance, is_solar=True)
                    magnitude = 1.0 - (node_distance / self.SOLAR_ECLIPSE_RANGE)
                    sign_index = int(sun_lon / 30)
                    eclipse_sign = self.SIGNS[sign_index]
                    
                    eclipses.append(EclipseEvent(
                        event_date=eclipse_date.strftime("%Y-%m-%d"),
                        eclipse_type=EclipseType.SOLAR,
                        severity=severity,
                        magnitude=magnitude,
                        sun_longitude=sun_lon,
                        moon_longitude=moon_lon,
                        node_longitude=rahu_lon,
                        node_distance=node_distance,
                        eclipse_sign=eclipse_sign,
                        description=f"{severity.value.capitalize()} solar eclipse in {eclipse_sign}"
                    ))
                
                # Move to next search window
                jd_current = eclipse_jd + 20  # Look for next eclipse at least 20 days later
                
            except Exception as e:
                logger.warning(f"Error searching for solar eclipse: {e}")
                break
        
        # Search for lunar eclipses
        jd_current = jd_start
        while jd_current < jd_end:
            try:
                # swe.lun_eclipse_when returns next lunar eclipse
                result = swe.lun_eclipse_when(jd_current, swe.FLG_SIDEREAL)
                eclipse_jd = result[1][0]  # Julian day of maximum eclipse
                
                if eclipse_jd > jd_end:
                    break
                    
                # Convert JD to datetime
                year, month, day, hour = swe.revjul(eclipse_jd)
                eclipse_date = datetime(year, month, day, int(hour), int((hour % 1) * 60))
                
                # Get positions at eclipse
                sun_result = swe.calc_ut(eclipse_jd, swe.SUN, swe.FLG_SIDEREAL)
                moon_result = swe.calc_ut(eclipse_jd, swe.MOON, swe.FLG_SIDEREAL)
                rahu_result = swe.calc_ut(eclipse_jd, swe.MEAN_NODE, swe.FLG_SIDEREAL)
                
                sun_lon = sun_result[0][0]
                moon_lon = moon_result[0][0]
                rahu_lon = rahu_result[0][0]
                
                # Check proximity to Rahu/Ketu (Moon should be near node)
                distance_to_rahu = self._angular_distance(moon_lon, rahu_lon)
                ketu_lon = (rahu_lon + 180) % 360
                distance_to_ketu = self._angular_distance(moon_lon, ketu_lon)
                node_distance = min(distance_to_rahu, distance_to_ketu)
                
                # Only include if within Vedic eclipse range
                if node_distance <= self.LUNAR_ECLIPSE_RANGE:
                    severity = self._determine_severity(node_distance, is_solar=False)
                    magnitude = 1.0 - (node_distance / self.LUNAR_ECLIPSE_RANGE)
                    sign_index = int(moon_lon / 30)
                    eclipse_sign = self.SIGNS[sign_index]
                    
                    eclipses.append(EclipseEvent(
                        event_date=eclipse_date.strftime("%Y-%m-%d"),
                        eclipse_type=EclipseType.LUNAR,
                        severity=severity,
                        magnitude=magnitude,
                        sun_longitude=sun_lon,
                        moon_longitude=moon_lon,
                        node_longitude=rahu_lon,
                        node_distance=node_distance,
                        eclipse_sign=eclipse_sign,
                        description=f"{severity.value.capitalize()} lunar eclipse in {eclipse_sign}"
                    ))
                
                # Move to next search window
                jd_current = eclipse_jd + 20  # Look for next eclipse at least 20 days later
                
            except Exception as e:
                logger.warning(f"Error searching for lunar eclipse: {e}")
                break
        
        # Sort by date
        eclipses.sort(key=lambda e: e.event_date)
        
        logger.info(f"Found {len(eclipses)} eclipses")
        return eclipses
    
    def analyze_eclipse_impact(
        self,
        eclipse: EclipseEvent,
        natal_house_cusps: List[float]
    ) -> EclipseImpact:
        """
        Analyze eclipse impact on natal chart.
        
        Args:
            eclipse: Eclipse event
            natal_house_cusps: Natal house cusps (12 values)
        
        Returns:
            Eclipse impact analysis
        """
        # Determine which house is eclipsed
        eclipse_lon = eclipse.sun_longitude  # Eclipse occurs at Sun's position
        
        house_num = self._find_house(eclipse_lon, natal_house_cusps)
        
        # Get sign
        sign_index = int(eclipse_lon / 30)
        house_sign = self.SIGNS[sign_index]
        
        # Get themes
        themes = self.HOUSE_THEMES[house_num]
        
        # Generate recommendations
        recommendations = self._generate_recommendations(eclipse, house_num)
        
        # Generate Vedic remedies
        remedies = self._generate_remedies(eclipse)
        
        # Determine impact duration
        if eclipse.severity == EclipseSeverity.TOTAL:
            duration = "6-12 months"
        elif eclipse.severity == EclipseSeverity.PARTIAL:
            duration = "3-6 months"
        else:
            duration = "1-3 months"
        
        return EclipseImpact(
            event=eclipse,
            natal_house_number=house_num,
            natal_house_sign=house_sign,
            house_themes_affected=themes,
            impact_duration=duration,
            recommendations=recommendations,
            vedic_remedies=remedies
        )
    
    def _check_solar_eclipse(self, date: datetime) -> Optional[EclipseEvent]:
        """Check for solar eclipse on given date."""
        jd = swe.julday(date.year, date.month, date.day, 12.0)
        
        # Get Sun, Moon, Rahu positions
        sun_result = swe.calc_ut(jd, swe.SUN, swe.FLG_SIDEREAL)
        moon_result = swe.calc_ut(jd, swe.MOON, swe.FLG_SIDEREAL)
        rahu_result = swe.calc_ut(jd, swe.MEAN_NODE, swe.FLG_SIDEREAL)
        
        sun_lon = sun_result[0][0]
        moon_lon = moon_result[0][0]
        rahu_lon = rahu_result[0][0]
        
        # Check if New Moon (Sun-Moon conjunction)
        sun_moon_diff = abs((moon_lon - sun_lon) % 360)
        if sun_moon_diff > 180:
            sun_moon_diff = 360 - sun_moon_diff
        
        # Must be within 10° for New Moon
        if sun_moon_diff > 10:
            return None
        
        # Check proximity to Rahu/Ketu
        distance_to_rahu = self._angular_distance(sun_lon, rahu_lon)
        ketu_lon = (rahu_lon + 180) % 360
        distance_to_ketu = self._angular_distance(sun_lon, ketu_lon)
        
        node_distance = min(distance_to_rahu, distance_to_ketu)
        
        # Check if within solar eclipse range
        if node_distance > self.SOLAR_ECLIPSE_RANGE:
            return None
        
        # Determine severity
        severity = self._determine_severity(node_distance, is_solar=True)
        
        # Calculate magnitude
        magnitude = 1.0 - (node_distance / self.SOLAR_ECLIPSE_RANGE)
        
        # Get sign
        sign_index = int(sun_lon / 30)
        eclipse_sign = self.SIGNS[sign_index]
        
        return EclipseEvent(
            event_date=date.strftime("%Y-%m-%d"),
            eclipse_type=EclipseType.SOLAR,
            severity=severity,
            magnitude=magnitude,
            sun_longitude=sun_lon,
            moon_longitude=moon_lon,
            node_longitude=rahu_lon,
            node_distance=node_distance,
            eclipse_sign=eclipse_sign,
            description=f"{severity.value.capitalize()} solar eclipse in {eclipse_sign}"
        )
    
    def _check_lunar_eclipse(self, date: datetime) -> Optional[EclipseEvent]:
        """Check for lunar eclipse on given date."""
        jd = swe.julday(date.year, date.month, date.day, 12.0)
        
        # Get Sun, Moon, Rahu positions
        sun_result = swe.calc_ut(jd, swe.SUN, swe.FLG_SIDEREAL)
        moon_result = swe.calc_ut(jd, swe.MOON, swe.FLG_SIDEREAL)
        rahu_result = swe.calc_ut(jd, swe.MEAN_NODE, swe.FLG_SIDEREAL)
        
        sun_lon = sun_result[0][0]
        moon_lon = moon_result[0][0]
        rahu_lon = rahu_result[0][0]
        
        # Check if Full Moon (Sun-Moon opposition)
        sun_moon_diff = abs((moon_lon - sun_lon) % 360)
        if sun_moon_diff < 170 or sun_moon_diff > 190:
            return None
        
        # Check proximity to Rahu/Ketu (Moon should be near node)
        distance_to_rahu = self._angular_distance(moon_lon, rahu_lon)
        ketu_lon = (rahu_lon + 180) % 360
        distance_to_ketu = self._angular_distance(moon_lon, ketu_lon)
        
        node_distance = min(distance_to_rahu, distance_to_ketu)
        
        # Check if within lunar eclipse range
        if node_distance > self.LUNAR_ECLIPSE_RANGE:
            return None
        
        # Determine severity
        severity = self._determine_severity(node_distance, is_solar=False)
        
        # Calculate magnitude
        magnitude = 1.0 - (node_distance / self.LUNAR_ECLIPSE_RANGE)
        
        # Get sign
        sign_index = int(sun_lon / 30)
        eclipse_sign = self.SIGNS[sign_index]
        
        return EclipseEvent(
            event_date=date.strftime("%Y-%m-%d"),
            eclipse_type=EclipseType.LUNAR,
            severity=severity,
            magnitude=magnitude,
            sun_longitude=sun_lon,
            moon_longitude=moon_lon,
            node_longitude=rahu_lon,
            node_distance=node_distance,
            eclipse_sign=eclipse_sign,
            description=f"{severity.value.capitalize()} lunar eclipse in {eclipse_sign}"
        )
    
    def _angular_distance(self, lon1: float, lon2: float) -> float:
        """Calculate minimum angular distance between two longitudes."""
        diff = abs((lon2 - lon1) % 360)
        if diff > 180:
            diff = 360 - diff
        return diff
    
    def _determine_severity(self, node_distance: float, is_solar: bool) -> EclipseSeverity:
        """Determine eclipse severity based on node distance."""
        if node_distance < self.TOTAL_THRESHOLD:
            return EclipseSeverity.TOTAL
        elif node_distance < self.PARTIAL_THRESHOLD:
            return EclipseSeverity.PARTIAL
        else:
            return EclipseSeverity.PENUMBRAL
    
    def _find_house(self, longitude: float, house_cusps: List[float]) -> int:
        """Find which house a longitude falls in."""
        for i in range(12):
            cusp = house_cusps[i]
            next_cusp = house_cusps[(i + 1) % 12]
            
            # Handle wrap-around
            if next_cusp < cusp:
                next_cusp += 360
            if longitude < cusp:
                longitude += 360
            
            if cusp <= longitude < next_cusp:
                return i + 1
        
        return 1  # Default to 1st house
    
    def _generate_recommendations(self, eclipse: EclipseEvent, house_num: int) -> List[str]:
        """Generate recommendations based on eclipse."""
        recommendations = [
            f"Avoid major decisions related to {', '.join(self.HOUSE_THEMES[house_num][:2])}",
            "Maintain spiritual practices during eclipse period",
            "Avoid watching the eclipse directly (Vedic tradition)"
        ]
        
        if eclipse.severity == EclipseSeverity.TOTAL:
            recommendations.append("Take extra precautions - this is a powerful eclipse")
        
        return recommendations
    
    def _generate_remedies(self, eclipse: EclipseEvent) -> List[str]:
        """Generate Vedic remedies for eclipse."""
        remedies = [
            "Chant mantras during eclipse time",
            "Take bath after eclipse",
            "Donate to charity",
            "Avoid eating during eclipse period"
        ]
        
        if eclipse.eclipse_type == EclipseType.SOLAR:
            remedies.append("Offer water to Sun after eclipse")
        else:
            remedies.append("Offer milk to Moon after eclipse")
        
        return remedies
    
    def _remove_duplicates(self, eclipses: List[EclipseEvent]) -> List[EclipseEvent]:
        """Remove duplicate eclipse events (within 7 days)."""
        if not eclipses:
            return []
        
        unique = []
        eclipses_sorted = sorted(eclipses, key=lambda e: e.event_date)
        
        for eclipse in eclipses_sorted:
            if not unique:
                unique.append(eclipse)
                continue
            
            last_date = datetime.strptime(unique[-1].event_date, "%Y-%m-%d")
            current_date = datetime.strptime(eclipse.event_date, "%Y-%m-%d")
            
            # If more than 7 days apart, it's a different eclipse
            if (current_date - last_date).days > 7:
                unique.append(eclipse)
        
        return unique
