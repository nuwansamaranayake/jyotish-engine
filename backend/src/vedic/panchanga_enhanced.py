"""
Enhanced Panchanga Calculator for Vedic Astrology.

Includes complete daily almanac with:
- Paksha (Shukla/Krishna)
- Moonrise/Moonset
- Gana classification (Deva/Manushya/Rakshasa)
- Auspiciousness scoring
- Complete deity and lord information
"""

from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import swisseph as swe
from astral import LocationInfo
from astral.sun import sun
import pytz
import logging

logger = logging.getLogger(__name__)


class EnhancedPanchanga:
    """Enhanced Panchanga calculator with complete daily almanac data."""
    
    # Tithi names
    TITHI_NAMES = [
        "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
        "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
        "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi", "Purnima"
    ]
    
    # Yoga names (27 yogas)
    YOGA_NAMES = [
        "Vishkambha", "Priti", "Ayushman", "Saubhagya", "Shobhana",
        "Atiganda", "Sukarma", "Dhriti", "Shoola", "Ganda",
        "Vriddhi", "Dhruva", "Vyaghata", "Harshana", "Vajra",
        "Siddhi", "Vyatipata", "Variyan", "Parigha", "Shiva",
        "Siddha", "Sadhya", "Shubha", "Shukla", "Brahma",
        "Indra", "Vaidhriti"
    ]
    
    # Karana names (11 karanas)
    KARANA_NAMES = [
        "Bava", "Balava", "Kaulava", "Taitila", "Garija",
        "Vanija", "Vishti", "Shakuni", "Chatushpada", "Naga", "Kimstughna"
    ]
    
    # Nakshatra data with gana classification
    NAKSHATRA_DATA = {
        1: {"name": "Ashwini", "lord": "Ketu", "deity": "Ashwini Kumaras", 
            "symbol": "Horse's head", "gana": "Deva", "quality": "Light"},
        2: {"name": "Bharani", "lord": "Venus", "deity": "Yama", 
            "symbol": "Yoni", "gana": "Manushya", "quality": "Fierce"},
        3: {"name": "Krittika", "lord": "Sun", "deity": "Agni", 
            "symbol": "Razor", "gana": "Rakshasa", "quality": "Mixed"},
        4: {"name": "Rohini", "lord": "Moon", "deity": "Brahma", 
            "symbol": "Chariot", "gana": "Manushya", "quality": "Fixed"},
        5: {"name": "Mrigashira", "lord": "Mars", "deity": "Soma", 
            "symbol": "Deer's head", "gana": "Deva", "quality": "Soft"},
        6: {"name": "Ardra", "lord": "Rahu", "deity": "Rudra", 
            "symbol": "Teardrop", "gana": "Manushya", "quality": "Sharp"},
        7: {"name": "Punarvasu", "lord": "Jupiter", "deity": "Aditi", 
            "symbol": "Bow", "gana": "Deva", "quality": "Movable"},
        8: {"name": "Pushya", "lord": "Saturn", "deity": "Brihaspati", 
            "symbol": "Lotus", "gana": "Deva", "quality": "Light"},
        9: {"name": "Ashlesha", "lord": "Mercury", "deity": "Nagas", 
            "symbol": "Serpent", "gana": "Rakshasa", "quality": "Sharp"},
        10: {"name": "Magha", "lord": "Ketu", "deity": "Pitris", 
             "symbol": "Throne", "gana": "Rakshasa", "quality": "Fierce"},
        11: {"name": "Purva Phalguni", "lord": "Venus", "deity": "Bhaga", 
             "symbol": "Hammock", "gana": "Manushya", "quality": "Fierce"},
        12: {"name": "Uttara Phalguni", "lord": "Sun", "deity": "Aryaman", 
             "symbol": "Bed", "gana": "Manushya", "quality": "Fixed"},
        13: {"name": "Hasta", "lord": "Moon", "deity": "Savitar", 
             "symbol": "Hand", "gana": "Deva", "quality": "Light"},
        14: {"name": "Chitra", "lord": "Mars", "deity": "Tvashtar", 
             "symbol": "Pearl", "gana": "Rakshasa", "quality": "Soft"},
        15: {"name": "Swati", "lord": "Rahu", "deity": "Vayu", 
             "symbol": "Coral", "gana": "Deva", "quality": "Movable"},
        16: {"name": "Vishakha", "lord": "Jupiter", "deity": "Indra-Agni", 
             "symbol": "Triumphal arch", "gana": "Rakshasa", "quality": "Mixed"},
        17: {"name": "Anuradha", "lord": "Saturn", "deity": "Mitra", 
             "symbol": "Lotus", "gana": "Deva", "quality": "Soft"},
        18: {"name": "Jyeshtha", "lord": "Mercury", "deity": "Indra", 
             "symbol": "Earring", "gana": "Rakshasa", "quality": "Sharp"},
        19: {"name": "Mula", "lord": "Ketu", "deity": "Nirriti", 
             "symbol": "Root", "gana": "Rakshasa", "quality": "Sharp"},
        20: {"name": "Purva Ashadha", "lord": "Venus", "deity": "Apas", 
             "symbol": "Fan", "gana": "Manushya", "quality": "Fierce"},
        21: {"name": "Uttara Ashadha", "lord": "Sun", "deity": "Vishvadevas", 
             "symbol": "Elephant tusk", "gana": "Manushya", "quality": "Fixed"},
        22: {"name": "Shravana", "lord": "Moon", "deity": "Vishnu", 
             "symbol": "Ear", "gana": "Deva", "quality": "Movable"},
        23: {"name": "Dhanishta", "lord": "Mars", "deity": "Vasus", 
             "symbol": "Drum", "gana": "Rakshasa", "quality": "Movable"},
        24: {"name": "Shatabhisha", "lord": "Rahu", "deity": "Varuna", 
             "symbol": "Empty circle", "gana": "Rakshasa", "quality": "Movable"},
        25: {"name": "Purva Bhadrapada", "lord": "Jupiter", "deity": "Aja Ekapada", 
             "symbol": "Sword", "gana": "Manushya", "quality": "Fierce"},
        26: {"name": "Uttara Bhadrapada", "lord": "Saturn", "deity": "Ahir Budhnya", 
             "symbol": "Twins", "gana": "Manushya", "quality": "Fixed"},
        27: {"name": "Revati", "lord": "Mercury", "deity": "Pushan", 
             "symbol": "Drum", "gana": "Deva", "quality": "Soft"}
    }
    
    def __init__(self, ephemeris_path: str = None):
        """Initialize Enhanced Panchanga calculator."""
        if ephemeris_path:
            swe.set_ephe_path(ephemeris_path)
    
    def calculate_complete_panchanga(
        self,
        date: datetime,
        latitude: float,
        longitude: float,
        timezone_str: str = "UTC",
        ayanamsa_type: str = "LAHIRI"
    ) -> Dict[str, Any]:
        """
        Calculate complete panchanga for a given date and location.
        
        Args:
            date: Date and time for panchanga calculation
            latitude: Latitude in decimal degrees
            longitude: Longitude in decimal degrees
            timezone_str: Timezone string (e.g., 'Asia/Kolkata', 'America/New_York')
            ayanamsa_type: Ayanamsa system (default: LAHIRI)
            
        Returns:
            Complete panchanga data dictionary
        """
        
        try:
            # Get Julian Day
            jd = swe.julday(date.year, date.month, date.day, date.hour + date.minute/60.0)
            
            # Get ayanamsa value
            if ayanamsa_type == "LAHIRI":
                ayanamsa_id = swe.SIDM_LAHIRI
            else:
                ayanamsa_id = swe.SIDM_LAHIRI
            
            swe.set_sid_mode(ayanamsa_id)
            ayanamsa_value = swe.get_ayanamsa_ex(jd, ayanamsa_id)[1]
            
            # Calculate all panchanga elements
            tithi_data = self._calculate_tithi_with_paksha(jd)
            nakshatra_data = self._calculate_nakshatra_with_pada(jd)
            yoga = self._calculate_yoga(jd)
            karana = self._calculate_karana(jd)
            vara = self._get_vara(date.weekday())
            
            # Calculate sun timings with timezone
            sun_timings = self._calculate_sun_timings(date, latitude, longitude, timezone_str)
            
            # Calculate moon timings with timezone
            moon_timings = self._calculate_moon_timings(date, latitude, longitude, jd, timezone_str)
            
            # Calculate inauspicious periods
            inauspicious = self._calculate_inauspicious_periods(
                sun_timings, date.weekday()
            )
            
            # Determine auspiciousness
            auspicious_info = self._get_auspicious_info(
                tithi_data, nakshatra_data, yoga
            )
            
            # Calculate Ritu (season)
            ritu = self._calculate_ritu(jd)
            
            # Calculate Masa (lunar month)
            masa = self._calculate_masa(jd)
            
            # Calculate Abhijit Muhurta
            abhijit_muhurta = self._calculate_abhijit_muhurta(sun_timings)
            
            return {
                "date": date.strftime("%Y-%m-%d"),
                "location": {
                    "latitude": latitude,
                    "longitude": longitude
                },
                "ayanamsa": {
                    "type": ayanamsa_type,
                    "value": round(ayanamsa_value, 6),
                    "description": f"Precession correction: {round(ayanamsa_value, 2)}°"
                },
                "tithi": tithi_data,
                "nakshatra": nakshatra_data,
                "yoga": yoga,
                "karana": karana,
                "vara": vara,
                "ritu": ritu,
                "masa": masa,
                "sunrise": sun_timings["sunrise"],  # Legacy field
                "sunset": sun_timings["sunset"],    # Legacy field
                "sun_timings": sun_timings,
                "moon_timings": moon_timings,
                "rahukala": inauspicious["rahukala"],     # Legacy field
                "gulikakala": inauspicious["gulikakala"], # Legacy field
                "inauspicious_periods": inauspicious,
                "auspicious_info": auspicious_info,
                "abhijit_muhurta": abhijit_muhurta
            }
        except Exception as e:
            logger.error(f"Enhanced Panchanga calculation failed: {e}", exc_info=True)
            raise
    
    def _calculate_tithi_with_paksha(self, jd: float) -> Dict[str, Any]:
        """Calculate tithi with paksha information."""
        
        # Get Sun and Moon positions
        sun_data = swe.calc_ut(jd, swe.SUN)[0]
        moon_data = swe.calc_ut(jd, swe.MOON)[0]
        
        sun_lon = sun_data[0]
        moon_lon = moon_data[0]
        
        # Calculate tithi
        diff = (moon_lon - sun_lon) % 360
        tithi_num = int(diff / 12) + 1
        
        # Determine paksha
        if tithi_num <= 15:
            paksha = "Shukla"
            paksha_english = "Bright"
        else:
            paksha = "Krishna"
            paksha_english = "Dark"
            tithi_num = tithi_num - 15
        
        # Get tithi name
        if tithi_num == 15 and paksha == "Shukla":
            tithi_name = "Purnima"
        elif tithi_num == 15 and paksha == "Krishna":
            tithi_name = "Amavasya"
        else:
            tithi_name = self.TITHI_NAMES[min(tithi_num - 1, 14)]
        
        # Calculate balance
        tithi_elapsed = (diff % 12) / 12
        tithi_balance = 1 - tithi_elapsed
        
        # Determine quality
        quality = self._get_tithi_quality(tithi_num)
        
        return {
            "number": tithi_num,
            "name": tithi_name,
            "paksha": paksha,
            "paksha_english": paksha_english,
            "lord": self._get_tithi_lord(tithi_num),
            "deity": self._get_tithi_deity(tithi_num),
            "balance_percentage": round(tithi_balance * 100, 2),
            "quality": quality,
            "description": self._get_tithi_description(tithi_name)
        }
    
    def _calculate_nakshatra_with_pada(self, jd: float) -> Dict[str, Any]:
        """Calculate nakshatra with pada and gana information."""
        
        moon_data = swe.calc_ut(jd, swe.MOON)[0]
        moon_lon = moon_data[0]
        
        # Apply ayanamsa
        ayanamsa = swe.get_ayanamsa_ut(jd)
        sidereal_moon = (moon_lon - ayanamsa) % 360
        
        # Calculate nakshatra
        nak_num = int(sidereal_moon / 13.3333) + 1
        if nak_num > 27:
            nak_num = 27
        
        # Calculate pada
        degree_in_nak = sidereal_moon % 13.3333
        pada = int(degree_in_nak / 3.3333) + 1
        if pada > 4:
            pada = 4
        
        # Get nakshatra data
        nak_data = self.NAKSHATRA_DATA.get(nak_num, self.NAKSHATRA_DATA[1])
        
        return {
            "number": nak_num,
            "name": nak_data["name"],
            "pada": pada,
            "lord": nak_data["lord"],
            "deity": nak_data["deity"],
            "symbol": nak_data["symbol"],
            "gana": nak_data["gana"],  # Deva/Manushya/Rakshasa
            "quality": nak_data["quality"],
            "description": self._get_nakshatra_description(nak_data["gana"])
        }
    
    def _calculate_yoga(self, jd: float) -> Dict[str, Any]:
        """Calculate yoga."""
        
        sun_data = swe.calc_ut(jd, swe.SUN)[0]
        moon_data = swe.calc_ut(jd, swe.MOON)[0]
        
        sun_lon = sun_data[0]
        moon_lon = moon_data[0]
        
        # Apply ayanamsa
        ayanamsa = swe.get_ayanamsa_ut(jd)
        
        # Yoga = (Sun + Moon) / 13.3333 (sidereal)
        sun_sid = (sun_lon - ayanamsa) % 360
        moon_sid = (moon_lon - ayanamsa) % 360
        
        yoga_sum = (sun_sid + moon_sid) % 360
        yoga_num = int(yoga_sum / 13.3333) + 1
        
        if yoga_num > 27:
            yoga_num = 27
        
        yoga_name = self.YOGA_NAMES[yoga_num - 1]
        
        return {
            "number": yoga_num,
            "name": yoga_name,
            "description": self._get_yoga_description(yoga_name)
        }
    
    def _calculate_karana(self, jd: float) -> Dict[str, Any]:
        """Calculate karana."""
        
        sun_data = swe.calc_ut(jd, swe.SUN)[0]
        moon_data = swe.calc_ut(jd, swe.MOON)[0]
        
        sun_lon = sun_data[0]
        moon_lon = moon_data[0]
        
        diff = (moon_lon - sun_lon) % 360
        karana_num = int(diff / 6) % 60
        
        # Map to 11 karanas (7 movable + 4 fixed)
        if karana_num < 57:
            karana_index = karana_num % 7
        else:
            karana_index = 7 + (karana_num - 57)
        
        if karana_index >= len(self.KARANA_NAMES):
            karana_index = 0
        
        karana_name = self.KARANA_NAMES[karana_index]
        
        return {
            "name": karana_name,
            "description": self._get_karana_description(karana_name)
        }
    
    def _calculate_sun_timings(
        self,
        date: datetime,
        latitude: float,
        longitude: float,
        timezone_str: str = None
    ) -> Dict[str, Any]:
        """Calculate sunrise and sunset in local timezone."""
        
        try:
            location = LocationInfo(
                latitude=latitude,
                longitude=longitude
            )
            
            s = sun(location.observer, date=date.date())
            
            sunrise_utc = s['sunrise']
            sunset_utc = s['sunset']
            
            # Convert to local timezone if provided
            if timezone_str:
                try:
                    local_tz = pytz.timezone(timezone_str)
                    sunrise = sunrise_utc.astimezone(local_tz)
                    sunset = sunset_utc.astimezone(local_tz)
                except:
                    sunrise = sunrise_utc
                    sunset = sunset_utc
            else:
                sunrise = sunrise_utc
                sunset = sunset_utc
            
            # Calculate day duration
            duration = (sunset - sunrise).total_seconds() / 3600
            
            return {
                "sunrise": sunrise.strftime("%H:%M"),
                "sunset": sunset.strftime("%H:%M"),
                "day_duration_hours": round(duration, 2),
                "sunrise_dt": sunrise,  # Store for abhijit calculation
                "sunset_dt": sunset
            }
            
        except Exception as e:
            logger.warning(f"Could not calculate sun timings: {e}")
            return {
                "sunrise": "06:00",
                "sunset": "18:00",
                "day_duration_hours": 12.0
            }
    
    def _calculate_moon_timings(
        self,
        date: datetime,
        latitude: float,
        longitude: float,
        jd: float,
        timezone_str: str = "UTC"
    ) -> Dict[str, Any]:
        """Calculate moonrise and moonset with timezone conversion."""
        
        try:
            # Calculate moonrise
            moonrise_result = swe.rise_trans(
                jd,
                swe.MOON,
                longitude,
                latitude,
                0,
                0,
                0,
                swe.CALC_RISE | swe.BIT_DISC_CENTER
            )
            
            # Calculate moonset
            moonset_result = swe.rise_trans(
                jd,
                swe.MOON,
                longitude,
                latitude,
                0,
                0,
                0,
                swe.CALC_SET | swe.BIT_DISC_CENTER
            )
            
            moonrise = None
            moonset = None
            
            # Convert timezone string to pytz timezone
            try:
                import pytz
                tz = pytz.timezone(timezone_str)
            except:
                tz = None
            
            if moonrise_result[1][0] > 0:
                mr_jd = moonrise_result[1][0]
                # Get UTC datetime first, then convert to local
                mr_dt_utc = self._jd_to_datetime(mr_jd, None)
                if tz:
                    mr_dt_utc = pytz.utc.localize(mr_dt_utc)
                    mr_dt = mr_dt_utc.astimezone(tz)
                else:
                    mr_dt = mr_dt_utc
                moonrise = mr_dt.strftime("%H:%M")
            
            if moonset_result[1][0] > 0:
                ms_jd = moonset_result[1][0]
                # Get UTC datetime first, then convert to local
                ms_dt_utc = self._jd_to_datetime(ms_jd, None)
                if tz:
                    ms_dt_utc = pytz.utc.localize(ms_dt_utc)
                    ms_dt = ms_dt_utc.astimezone(tz)
                else:
                    ms_dt = ms_dt_utc
                moonset = ms_dt.strftime("%H:%M")
            
            return {
                "moonrise": moonrise if moonrise else "Not visible",
                "moonset": moonset if moonset else "Not visible"
            }
            
        except Exception as e:
            logger.warning(f"Could not calculate moon timings: {e}")
            return {
                "moonrise": "Not calculated",
                "moonset": "Not calculated"
            }
    
    def _calculate_inauspicious_periods(
        self,
        sun_timings: Dict,
        weekday: int
    ) -> Dict[str, Any]:
        """Calculate Rahukala, Gulikakala, and Yamaghanta."""
        
        try:
            sunrise = datetime.strptime(sun_timings["sunrise"], "%H:%M")
            sunset = datetime.strptime(sun_timings["sunset"], "%H:%M")
            
            day_duration = (sunset - sunrise).total_seconds()
            one_eighth = day_duration / 8
            
            # Rahukala timing based on weekday (0=Monday, 6=Sunday)
            rahukala_index = {0: 1, 1: 6, 2: 4, 3: 5, 4: 3, 5: 2, 6: 7}
            rahu_start = sunrise + timedelta(seconds=rahukala_index[weekday] * one_eighth)
            rahu_end = rahu_start + timedelta(seconds=one_eighth)
            
            # Gulikakala timing based on weekday
            gulika_index = {0: 5, 1: 4, 2: 3, 3: 2, 4: 1, 5: 6, 6: 5}
            gulika_start = sunrise + timedelta(seconds=gulika_index[weekday] * one_eighth)
            gulika_end = gulika_start + timedelta(seconds=one_eighth)
            
            # Yamaghanta (death period) - middle of day
            yama_start = sunrise + timedelta(seconds=3.5 * one_eighth)
            yama_end = yama_start + timedelta(seconds=one_eighth)
            
            return {
                "rahukala": {
                    "start": rahu_start.strftime('%H:%M'),
                    "end": rahu_end.strftime('%H:%M'),
                    "duration_minutes": int(one_eighth / 60)
                },
                "gulikakala": {
                    "start": gulika_start.strftime('%H:%M'),
                    "end": gulika_end.strftime('%H:%M'),
                    "duration_minutes": int(one_eighth / 60),
                    "also_known_as": "Mandi"
                },
                "yamaghanta": {
                    "start": yama_start.strftime('%H:%M'),
                    "end": yama_end.strftime('%H:%M'),
                    "duration_minutes": int(one_eighth / 60),
                    "severity": "Moderate"
                }
            }
            
        except Exception as e:
            logger.warning(f"Could not calculate inauspicious periods: {e}")
            return {
                "rahukala": {
                    "start": "N/A",
                    "end": "N/A",
                    "duration_minutes": 0
                },
                "gulikakala": {
                    "start": "N/A",
                    "end": "N/A",
                    "duration_minutes": 0,
                    "also_known_as": "Mandi"
                },
                "yamaghanta": {
                    "start": "N/A",
                    "end": "N/A",
                    "duration_minutes": 0,
                    "severity": "Moderate"
                }
            }
    
    def _get_auspicious_info(
        self,
        tithi: Dict,
        nakshatra: Dict,
        yoga: Dict
    ) -> Dict[str, Any]:
        """Determine overall auspiciousness."""
        
        auspicious_tithis = [
            "Dwitiya", "Tritiya", "Panchami", "Saptami", 
            "Dashami", "Ekadashi", "Purnima"
        ]
        
        auspicious_nakshatras = [
            "Ashwini", "Rohini", "Pushya", "Hasta", 
            "Shravana", "Uttara Phalguni", "Uttara Ashadha"
        ]
        
        score = 0
        reasons = []
        
        if tithi["name"] in auspicious_tithis:
            score += 1
            reasons.append(f"Auspicious tithi: {tithi['name']}")
        
        if nakshatra["name"] in auspicious_nakshatras:
            score += 1
            reasons.append(f"Auspicious nakshatra: {nakshatra['name']}")
        
        if nakshatra["gana"] == "Deva":
            score += 0.5
            reasons.append("Deva gana nakshatra (divine quality)")
        
        # Determine level
        if score >= 2:
            level = "Highly Auspicious"
            recommendation = "Excellent for important activities, new beginnings, spiritual practices"
        elif score >= 1:
            level = "Moderately Auspicious"
            recommendation = "Good for most activities, avoid major risks"
        else:
            level = "Normal"
            recommendation = "Proceed with normal caution, focus on routine tasks"
        
        return {
            "level": level,
            "score": round(score, 1),
            "reasons": reasons,
            "recommendation": recommendation
        }
    
    def _calculate_ritu(self, jd: float) -> Dict[str, Any]:
        """Calculate Ritu (Vedic season) based on Sun's sidereal longitude."""
        try:
            sun_data = swe.calc_ut(jd, swe.SUN)[0]
            sun_lon = sun_data[0]
            
            # Apply ayanamsa to get sidereal longitude
            ayanamsa = swe.get_ayanamsa_ut(jd)
            sun_sid = (sun_lon - ayanamsa) % 360
            
            # Determine Ritu based on Sun's longitude
            if 0 <= sun_sid < 60:
                ritu_name = "Vasanta"
                season = "Spring"
                months = "March-April"
            elif 60 <= sun_sid < 120:
                ritu_name = "Grishma"
                season = "Summer"
                months = "May-June"
            elif 120 <= sun_sid < 180:
                ritu_name = "Varsha"
                season = "Monsoon"
                months = "July-August"
            elif 180 <= sun_sid < 240:
                ritu_name = "Sharad"
                season = "Autumn"
                months = "September-October"
            elif 240 <= sun_sid < 300:
                ritu_name = "Hemanta"
                season = "Pre-winter"
                months = "November-December"
            else:  # 300 <= sun_sid < 360
                ritu_name = "Shishira"
                season = "Winter"
                months = "January-February"
            
            return {
                "name": ritu_name,
                "english": season,
                "months": months,
                "sun_longitude": round(sun_sid, 2)
            }
        except Exception as e:
            logger.warning(f"Could not calculate Ritu: {e}")
            return {"name": "N/A", "english": "N/A", "months": "N/A"}
    
    def _calculate_masa(self, jd: float) -> Dict[str, Any]:
        """Calculate Masa (Vedic lunar month) based on Sun's zodiac position."""
        try:
            sun_data = swe.calc_ut(jd, swe.SUN)[0]
            sun_lon = sun_data[0]
            
            # Apply ayanamsa
            ayanamsa = swe.get_ayanamsa_ut(jd)
            sun_sid = (sun_lon - ayanamsa) % 360
            
            # Determine Masa based on Sun's zodiac sign
            sign_num = int(sun_sid / 30)
            
            masa_names = [
                "Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya",
                "Tula", "Vrishchika", "Dhanu", "Makara", "Kumbha", "Meena"
            ]
            
            lunar_month_names = [
                "Chaitra", "Vaisakha", "Jyeshtha", "Ashadha",
                "Shravana", "Bhadrapada", "Ashvina", "Kartika",
                "Margashirsha", "Pausha", "Magha", "Phalguna"
            ]
            
            sign_name = masa_names[sign_num]
            # Masa corresponds to sign (Mesha=Chaitra, etc)
            masa_name = lunar_month_names[sign_num]
            
            return {
                "name": masa_name,
                "sign": sign_name,
                "sign_number": sign_num + 1
            }
        except Exception as e:
            logger.warning(f"Could not calculate Masa: {e}")
            return {"name": "N/A", "sign": "N/A"}
    
    def _calculate_abhijit_muhurta(self, sun_timings: Dict) -> Dict[str, Any]:
        """Calculate Abhijit Muhurta - most auspicious time."""
        try:
            sunrise_dt = sun_timings.get("sunrise_dt")
            sunset_dt = sun_timings.get("sunset_dt")
            
            if not sunrise_dt or not sunset_dt:
                return {"start": "N/A", "end": "N/A", "description": "Not available"}
            
            # Calculate apparent noon (midpoint between sunrise and sunset)
            day_duration = (sunset_dt - sunrise_dt).total_seconds()
            noon_seconds = day_duration / 2
            noon = sunrise_dt + timedelta(seconds=noon_seconds)
            
            # Abhijit is 24 minutes before and after noon (48 minutes total)
            abhijit_start = noon - timedelta(minutes=24)
            abhijit_end = noon + timedelta(minutes=24)
            
            return {
                "start": abhijit_start.strftime("%H:%M"),
                "end": abhijit_end.strftime("%H:%M"),
                "duration_minutes": 48,
                "description": "Most auspicious time - suitable for all important activities"
            }
        except Exception as e:
            logger.warning(f"Could not calculate Abhijit Muhurta: {e}")
            return {
                "start": "N/A",
                "end": "N/A",
                "description": "Calculation failed"
            }
    
    # Helper methods for names and descriptions
    
    def _get_vara(self, weekday: int) -> Dict[str, str]:
        """Get weekday (vara) information."""
        vara_names = {
            0: {"sanskrit": "Soma", "english": "Monday", "lord": "Moon"},
            1: {"sanskrit": "Mangala", "english": "Tuesday", "lord": "Mars"},
            2: {"sanskrit": "Budha", "english": "Wednesday", "lord": "Mercury"},
            3: {"sanskrit": "Guru", "english": "Thursday", "lord": "Jupiter"},
            4: {"sanskrit": "Shukra", "english": "Friday", "lord": "Venus"},
            5: {"sanskrit": "Shani", "english": "Saturday", "lord": "Saturn"},
            6: {"sanskrit": "Ravi", "english": "Sunday", "lord": "Sun"}
        }
        return vara_names.get(weekday, vara_names[0])
    
    def _get_tithi_lord(self, tithi_num: int) -> str:
        """Get ruling planet for tithi."""
        lords = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
        return lords[(tithi_num - 1) % 7]
    
    def _get_tithi_deity(self, tithi_num: int) -> str:
        """Get presiding deity for tithi."""
        deities = [
            "Agni", "Brahma", "Gauri", "Ganesha", "Naga",
            "Kartikeya", "Indra", "Vasus", "Durga", "Yama",
            "Vishvadevas", "Vishnu", "Kamadeva", "Shiva", "Chandra"
        ]
        return deities[min(tithi_num - 1, 14)]
    
    def _get_tithi_quality(self, tithi_num: int) -> str:
        """Get quality of tithi."""
        if tithi_num in [2, 3, 5, 7, 10, 11, 13]:
            return "Auspicious"
        elif tithi_num in [4, 9, 14]:
            return "Inauspicious"
        else:
            return "Mixed"
    
    def _get_tithi_description(self, tithi_name: str) -> str:
        """Get description of tithi."""
        descriptions = {
            "Pratipada": "New beginnings, starting projects",
            "Dwitiya": "Good for finances, artistic work",
            "Tritiya": "Auspicious for all activities",
            "Purnima": "Full moon - spiritual practices, charity",
            "Amavasya": "New moon - ancestor worship, introspection"
        }
        return descriptions.get(tithi_name, "General activities")
    
    def _get_nakshatra_description(self, gana: str) -> str:
        """Get description based on gana."""
        descriptions = {
            "Deva": "Divine nature - spiritual, harmonious, peaceful",
            "Manushya": "Human nature - practical, ambitious, worldly",
            "Rakshasa": "Intense nature - powerful, transformative, unconventional"
        }
        return descriptions.get(gana, "")
    
    def _get_yoga_description(self, yoga_name: str) -> str:
        """Get yoga description."""
        # Simplified descriptions
        return f"{yoga_name} yoga - influences daily activities"
    
    def _get_karana_description(self, karana_name: str) -> str:
        """Get karana description."""
        return f"{karana_name} karana - half-tithi period"
    
    def _jd_to_datetime(self, jd: float, tz_info) -> datetime:
        """Convert Julian Day to datetime."""
        result = swe.revjul(jd)
        dt = datetime(
            result[0], result[1], result[2],
            result[3], int(result[4] * 60)
        )
        if tz_info:
            dt = dt.replace(tzinfo=tz_info)
        return dt
