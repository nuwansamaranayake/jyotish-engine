"""
Panchanga calculations for Vedic astrology.
Includes Tithi, Nakshatra, Yoga, Karana, Vara, and auspicious timings.
"""

import math
from datetime import datetime, timedelta
from typing import Dict, Any, Tuple
import swisseph as swe
from astral import LocationInfo
from astral.sun import sun
import pytz
from src.models.comprehensive_chart import PanchangaInfo

class PanchangaCalculator:
    """Calculate Panchanga (5-fold daily almanac) for any date and location."""
    
    # Nakshatra names (27 + Abhijit)
    NAKSHATRAS = [
        "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashirsha", "Ardra", "Punarvasu",
        "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni", "Hasta",
        "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha",
        "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha", "Purva Bhadrapada",
        "Uttara Bhadrapada", "Revati", "Abhijit"
    ]
    
    # Tithi names (30 lunar days)
    TITHIS = [
        "Pratipad", "Dwitiya", "Tritiya", "Chaturthi", "Panchami", "Shashthi", "Saptami",
        "Ashtami", "Navami", "Dashami", "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi",
        "Purnima",  # Full Moon (15)
        "Pratipad", "Dwitiya", "Tritiya", "Chaturthi", "Panchami", "Shashthi", "Saptami",
        "Ashtami", "Navami", "Dashami", "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi",
        "Amavasya"  # New Moon (30)
    ]
    
    # Yoga names (27 yogas)
    YOGAS = [
        "Vishkambha", "Priti", "Ayushman", "Saubhagya", "Shobhana", "Atiganda", "Sukarma",
        "Dhriti", "Shoola", "Ganda", "Vriddhi", "Dhruva", "Vyaghata", "Harshana", "Vajra",
        "Siddhi", "Vyatipata", "Variyan", "Parigha", "Shiva", "Siddha", "Sadhya", "Shubha",
        "Shukla", "Brahma", "Indra", "Vaidhriti"
    ]
    
    # Karana names (11 karanas)
    KARANAS = [
        "Bava", "Balava", "Kaulava", "Taitila", "Gara", "Vanija", "Vishti",
        "Shakuni", "Chatushpada", "Naga", "Kimstughna"
    ]
    
    # Weekdays
    WEEKDAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    
    def __init__(self, ephemeris_path: str = None):
        """Initialize with Swiss Ephemeris path."""
        if ephemeris_path:
            swe.set_ephe_path(ephemeris_path)
    
    def calculate(self, date: datetime, latitude: float, longitude: float, 
                  timezone_name: str = "UTC") -> PanchangaInfo:
        """Calculate complete Panchanga for given date and location."""
        
        # Convert to UTC for calculations
        local_tz = pytz.timezone(timezone_name)
        utc_dt = date.astimezone(pytz.UTC) if date.tzinfo else pytz.UTC.localize(date)
        
        # Julian day for calculations
        jd = swe.julday(utc_dt.year, utc_dt.month, utc_dt.day, 
                       utc_dt.hour + utc_dt.minute/60 + utc_dt.second/3600)
        
        # Calculate sunrise/sunset
        sunrise_sunset = self._calculate_sunrise_sunset(date, latitude, longitude, timezone_name)
        
        # Calculate Panchanga elements at sunrise
        sunrise_jd = jd + (sunrise_sunset['sunrise_hour'] - utc_dt.hour) / 24.0
        
        return PanchangaInfo(
            tithi=self._calculate_tithi(sunrise_jd),
            nakshatra=self._calculate_nakshatra(sunrise_jd),
            yoga=self._calculate_yoga(sunrise_jd),
            karana=self._calculate_karana(sunrise_jd),
            vara=self._calculate_vara(date),
            sunrise=sunrise_sunset['sunrise'],
            sunset=sunrise_sunset['sunset'],
            rahukala=self._calculate_rahukala(sunrise_sunset, date.weekday()),
            gulikakala=self._calculate_gulikakala(sunrise_sunset, date.weekday())
        )
    
    def _calculate_tithi(self, jd: float) -> str:
        """Calculate Tithi (lunar day) from Sun-Moon difference."""
        # Get Sun and Moon positions
        sun_pos = swe.calc_ut(jd, swe.SUN)[0][0]
        moon_pos = swe.calc_ut(jd, swe.MOON)[0][0]
        
        # Calculate difference (Moon - Sun)
        diff = moon_pos - sun_pos
        if diff < 0:
            diff += 360
        
        # Each Tithi spans 12 degrees
        tithi_num = int(diff / 12) + 1
        if tithi_num > 30:
            tithi_num = 30
        
        return self.TITHIS[tithi_num - 1]
    
    def _calculate_nakshatra(self, jd: float) -> str:
        """Calculate Nakshatra from Moon position."""
        # Get Moon position
        moon_pos = swe.calc_ut(jd, swe.MOON)[0][0]
        
        # Apply ayanamsa (using Lahiri)
        ayanamsa = swe.get_ayanamsa_ut(jd)
        sidereal_moon = moon_pos - ayanamsa
        if sidereal_moon < 0:
            sidereal_moon += 360
        
        # Each Nakshatra spans 13°20' (800 arc minutes)
        nakshatra_num = int(sidereal_moon / (13 + 20/60)) + 1
        if nakshatra_num > 27:
            nakshatra_num = 27
        
        return self.NAKSHATRAS[nakshatra_num - 1]
    
    def _calculate_yoga(self, jd: float) -> str:
        """Calculate Yoga from Sun + Moon position sum."""
        # Get Sun and Moon positions
        sun_pos = swe.calc_ut(jd, swe.SUN)[0][0]
        moon_pos = swe.calc_ut(jd, swe.MOON)[0][0]
        
        # Apply ayanamsa
        ayanamsa = swe.get_ayanamsa_ut(jd)
        sum_pos = (sun_pos + moon_pos - 2 * ayanamsa) % 360
        
        # Each Yoga spans 13°20' (800 arc minutes)
        yoga_num = int(sum_pos / (13 + 20/60)) + 1
        if yoga_num > 27:
            yoga_num = 27
        
        return self.YOGAS[yoga_num - 1]
    
    def _calculate_karana(self, jd: float) -> str:
        """Calculate Karana (half-tithi)."""
        # Get Sun and Moon positions
        sun_pos = swe.calc_ut(jd, swe.SUN)[0][0]
        moon_pos = swe.calc_ut(jd, swe.MOON)[0][0]
        
        # Calculate difference (Moon - Sun)
        diff = moon_pos - sun_pos
        if diff < 0:
            diff += 360
        
        # Each Karana spans 6 degrees (half of Tithi)
        karana_index = int(diff / 6) % 60
        
        # First karana is Kimstughna, then cycle through 7 movable karanas
        if karana_index == 0:
            return "Kimstughna"
        elif karana_index >= 57:  # Last 3 karanas
            fixed_karanas = ["Shakuni", "Chatushpada", "Naga"]
            return fixed_karanas[(karana_index - 57) % 3]
        else:
            # Cycle through 7 movable karanas
            movable_index = (karana_index - 1) % 7
            return self.KARANAS[movable_index]
    
    def _calculate_vara(self, date: datetime) -> str:
        """Calculate Vara (weekday)."""
        return self.WEEKDAYS[date.weekday()]
    
    def _calculate_sunrise_sunset(self, date: datetime, latitude: float, 
                                longitude: float, timezone_name: str) -> Dict[str, Any]:
        """Calculate sunrise and sunset times."""
        try:
            # Create location
            location = LocationInfo(latitude=latitude, longitude=longitude)
            location.timezone = timezone_name
            
            # Calculate sun times
            s = sun(location.observer, date=date.date())
            
            # Convert to local timezone
            tz = pytz.timezone(timezone_name)
            sunrise_local = s['sunrise'].astimezone(tz)
            sunset_local = s['sunset'].astimezone(tz)
            
            return {
                'sunrise': sunrise_local.strftime("%H:%M"),
                'sunset': sunset_local.strftime("%H:%M"),
                'sunrise_hour': sunrise_local.hour + sunrise_local.minute/60,
                'sunset_hour': sunset_local.hour + sunset_local.minute/60
            }
        except Exception as e:
            # Fallback for extreme latitudes
            return {
                'sunrise': "06:00",
                'sunset': "18:00",
                'sunrise_hour': 6.0,
                'sunset_hour': 18.0
            }
    
    def _calculate_rahukala(self, sunrise_sunset: Dict[str, Any], weekday: int) -> str:
        """Calculate Rahukala (inauspicious period ruled by Rahu)."""
        sunrise_hour = sunrise_sunset['sunrise_hour']
        sunset_hour = sunrise_sunset['sunset_hour']
        day_duration = sunset_hour - sunrise_hour
        
        # Rahukala duration is 1/8th of day duration
        rahu_duration = day_duration / 8
        
        # Rahukala timing based on weekday (0=Sunday, 1=Monday, etc.)
        rahu_periods = {
            0: 7,  # Sunday: 8th period (7.5/8 of day)
            1: 0,  # Monday: 1st period (0/8 of day)  
            2: 6,  # Tuesday: 7th period (6/8 of day)
            3: 3,  # Wednesday: 4th period (3/8 of day)
            4: 4,  # Thursday: 5th period (4/8 of day)
            5: 5,  # Friday: 6th period (5/8 of day)
            6: 2   # Saturday: 3rd period (2/8 of day)
        }
        
        period_num = rahu_periods[weekday % 7]
        rahu_start = sunrise_hour + (period_num * rahu_duration)
        rahu_end = rahu_start + rahu_duration
        
        start_time = self._decimal_to_time(rahu_start)
        end_time = self._decimal_to_time(rahu_end)
        
        return f"{start_time} - {end_time}"
    
    def _calculate_gulikakala(self, sunrise_sunset: Dict[str, Any], weekday: int) -> str:
        """Calculate Gulikakala (another inauspicious period)."""
        sunrise_hour = sunrise_sunset['sunrise_hour']
        sunset_hour = sunrise_sunset['sunset_hour']
        day_duration = sunset_hour - sunrise_hour
        
        # Gulika duration is 1/8th of day duration
        gulika_duration = day_duration / 8
        
        # Gulika timing based on weekday
        gulika_periods = {
            0: 6,  # Sunday: 7th period
            1: 5,  # Monday: 6th period
            2: 4,  # Tuesday: 5th period
            3: 2,  # Wednesday: 3rd period
            4: 1,  # Thursday: 2nd period
            5: 3,  # Friday: 4th period
            6: 1   # Saturday: 2nd period
        }
        
        period_num = gulika_periods[weekday % 7]
        gulika_start = sunrise_hour + (period_num * gulika_duration)
        gulika_end = gulika_start + gulika_duration
        
        start_time = self._decimal_to_time(gulika_start)
        end_time = self._decimal_to_time(gulika_end)
        
        return f"{start_time} - {end_time}"
    
    def _decimal_to_time(self, decimal_hour: float) -> str:
        """Convert decimal hour to HH:MM format."""
        hours = int(decimal_hour)
        minutes = int((decimal_hour - hours) * 60)
        
        # Handle overflow
        if hours >= 24:
            hours = hours % 24
        if minutes >= 60:
            minutes = 59
            
        return f"{hours:02d}:{minutes:02d}"
    
    def get_auspicious_periods(self, panchanga: PanchangaInfo) -> Dict[str, str]:
        """Identify auspicious periods based on Panchanga elements."""
        auspicious = {}
        
        # Auspicious Tithis
        favorable_tithis = [
            "Dwitiya", "Tritiya", "Panchami", "Saptami", "Dashami", 
            "Ekadashi", "Dwadashi", "Trayodashi", "Purnima"
        ]
        if panchanga.tithi in favorable_tithis:
            auspicious["tithi"] = f"{panchanga.tithi} is auspicious for new beginnings"
        
        # Auspicious Nakshatras
        favorable_nakshatras = [
            "Ashwini", "Rohini", "Mrigashirsha", "Punarvasu", "Pushya", 
            "Hasta", "Swati", "Anuradha", "Uttara Ashadha", "Shravana", "Revati"
        ]
        if panchanga.nakshatra in favorable_nakshatras:
            auspicious["nakshatra"] = f"{panchanga.nakshatra} nakshatra is favorable"
        
        # Avoid certain combinations
        inauspicious_yogas = ["Vyaghata", "Vyatipata", "Vaidhriti", "Parigha", "Vishti"]
        if panchanga.yoga in inauspicious_yogas:
            auspicious["warning"] = f"Avoid important activities during {panchanga.yoga} yoga"
        
        return auspicious