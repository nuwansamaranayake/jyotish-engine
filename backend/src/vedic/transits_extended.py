"""
Extended Transit Calculator for Vedic Astrology.

Calculates extended transit windows (±540 days) for major planets:
- Jupiter, Saturn, Rahu, Ketu
- Sign changes and stations (retrograde/direct)
- Retrograde periods
- Significant transit events
"""

from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import swisseph as swe
import logging

logger = logging.getLogger(__name__)


class ExtendedTransitCalculator:
    """Calculate extended transit windows for major planets."""
    
    def __init__(self, ephemeris_path: str = None):
        """
        Initialize Extended Transit Calculator.
        
        Args:
            ephemeris_path: Path to Swiss Ephemeris data files
        """
        if ephemeris_path:
            swe.set_ephe_path(ephemeris_path)
        
        # Planets to track for extended transits
        self.transit_planets = {
            "Jupiter": swe.JUPITER,
            "Saturn": swe.SATURN,
            "Rahu": swe.MEAN_NODE,
            "Ketu": swe.MEAN_NODE  # Calculated as opposite of Rahu
        }
        
        # Sign names (Vedic/Sidereal)
        self.sign_names = [
            "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
            "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
        ]
        
        # Nakshatra names
        self.nakshatra_names = [
            "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira",
            "Ardra", "Punarvasu", "Pushya", "Ashlesha", "Magha",
            "Purva Phalguni", "Uttara Phalguni", "Hasta", "Chitra", "Swati",
            "Vishakha", "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha",
            "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
            "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
        ]
    
    def calculate_extended_transits(
        self,
        reference_date: datetime,
        days_before: int = 540,
        days_after: int = 540,
        sampling_days: int = 7,
        ayanamsa_type: str = "LAHIRI"
    ) -> Dict[str, Any]:
        """
        Calculate extended transit positions for major planets.
        
        Args:
            reference_date: Current/birth date
            days_before: Days to look back (default 540 = ~18 months)
            days_after: Days to look forward (default 540 = ~18 months)
            sampling_days: Frequency of position sampling (default weekly)
            ayanamsa_type: Ayanamsa system to use
            
        Returns:
            Dictionary with transit timeline and special events
        """
        
        logger.info(f"Calculating extended transits for {reference_date}")
        
        try:
            # Set ayanamsa
            self._set_ayanamsa(ayanamsa_type)
            
            start_date = reference_date - timedelta(days=days_before)
            end_date = reference_date + timedelta(days=days_after)
            
            # Generate date range
            current_date = start_date
            transit_timeline = []
            
            logger.info(f"Generating snapshots from {start_date} to {end_date}")
            
            while current_date <= end_date:
                snapshot = self._calculate_transit_snapshot(
                    current_date, ayanamsa_type
                )
                transit_timeline.append(snapshot)
                current_date += timedelta(days=sampling_days)
            
            logger.info(f"Generated {len(transit_timeline)} snapshots")
            
            # Detect special events
            special_events = self._detect_special_events(transit_timeline)
            logger.info(f"Detected {len(special_events)} special events")
            
            # Calculate retrograde periods
            retrograde_periods = self._calculate_retrograde_periods(transit_timeline)
            
            # Analyze significant transits
            significant_transits = self._identify_significant_transits(
                transit_timeline, reference_date
            )
            
            return {
                "reference_date": reference_date.strftime("%Y-%m-%d"),
                "window": {
                    "start": start_date.strftime("%Y-%m-%d"),
                    "end": end_date.strftime("%Y-%m-%d"),
                    "days_total": days_before + days_after,
                    "sampling_frequency_days": sampling_days
                },
                "transit_timeline": transit_timeline,
                "special_events": special_events,
                "retrograde_periods": retrograde_periods,
                "significant_transits": significant_transits,
                "metadata": {
                    "planets_tracked": list(self.transit_planets.keys()),
                    "ayanamsa": ayanamsa_type,
                    "total_snapshots": len(transit_timeline),
                    "calculation_timestamp": datetime.utcnow().isoformat()
                }
            }
        except Exception as e:
            logger.error(f"Extended transit calculation failed: {e}", exc_info=True)
            raise
    
    def _set_ayanamsa(self, ayanamsa_type: str):
        """Set ayanamsa for sidereal calculations."""
        ayanamsa_map = {
            "LAHIRI": swe.SIDM_LAHIRI,
            "RAMAN": swe.SIDM_RAMAN,
            "KRISHNAMURTI": swe.SIDM_KRISHNAMURTI,
            "YUKTESHWAR": swe.SIDM_YUKTESHWAR
        }
        
        ayanamsa_id = ayanamsa_map.get(ayanamsa_type.upper(), swe.SIDM_LAHIRI)
        swe.set_sid_mode(ayanamsa_id)
    
    def _calculate_transit_snapshot(
        self,
        date: datetime,
        ayanamsa_type: str
    ) -> Dict[str, Any]:
        """Calculate transit positions for a single date."""
        
        jd = swe.julday(date.year, date.month, date.day, 12.0)  # Noon
        
        # Get ayanamsa value
        ayanamsa = swe.get_ayanamsa_ut(jd)
        
        positions = {}
        
        for planet_name, planet_id in self.transit_planets.items():
            
            try:
                # Get tropical position
                if planet_name != "Ketu":
                    tropical_data = swe.calc_ut(jd, planet_id)[0]
                    tropical_lon = tropical_data[0]
                    speed = tropical_data[3]
                else:
                    # Ketu is opposite Rahu
                    rahu_data = swe.calc_ut(jd, swe.MEAN_NODE)[0]
                    tropical_lon = (rahu_data[0] + 180) % 360
                    speed = -rahu_data[3]
                
                # Convert to sidereal
                sidereal_lon = (tropical_lon - ayanamsa) % 360
                
                # Determine sign
                sign_num = int(sidereal_lon / 30) + 1
                if sign_num > 12:
                    sign_num = 12
                degree_in_sign = sidereal_lon % 30
                
                # Get nakshatra
                nak_num = int(sidereal_lon / 13.3333) + 1
                if nak_num > 27:
                    nak_num = 27
                nak_name = self.nakshatra_names[nak_num - 1]
                
                positions[planet_name] = {
                    "longitude": round(sidereal_lon, 4),
                    "sign_number": sign_num,
                    "sign_name": self.sign_names[sign_num - 1],
                    "degree_in_sign": round(degree_in_sign, 2),
                    "speed": round(speed, 4),
                    "is_retrograde": speed < 0,
                    "nakshatra": {
                        "number": nak_num,
                        "name": nak_name
                    }
                }
                
            except Exception as e:
                logger.error(f"Error calculating {planet_name}: {e}")
                positions[planet_name] = None
        
        return {
            "date": date.strftime("%Y-%m-%d"),
            "julian_day": jd,
            "ayanamsa_value": round(ayanamsa, 6),
            "positions": positions
        }
    
    def _detect_special_events(
        self,
        timeline: List[Dict]
    ) -> List[Dict[str, Any]]:
        """Detect sign changes, stations, and major aspects."""
        
        events = []
        
        for i in range(1, len(timeline)):
            prev = timeline[i-1]
            curr = timeline[i]
            
            for planet in self.transit_planets.keys():
                if prev["positions"][planet] is None or curr["positions"][planet] is None:
                    continue
                
                prev_pos = prev["positions"][planet]
                curr_pos = curr["positions"][planet]
                
                # Sign change
                if prev_pos["sign_number"] != curr_pos["sign_number"]:
                    significance = self._get_sign_change_significance(
                        planet, curr_pos["sign_name"]
                    )
                    
                    events.append({
                        "date": curr["date"],
                        "type": "sign_change",
                        "planet": planet,
                        "from_sign": prev_pos["sign_name"],
                        "to_sign": curr_pos["sign_name"],
                        "significance": significance,
                        "description": f"{planet} enters {curr_pos['sign_name']}",
                        "interpretation": self._interpret_sign_change(
                            planet, curr_pos["sign_name"]
                        )
                    })
                
                # Station (retrograde/direct)
                prev_retro = prev_pos["is_retrograde"]
                curr_retro = curr_pos["is_retrograde"]
                
                if prev_retro != curr_retro:
                    station_type = "Retrograde" if curr_retro else "Direct"
                    
                    events.append({
                        "date": curr["date"],
                        "type": "station",
                        "planet": planet,
                        "station_type": station_type,
                        "longitude": curr_pos["longitude"],
                        "sign": curr_pos["sign_name"],
                        "significance": "Very High",
                        "description": f"{planet} goes {station_type}",
                        "interpretation": self._interpret_station(
                            planet, station_type
                        )
                    })
        
        return sorted(events, key=lambda x: x["date"])
    
    def _calculate_retrograde_periods(
        self,
        timeline: List[Dict]
    ) -> Dict[str, List[Dict]]:
        """Calculate retrograde periods for each planet."""
        
        retrograde_periods = {}
        
        for planet in self.transit_planets.keys():
            periods = []
            retro_start = None
            
            for snapshot in timeline:
                if snapshot["positions"][planet] is None:
                    continue
                
                pos = snapshot["positions"][planet]
                
                if pos["is_retrograde"] and retro_start is None:
                    retro_start = snapshot["date"]
                elif not pos["is_retrograde"] and retro_start is not None:
                    duration = self._calculate_days_between(
                        retro_start, snapshot["date"]
                    )
                    
                    periods.append({
                        "start": retro_start,
                        "end": snapshot["date"],
                        "duration_days": duration,
                        "significance": self._get_retrograde_significance(
                            planet, duration
                        )
                    })
                    retro_start = None
            
            # Handle ongoing retrograde
            if retro_start is not None:
                periods.append({
                    "start": retro_start,
                    "end": "Ongoing",
                    "duration_days": None,
                    "significance": "Medium"
                })
            
            retrograde_periods[planet] = periods
        
        return retrograde_periods
    
    def _identify_significant_transits(
        self,
        timeline: List[Dict],
        reference_date: datetime
    ) -> List[Dict[str, Any]]:
        """Identify particularly significant transit periods."""
        
        significant = []
        
        # Find current position snapshot
        ref_date_str = reference_date.strftime("%Y-%m-%d")
        current_snapshot = None
        
        for snapshot in timeline:
            if snapshot["date"] == ref_date_str:
                current_snapshot = snapshot
                break
        
        if current_snapshot is None:
            return significant
        
        # Check for major transits
        for planet_name, position in current_snapshot["positions"].items():
            if position is None:
                continue
            
            # Check for exaltation
            if self._is_exalted(planet_name, position["sign_name"]):
                significant.append({
                    "planet": planet_name,
                    "type": "exaltation",
                    "sign": position["sign_name"],
                    "significance": "Very High",
                    "description": f"{planet_name} is exalted in {position['sign_name']}"
                })
            
            # Check for debilitation
            if self._is_debilitated(planet_name, position["sign_name"]):
                significant.append({
                    "planet": planet_name,
                    "type": "debilitation",
                    "sign": position["sign_name"],
                    "significance": "High",
                    "description": f"{planet_name} is debilitated in {position['sign_name']}"
                })
            
            # Check for own sign
            if self._is_own_sign(planet_name, position["sign_name"]):
                significant.append({
                    "planet": planet_name,
                    "type": "own_sign",
                    "sign": position["sign_name"],
                    "significance": "High",
                    "description": f"{planet_name} is in own sign {position['sign_name']}"
                })
        
        return significant
    
    def _get_sign_change_significance(self, planet: str, sign: str) -> str:
        """Determine significance of sign change."""
        
        if planet == "Jupiter":
            return "Very High"
        elif planet == "Saturn":
            return "Very High"
        elif planet in ["Rahu", "Ketu"]:
            return "High"
        else:
            return "Medium"
    
    def _interpret_sign_change(self, planet: str, sign: str) -> str:
        """Provide interpretation of sign change."""
        
        interpretations = {
            "Jupiter": f"Expansion and growth energy in {sign} matters for next 12-13 months",
            "Saturn": f"Lessons and responsibilities in {sign} areas for next 2.5 years",
            "Rahu": f"Intensification and worldly desires in {sign} for 18 months",
            "Ketu": f"Spiritual detachment and past karma in {sign} for 18 months"
        }
        
        return interpretations.get(planet, f"{planet} brings its energy to {sign}")
    
    def _interpret_station(self, planet: str, station_type: str) -> str:
        """Provide interpretation of station."""
        
        if station_type == "Retrograde":
            return f"{planet} retrograde: Time for review, revision, and internal processing"
        else:
            return f"{planet} direct: Forward momentum resumes, implement plans"
    
    def _get_retrograde_significance(self, planet: str, duration: int) -> str:
        """Determine significance of retrograde period."""
        
        if duration > 120:
            return "Very High"
        elif duration > 60:
            return "High"
        else:
            return "Medium"
    
    def _is_exalted(self, planet: str, sign: str) -> bool:
        """Check if planet is exalted."""
        
        exaltations = {
            "Jupiter": "Cancer",
            "Saturn": "Libra"
        }
        return exaltations.get(planet) == sign
    
    def _is_debilitated(self, planet: str, sign: str) -> bool:
        """Check if planet is debilitated."""
        
        debilitations = {
            "Jupiter": "Capricorn",
            "Saturn": "Aries"
        }
        return debilitations.get(planet) == sign
    
    def _is_own_sign(self, planet: str, sign: str) -> bool:
        """Check if planet is in own sign."""
        
        own_signs = {
            "Jupiter": ["Sagittarius", "Pisces"],
            "Saturn": ["Capricorn", "Aquarius"]
        }
        return sign in own_signs.get(planet, [])
    
    def _calculate_days_between(self, date1: str, date2: str) -> int:
        """Calculate days between two date strings."""
        
        d1 = datetime.strptime(date1, "%Y-%m-%d")
        d2 = datetime.strptime(date2, "%Y-%m-%d")
        return abs((d2 - d1).days)


# Helper class for simplified access
class TransitAnalyzer:
    """High-level transit analysis helper."""
    
    def __init__(self, ephemeris_path: str = None):
        self.calculator = ExtendedTransitCalculator(ephemeris_path)
    
    def get_major_transits(
        self,
        birth_date: datetime,
        analysis_date: datetime = None
    ) -> Dict[str, Any]:
        """
        Get major transits for a birth chart.
        
        Args:
            birth_date: Birth date
            analysis_date: Date to analyze (default: today)
            
        Returns:
            Major transit analysis
        """
        
        if analysis_date is None:
            analysis_date = datetime.now()
        
        # Calculate extended transits
        transits = self.calculator.calculate_extended_transits(
            reference_date=analysis_date,
            days_before=540,
            days_after=540
        )
        
        # Summarize upcoming important events
        upcoming_events = [
            event for event in transits["special_events"]
            if datetime.strptime(event["date"], "%Y-%m-%d") >= analysis_date
        ][:10]  # Top 10 upcoming events
        
        return {
            "analysis_date": analysis_date.strftime("%Y-%m-%d"),
            "birth_date": birth_date.strftime("%Y-%m-%d"),
            "upcoming_events": upcoming_events,
            "current_retrogrades": self._get_current_retrogrades(
                transits["retrograde_periods"], analysis_date
            ),
            "significant_transits": transits["significant_transits"]
        }
    
    def _get_current_retrogrades(
        self,
        retrograde_periods: Dict[str, List[Dict]],
        date: datetime
    ) -> List[str]:
        """Get list of planets currently retrograde."""
        
        current_retrogrades = []
        date_str = date.strftime("%Y-%m-%d")
        
        for planet, periods in retrograde_periods.items():
            for period in periods:
                if period["start"] <= date_str and (
                    period["end"] == "Ongoing" or period["end"] >= date_str
                ):
                    current_retrogrades.append(planet)
                    break
        
        return current_retrogrades
