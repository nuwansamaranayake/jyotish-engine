"""
Dagdha Lagna Service

Service for Dagdha Lagna (Burnt Ascendant) muhurta calculations.
Used for electional astrology to find auspicious timings.
"""

from typing import Dict, List
from datetime import datetime, date
import calendar

from src.models.dagdha_lagna import (
    DagdhaLagnaCheck, ActivitySuitability, DagdhaLagnaMuhurta,
    DagdhaQuality, DagdhaSeverity, DagdhaLagnaReference,
    DagdhaAnalysis, SafeTimeWindow, DagdhaLagnaMuhurtaNew,
    DagdhaNatalAnalysis, Weekday, DagdhaVerdict
)
import swisseph as swe


class DagdhaLagnaService:
    """Service for Dagdha Lagna calculations"""
    
    # Traditional Dagdha Lagna combinations (Weekday -> Dagdha Signs)
    # From Muhurta Chintamani - Classical Text
    # Weekday index (0=Monday, 6=Sunday)
    # Mnemonic: "Li-Sc-Le-Sa-Cap-Vi-Pi"
    DAGDHA_RULES = {
        0: ['Scorpio'],      # Monday
        1: ['Leo'],          # Tuesday (CORRECTED from Sagittarius)
        2: ['Sagittarius'],  # Wednesday (CORRECTED from Capricorn)
        3: ['Capricorn'],    # Thursday (CORRECTED from Aquarius)
        4: ['Virgo'],        # Friday (CORRECTED from Pisces)
        5: ['Pisces'],       # Saturday (CORRECTED from Aries)
        6: ['Libra']         # Sunday
    }
    
    DAGDHA_TABLE = {
        'Sunday': ['Libra'],
        'Monday': ['Scorpio'],
        'Tuesday': ['Leo'],          # CORRECTED from Sagittarius
        'Wednesday': ['Sagittarius'], # CORRECTED from Capricorn
        'Thursday': ['Capricorn'],    # CORRECTED from Aquarius
        'Friday': ['Virgo'],          # CORRECTED from Pisces
        'Saturday': ['Pisces']        # CORRECTED from Aries
    }
    
    WEEKDAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 
                'Friday', 'Saturday', 'Sunday']
    
    # Extended table (some texts mention additional combinations)
    # Includes opposite signs as also afflicted
    EXTENDED_DAGDHA = {
        'Sunday': ['Libra', 'Aries'],      # Libra primary, Aries opposite
        'Monday': ['Scorpio', 'Taurus'],   # Scorpio primary, Taurus opposite
        'Tuesday': ['Leo', 'Aquarius'],    # Leo primary, Aquarius opposite (CORRECTED)
        'Wednesday': ['Sagittarius', 'Gemini'],  # Sagittarius primary, Gemini opposite (CORRECTED)
        'Thursday': ['Capricorn', 'Cancer'],     # Capricorn primary, Cancer opposite (CORRECTED)
        'Friday': ['Virgo', 'Pisces'],     # Virgo primary, Pisces opposite (CORRECTED)
        'Saturday': ['Pisces', 'Virgo']    # Pisces primary, Virgo opposite (CORRECTED)
    }
    
    SIGNS = [
        'Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
        'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
    ]
    
    # Activity classifications
    AVOID_ON_DAGDHA = [
        'Marriage ceremonies',
        'New business launch',
        'House warming',
        'Vehicle purchase',
        'Starting education',
        'Important contracts',
        'Long journeys',
        'Religious ceremonies'
    ]
    
    ACCEPTABLE_ON_DAGDHA = [
        'Demolition work',
        'Cleaning activities',
        'Debt repayment',
        'Medical treatment',
        'Legal matters (against enemies)',
        'Breaking old patterns'
    ]
    
    def check_dagdha_lagna(
        self,
        datetime_obj: datetime,
        ascendant_degree: float,
        latitude: float,
        longitude: float,
        location_name: str = "Unknown",
        use_extended: bool = False
    ) -> DagdhaLagnaCheck:
        """
        Check if a given time has Dagdha Lagna.
        
        Args:
            datetime_obj: Date and time to check
            ascendant_degree: Ascendant degree (0-360)
            latitude: Location latitude
            longitude: Location longitude
            location_name: Name of location
            use_extended: Use extended Dagdha table
            
        Returns:
            Dagdha Lagna check result
        """
        
        # Get weekday name
        weekday = calendar.day_name[datetime_obj.weekday()]
        
        # Get ascendant sign
        sign_num = int(ascendant_degree / 30)
        asc_sign = self.SIGNS[sign_num]
        
        # Select table
        table = self.EXTENDED_DAGDHA if use_extended else self.DAGDHA_TABLE
        
        # Check if Dagdha
        dagdha_signs = table.get(weekday, [])
        is_dagdha = asc_sign in dagdha_signs
        
        # Determine quality and severity
        if is_dagdha:
            quality = DagdhaQuality.DAGDHA
            severity = DagdhaSeverity.HIGH
            interpretation = (
                f"⚠️ DAGDHA LAGNA: {asc_sign} rising on {weekday} is inauspicious. "
                f"Avoid starting new ventures. Time is burnt/afflicted."
            )
        else:
            quality = DagdhaQuality.FAVORABLE
            severity = DagdhaSeverity.NONE
            interpretation = (
                f"✅ FAVORABLE: {asc_sign} rising on {weekday} is suitable. "
                f"No Dagdha affliction present."
            )
        
        return DagdhaLagnaCheck(
            weekday=weekday,
            ascendant_sign=asc_sign,
            ascendant_degree=ascendant_degree,
            is_dagdha=is_dagdha,
            quality=quality,
            severity=severity,
            interpretation=interpretation,
            datetime=datetime_obj.isoformat(),
            location={
                'name': location_name,
                'latitude': latitude,
                'longitude': longitude
            }
        )
    
    def analyze_muhurta(
        self,
        datetime_obj: datetime,
        ascendant_degree: float,
        latitude: float,
        longitude: float,
        location_name: str = "Unknown",
        activity_type: str = None
    ) -> DagdhaLagnaMuhurta:
        """
        Complete muhurta analysis with Dagdha Lagna check.
        
        Args:
            datetime_obj: Date and time to analyze
            ascendant_degree: Ascendant degree
            latitude: Location latitude
            longitude: Location longitude
            location_name: Location name
            activity_type: Specific activity to analyze (optional)
            
        Returns:
            Complete muhurta analysis
        """
        
        # Basic Dagdha check
        check_result = self.check_dagdha_lagna(
            datetime_obj, ascendant_degree,
            latitude, longitude, location_name
        )
        
        # Activity analysis
        activities = self._analyze_activities(check_result, activity_type)
        
        # General assessment
        if check_result.is_dagdha:
            general_suitability = (
                "❌ NOT RECOMMENDED: This time has Dagdha Lagna. "
                "Avoid auspicious ceremonies and new beginnings. "
                "Only specific activities are suitable."
            )
            precautions = [
                "Do not start new ventures",
                "Avoid marriage and auspicious ceremonies",
                "Postpone important decisions",
                "Delay purchases and investments",
                "Avoid travel to new places"
            ]
            favorable = self.ACCEPTABLE_ON_DAGDHA
        else:
            general_suitability = (
                "✅ SUITABLE: This time is free from Dagdha affliction. "
                "Good for most auspicious activities. "
                "Check other muhurta factors for confirmation."
            )
            precautions = [
                "Still verify with other muhurta elements",
                "Check Panchang for Tithi, Nakshatra",
                "Ensure planetary positions are favorable"
            ]
            favorable = [
                "Most auspicious activities",
                "Marriage ceremonies",
                "Business ventures",
                "Education",
                "Purchases",
                "Travel",
                "Religious ceremonies"
            ]
        
        # Build reference data
        reference = self.get_reference_table()
        
        return DagdhaLagnaMuhurta(
            check_result=check_result,
            activities=activities,
            general_suitability=general_suitability,
            precautions=precautions,
            favorable_activities=favorable,
            reference=reference,
            metadata={
                'calculated_at': datetime.utcnow().isoformat(),
                'methodology': 'Muhurta Chintamani (Classical)',
                'table_used': 'Standard Dagdha Lagna'
            }
        )
    
    def _analyze_activities(
        self,
        check_result: DagdhaLagnaCheck,
        specific_activity: str = None
    ) -> List[ActivitySuitability]:
        """Analyze suitability for various activities"""
        
        activities = []
        
        if check_result.is_dagdha:
            # Activities to avoid
            for activity in self.AVOID_ON_DAGDHA:
                activities.append(ActivitySuitability(
                    activity_type=activity,
                    suitable=False,
                    reasons=[
                        "Dagdha Lagna present",
                        f"{check_result.ascendant_sign} rising on {check_result.weekday}",
                        "Inauspicious for new beginnings"
                    ],
                    alternative_suggestion=(
                        f"Choose time when {check_result.ascendant_sign} "
                        f"is not rising on {check_result.weekday}"
                    )
                ))
            
            # Activities that are acceptable
            for activity in self.ACCEPTABLE_ON_DAGDHA:
                activities.append(ActivitySuitability(
                    activity_type=activity,
                    suitable=True,
                    reasons=[
                        "Dagdha Lagna acceptable for destructive/corrective work",
                        "Traditional texts allow these activities"
                    ]
                ))
        else:
            # When not Dagdha - most activities suitable
            activities.append(ActivitySuitability(
                activity_type="General auspicious activities",
                suitable=True,
                reasons=[
                    "No Dagdha affliction",
                    f"{check_result.ascendant_sign} favorable on {check_result.weekday}"
                ]
            ))
        
        # Filter for specific activity if requested
        if specific_activity:
            activities = [a for a in activities if specific_activity.lower() in a.activity_type.lower()]
        
        return activities
    
    def get_reference_table(self) -> Dict:
        """Get complete Dagdha Lagna reference table"""
        
        return {
            'standard_table': self.DAGDHA_TABLE,
            'extended_table': self.EXTENDED_DAGDHA,
            'source': 'Muhurta Chintamani and other classical texts',
            'concept': (
                "Dagdha Lagna (Burnt Ascendant) occurs when specific signs "
                "rise on specific weekdays. These are considered inauspicious "
                "for starting new ventures and auspicious ceremonies."
            ),
            'usage': (
                "Check the rising sign (ascendant) at your chosen time. "
                "If it matches the Dagdha sign for that weekday, choose a "
                "different time. Wait for a non-Dagdha ascendant."
            ),
            'exceptions': (
                "Some destructive/corrective activities can be performed "
                "during Dagdha Lagna. These include demolition, debt repayment, "
                "breaking old patterns, and certain medical treatments."
            )
        }
    
    def find_next_favorable_time(
        self,
        start_datetime: datetime,
        latitude: float,
        longitude: float,
        hours_to_search: int = 24
    ) -> Dict:
        """
        Find next favorable time without Dagdha Lagna.
        
        This is a simplified version - full implementation would
        calculate ascendant for each hour.
        
        Returns:
            Suggestion for finding favorable time
        """
        
        weekday = calendar.day_name[start_datetime.weekday()]
        dagdha_signs = self.DAGDHA_TABLE.get(weekday, [])
        
        favorable_signs = [s for s in self.SIGNS if s not in dagdha_signs]
        
        return {
            'current_weekday': weekday,
            'dagdha_signs_today': dagdha_signs,
            'favorable_signs_today': favorable_signs,
            'suggestion': (
                f"Wait for ascendant to be in: {', '.join(favorable_signs)}. "
                f"Or choose a different day when your desired sign rises without Dagdha."
            ),
            'note': (
                "For precise timing, calculate ascendant for each hour "
                "and select when a favorable sign rises."
            )
        }
    
    def analyze_dagdha_with_moon(
        self,
        datetime_obj: datetime,
        ascendant_degree: float,
        moon_degree: float,
        latitude: float,
        longitude: float,
        location_name: str = "Unknown"
    ) -> DagdhaAnalysis:
        """
        Comprehensive Dagdha analysis with Moon cancellation check.
        
        Args:
            datetime_obj: Date and time to check
            ascendant_degree: Ascendant degree (0-360)
            moon_degree: Moon's longitude (0-360)
            latitude: Location latitude
            longitude: Location longitude
            location_name: Location name
            
        Returns:
            Complete Dagdha analysis with cancellation
        """
        weekday_idx = datetime_obj.weekday()
        weekday_name = self.WEEKDAYS[weekday_idx]
        
        # Get ascendant sign
        asc_sign_num = int(ascendant_degree / 30)
        asc_sign = self.SIGNS[asc_sign_num]
        
        # Get moon sign
        moon_sign_num = int(moon_degree / 30)
        moon_sign = self.SIGNS[moon_sign_num]
        
        # Check if Dagdha combination
        dagdha_signs = self.DAGDHA_RULES[weekday_idx]
        is_dagdha = asc_sign in dagdha_signs
        
        # Check for Dagdha Yoga Bhanga (cancellation)
        cancellation = False
        cancellation_reason = None
        
        if is_dagdha and moon_sign == asc_sign:
            cancellation = True
            cancellation_reason = "Moon in ascendant sign (Dagdha Yoga Bhanga)"
        
        # Determine final verdict
        if not is_dagdha:
            verdict = DagdhaVerdict.SAFE
            severity = "none"
        elif cancellation:
            verdict = DagdhaVerdict.SAFE_WITH_CANCELLATION
            severity = "low"
        else:
            verdict = DagdhaVerdict.DAGDHA
            severity = "high"
        
        # Build suitable/unsuitable activities
        if verdict == DagdhaVerdict.SAFE:
            suitable_for = [
                "Marriage ceremonies",
                "Business inauguration",
                "Property transactions",
                "Beginning journeys",
                "Important ceremonies"
            ]
        else:
            suitable_for = [
                "AVOID: Marriage",
                "AVOID: Business start",
                "AVOID: Major purchases",
                "AVOID: Travel start",
                "OK: Emergency situations",
                "OK: Routine activities"
            ]
        
        recommendation = self._get_recommendation_text(verdict, asc_sign, weekday_name)
        
        return DagdhaAnalysis(
            date_time=datetime_obj.isoformat(),
            weekday=Weekday(weekday_name),
            ascendant_sign=asc_sign,
            ascendant_degree=ascendant_degree,
            is_dagdha_combination=is_dagdha,
            dagdha_sign_for_day=dagdha_signs[0],
            cancellation_present=cancellation,
            cancellation_reason=cancellation_reason,
            moon_sign=moon_sign,
            final_verdict=verdict,
            severity=severity,
            recommendation=recommendation,
            suitable_for=suitable_for
        )
    
    def _get_recommendation_text(
        self,
        verdict: DagdhaVerdict,
        sign: str,
        weekday: str
    ) -> str:
        """Generate recommendation text based on verdict"""
        if verdict == DagdhaVerdict.SAFE:
            return f"✓ SAFE: {sign} ascendant on {weekday} is auspicious for muhurta"
        elif verdict == DagdhaVerdict.SAFE_WITH_CANCELLATION:
            return f"✓ SAFE: Dagdha cancelled by Moon in ascendant. Proceed with caution."
        else:
            return (
                f"✗ DAGDHA: {sign} ascendant on {weekday} is burned (inauspicious). "
                f"Choose different time or verify Moon position for cancellation."
            )
    
    def check_muhurta_comprehensive(
        self,
        datetime_obj: datetime,
        latitude: float,
        longitude: float,
        location_name: str = "Unknown",
        include_alternatives: bool = True
    ) -> DagdhaLagnaMuhurtaNew:
        """
        Complete muhurta check with Moon cancellation.
        
        Uses ChartCalculator to get accurate ascendant and Moon position.
        """
        from datetime import date
        
        # Calculate Julian day (UTC) and ascendant using Swiss Ephemeris
        year = datetime_obj.year
        month = datetime_obj.month
        day = datetime_obj.day
        hour = datetime_obj.hour + datetime_obj.minute / 60.0 + datetime_obj.second / 3600.0

        # Set sidereal mode (Lahiri)
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        jd = swe.julday(year, month, day, hour)

        # Whole sign houses; get ascendant from houses_ex
        houses = swe.houses_ex(jd, latitude, longitude, b'W', swe.FLG_SIDEREAL)
        ascendant_degree = houses[1][0]
        
        # Get Moon position (sidereal)
        from src.core.planets import PlanetCalculator
        planet_calc = PlanetCalculator()
        moon_data = planet_calc.calculate_planet_position('Moon', jd)
        moon_degree = moon_data['longitude']
        
        # Perform Dagdha analysis
        analysis = self.analyze_dagdha_with_moon(
            datetime_obj, ascendant_degree, moon_degree,
            latitude, longitude, location_name
        )
        
        # Find alternatives if Dagdha
        safe_windows = []
        if include_alternatives and analysis.final_verdict == DagdhaVerdict.DAGDHA:
            safe_windows = self._find_safe_windows_on_day(
                datetime_obj, latitude, longitude
            )
        
        return DagdhaLagnaMuhurtaNew(
            date=datetime_obj.date().isoformat(),
            location={
                'name': location_name,
                'latitude': latitude,
                'longitude': longitude
            },
            requested_time=datetime_obj.strftime('%H:%M'),
            analysis=analysis,
            safe_windows=safe_windows,
            dagdha_table=self.get_reference_table(),
            metadata={
                'calculated_at': datetime.utcnow().isoformat(),
                'methodology': 'Classical Muhurta Shastra'
            }
        )
    
    def _find_safe_windows_on_day(
        self,
        base_datetime: datetime,
        latitude: float,
        longitude: float
    ) -> List[SafeTimeWindow]:
        """
        Find safe (non-Dagdha) time windows on the given day.
        
        Calculates ascendant for each hour and identifies safe periods.
        """
        from datetime import timedelta
        from src.core.planets import PlanetCalculator
        
        safe_windows = []
        planet_calc = PlanetCalculator()
        
        # Check each hour of the day
        base_date = base_datetime.replace(hour=0, minute=0, second=0, microsecond=0)
        weekday_idx = base_date.weekday()
        dagdha_signs = self.DAGDHA_RULES[weekday_idx]
        
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        
        current_window_start = None
        current_asc_sign = None
        
        for hour in range(24):
            check_time = base_date + timedelta(hours=hour)
            year, month, day = check_time.year, check_time.month, check_time.day
            time_decimal = hour + 0.0
            
            jd = swe.julday(year, month, day, time_decimal)
            houses = swe.houses_ex(jd, latitude, longitude, b'W', swe.FLG_SIDEREAL)
            asc_degree = houses[1][0]
            asc_sign_num = int(asc_degree / 30)
            asc_sign = self.SIGNS[asc_sign_num]
            
            # Check if safe (not Dagdha)
            is_safe = asc_sign not in dagdha_signs
            
            if is_safe:
                if current_window_start is None:
                    # Start new window
                    current_window_start = f"{hour:02d}:00"
                    current_asc_sign = asc_sign
            else:
                if current_window_start is not None:
                    # Close current window
                    safe_windows.append(SafeTimeWindow(
                        start_time=current_window_start,
                        end_time=f"{hour:02d}:00",
                        ascendant_sign=current_asc_sign,
                        ascendant_degree_range=f"{asc_sign_num * 30}-{(asc_sign_num + 1) * 30}",
                        status="SAFE",
                        quality="Good"
                    ))
                    current_window_start = None
        
        # Close last window if it extends to end of day
        if current_window_start is not None:
            safe_windows.append(SafeTimeWindow(
                start_time=current_window_start,
                end_time="23:59",
                ascendant_sign=current_asc_sign,
                ascendant_degree_range=f"{asc_sign_num * 30}-{(asc_sign_num + 1) * 30}",
                status="SAFE",
                quality="Good"
            ))
        
        return safe_windows
    
    def analyze_natal_dagdha(
        self,
        chart_id: str,
        birth_datetime: datetime,
        ascendant_degree: float,
        moon_degree: float,
        latitude: float,
        longitude: float
    ) -> DagdhaNatalAnalysis:
        """
        Analyze Dagdha Lagna in a natal/birth chart.
        
        Determines if person was born during Dagdha Lagna and
        provides interpretations, challenges, and remedies.
        """
        # Get Dagdha analysis for birth time
        dagdha_analysis = self.analyze_dagdha_with_moon(
            birth_datetime, ascendant_degree, moon_degree,
            latitude, longitude
        )
        
        weekday = Weekday(self.WEEKDAYS[birth_datetime.weekday()])
        asc_sign_num = int(ascendant_degree / 30)
        asc_sign = self.SIGNS[asc_sign_num]
        
        is_dagdha = dagdha_analysis.final_verdict == DagdhaVerdict.DAGDHA
        
        # Life impact interpretation
        if not is_dagdha:
            life_impact = (
                "Birth occurred during favorable time without Dagdha affliction. "
                "This supports auspicious life beginnings and smooth progress in endeavors."
            )
            challenges = []
            remedies = ["Maintain regular spiritual practices", "Express gratitude for favorable birth time"]
        elif dagdha_analysis.cancellation_present:
            life_impact = (
                "Birth during Dagdha Lagna, but cancelled by Moon in ascendant. "
                "Initial challenges may arise but can be overcome through effort. "
                "Emotional intelligence and intuition help navigate obstacles."
            )
            challenges = [
                "May face initial delays in important life events",
                "Need extra effort to establish foundations",
                "Emotional ups and downs in early life"
            ]
            remedies = [
                "Strengthen Moon through white clothing and milk offerings",
                "Practice meditation and emotional balance",
                "Avoid starting major ventures on birth weekday unless Moon is well-placed",
                "Consult astrologer for muhurta selection"
            ]
        else:
            life_impact = (
                "Birth during Dagdha Lagna without cancellation. "
                "May experience challenges in new beginnings and ventures. "
                "Success comes through persistence, remedies, and careful timing. "
                "Not a curse but a karmic pattern requiring awareness."
            )
            challenges = [
                "Delays or obstacles in starting new ventures",
                "Need careful muhurta selection for important events",
                "May face initial resistance in major life changes",
                "Important to avoid birth weekday for auspicious activities",
                "Relationship or career beginnings may need extra support"
            ]
            remedies = [
                f"Avoid starting major activities on {weekday.value} when {asc_sign} rises",
                "Perform Ganesha puja before important beginnings",
                "Strengthen ascendant lord through gemstone or mantra",
                "Consult muhurta astrologer for marriage, business, property",
                "Practice regular charity on birth weekday",
                "Recite ascendant lord mantra 108 times daily",
                "Wear favorable colors for ascendant sign"
            ]
        
        # Nullification factors
        nullification_factors = []
        if dagdha_analysis.cancellation_present:
            nullification_factors.append("Moon in ascendant sign (Dagdha Yoga Bhanga)")
        
        # Additional nullification checks (classical texts mention these)
        # These would require full chart analysis
        nullification_factors.extend([
            "Note: Full chart analysis may reveal additional mitigating factors:",
            "- Jupiter's aspect on ascendant",
            "- Benefic planets in Kendra houses",
            "- Strong ascendant lord in own sign or exaltation",
            "- Birth during auspicious Tithi/Nakshatra"
        ])
        
        return DagdhaNatalAnalysis(
            chart_id=chart_id,
            birth_datetime=birth_datetime.isoformat(),
            birth_weekday=weekday,
            ascendant_sign=asc_sign,
            is_dagdha_birth=is_dagdha,
            dagdha_details=dagdha_analysis,
            life_impact=life_impact,
            challenges=challenges,
            remedies=remedies,
            nullification_factors=nullification_factors
        )
    
    def find_best_dates(
        self,
        start_date: date,
        end_date: date,
        latitude: float,
        longitude: float,
        activity_type: str = "general",
        preferred_time: str = "10:00"
    ) -> List[Dict]:
        """
        Find best dates without Dagdha Lagna in given date range.
        
        Args:
            start_date: Start of search range
            end_date: End of search range
            latitude: Location latitude
            longitude: Location longitude
            activity_type: Type of activity (affects scoring)
            preferred_time: Preferred time of day (HH:MM format)
            
        Returns:
            List of best dates with quality scores
        """
        from datetime import timedelta
        from src.core.planets import PlanetCalculator
        
        best_dates = []
        planet_calc = PlanetCalculator()
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        
        # Parse preferred time
        try:
            hour, minute = map(int, preferred_time.split(':'))
        except:
            hour, minute = 10, 0
        
        current_date = start_date
        while current_date <= end_date:
            check_datetime = datetime.combine(current_date, datetime.min.time())
            check_datetime = check_datetime.replace(hour=hour, minute=minute)
            
            # Calculate ascendant and Moon
            year, month, day = current_date.year, current_date.month, current_date.day
            time_decimal = hour + minute / 60.0
            
            jd = swe.julday(year, month, day, time_decimal)
            houses = swe.houses_ex(jd, latitude, longitude, b'W', swe.FLG_SIDEREAL)
            asc_degree = houses[1][0]
            
            moon_data = planet_calc.calculate_planet_position('Moon', jd)
            moon_degree = moon_data['longitude']
            
            # Analyze Dagdha
            analysis = self.analyze_dagdha_with_moon(
                check_datetime, asc_degree, moon_degree,
                latitude, longitude
            )
            
            # Calculate quality score
            if analysis.final_verdict == DagdhaVerdict.SAFE:
                quality_score = 100
                quality_text = "Excellent"
            elif analysis.final_verdict == DagdhaVerdict.SAFE_WITH_CANCELLATION:
                quality_score = 75
                quality_text = "Good (Dagdha cancelled)"
            else:
                quality_score = 20
                quality_text = "Poor (Dagdha present)"
            
            best_dates.append({
                'date': current_date.isoformat(),
                'weekday': self.WEEKDAYS[current_date.weekday()],
                'ascendant_sign': analysis.ascendant_sign,
                'is_dagdha': analysis.is_dagdha_combination,
                'has_cancellation': analysis.cancellation_present,
                'verdict': analysis.final_verdict.value,
                'quality_score': quality_score,
                'quality_text': quality_text,
                'recommended_time': preferred_time,
                'recommendation': analysis.recommendation
            })
            
            current_date += timedelta(days=1)
        
        # Sort by quality score (descending)
        best_dates.sort(key=lambda x: x['quality_score'], reverse=True)
        
        return best_dates
