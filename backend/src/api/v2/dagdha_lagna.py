"""
Dagdha Lagna API Endpoints

REST API for Dagdha Lagna (Burnt Ascendant) muhurta analysis.
"""

from fastapi import APIRouter, HTTPException, Query
from datetime import datetime
from typing import Optional

from src.models.dagdha_lagna import (
    DagdhaLagnaMuhurta, DagdhaLagnaMuhurtaNew, DagdhaNatalAnalysis
)
from src.services.dagdha_lagna_service import DagdhaLagnaService


router = APIRouter(prefix="/dagdha-lagna", tags=["Dagdha Lagna"])


@router.post("/check", response_model=DagdhaLagnaMuhurta)
async def check_dagdha_lagna(
    datetime_str: str = Query(..., description="ISO format datetime"),
    ascendant_degree: float = Query(..., ge=0, lt=360, description="Ascendant degree"),
    latitude: float = Query(..., ge=-90, le=90, description="Latitude"),
    longitude: float = Query(..., ge=-180, le=180, description="Longitude"),
    location_name: str = Query("Unknown", description="Location name"),
    activity_type: Optional[str] = Query(None, description="Specific activity to check")
):
    """
    Check for Dagdha Lagna at a specific time and location.
    
    **What is Dagdha Lagna?**
    Dagdha means "burnt" - specific ascendants on specific weekdays are
    considered inauspicious for starting new ventures in Vedic muhurta.
    
    **Dagdha Combinations (Classical Muhurta Chintamani):**
    - Sunday: Libra
    - Monday: Scorpio
    - Tuesday: Leo (CORRECTED)
    - Wednesday: Sagittarius (CORRECTED)
    - Thursday: Capricorn (CORRECTED)
    - Friday: Virgo (CORRECTED)
    - Saturday: Pisces (CORRECTED)
    
    **Mnemonic: "Li-Sc-Le-Sa-Cap-Vi-Pi"**
    
    **Usage:**
    - Muhurta selection (electional astrology)
    - Avoiding inauspicious times
    - Planning important events
    
    **What to avoid during Dagdha:**
    - Marriage ceremonies
    - Business launches
    - Important purchases
    - Starting education
    - Long journeys
    
    **What can be done during Dagdha:**
    - Demolition work
    - Debt repayment
    - Medical treatment
    - Breaking old patterns
    
    Returns complete analysis with activity suitability and recommendations.
    """
    try:
        # Parse datetime
        dt = datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
        
        # Initialize service
        service = DagdhaLagnaService()
        
        # Analyze
        result = service.analyze_muhurta(
            datetime_obj=dt,
            ascendant_degree=ascendant_degree,
            latitude=latitude,
            longitude=longitude,
            location_name=location_name,
            activity_type=activity_type
        )
        
        return result
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid input: {str(e)}")
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Dagdha Lagna check error: {str(e)}"
        )


@router.get("/reference")
async def get_dagdha_reference():
    """
    Get complete Dagdha Lagna reference information.
    
    Returns the traditional table of Dagdha combinations,
    usage guidelines, and exceptions.
    """
    service = DagdhaLagnaService()
    return service.get_reference_table()


@router.get("/find-favorable")
async def find_favorable_time(
    datetime_str: str = Query(..., description="Starting datetime to search from"),
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    hours_to_search: int = Query(24, ge=1, le=168, description="Hours to search (1-168)")
):
    """
    Find next favorable time without Dagdha Lagna.
    
    Provides suggestions for when to schedule activities
    to avoid Dagdha affliction.
    
    Note: Full implementation would calculate ascendant
    for each hour. This version provides general guidance.
    """
    try:
        dt = datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
        
        service = DagdhaLagnaService()
        result = service.find_next_favorable_time(
            start_datetime=dt,
            latitude=latitude,
            longitude=longitude,
            hours_to_search=hours_to_search
        )
        
        return result
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/check-muhurta", response_model=DagdhaLagnaMuhurtaNew)
async def check_dagdha_muhurta(
    datetime_str: str = Query(..., description="ISO format datetime"),
    latitude: float = Query(..., ge=-90, le=90, description="Latitude"),
    longitude: float = Query(..., ge=-180, le=180, description="Longitude"),
    location_name: str = Query("Unknown", description="Location name"),
    include_alternatives: bool = Query(True, description="Find safe alternative timings")
):
    """
    Check if proposed muhurta (timing) has Dagdha Lagna with Moon cancellation.
    
    **What is Dagdha Lagna?**
    Certain weekday + ascendant combinations considered "burned" (inauspicious)
    in Vedic electional astrology.
    
    **When to avoid:**
    - Weddings and engagements
    - Starting new business
    - Property transactions
    - Beginning journeys
    - Important ceremonies
    
    **Dagdha Yoga Bhanga (Cancellation):**
    When Moon is in same sign as ascendant, Dagdha is cancelled.
    
    **Parameters:**
    - datetime_str: Proposed timing (ISO format)
    - latitude, longitude: Location coordinates
    - location_name: Place name
    - include_alternatives: Find safe times on same day
    
    **Returns:**
    - Dagdha analysis with Moon cancellation check
    - Safe/Unsafe verdict
    - Alternative timings if unsafe
    """
    try:
        dt = datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
        
        service = DagdhaLagnaService()
        result = service.check_muhurta_comprehensive(
            datetime_obj=dt,
            latitude=latitude,
            longitude=longitude,
            location_name=location_name,
            include_alternatives=include_alternatives
        )
        
        return result
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid input: {str(e)}")
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Dagdha Lagna check error: {str(e)}"
        )


@router.get("/today-status")
async def get_today_dagdha_status(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180)
):
    """
    Get Dagdha Lagna status for today.
    
    Quick check of which signs are Dagdha today and safe time windows.
    """
    from datetime import date
    
    service = DagdhaLagnaService()
    today = date.today()
    weekday = today.weekday()
    
    weekday_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 
                     'Friday', 'Saturday', 'Sunday']
    
    dagdha_signs_map = {
        0: 'Scorpio', 1: 'Sagittarius', 2: 'Capricorn',
        3: 'Aquarius', 4: 'Pisces', 5: 'Aries', 6: 'Libra'
    }
    
    dagdha_sign = dagdha_signs_map[weekday]
    safe_signs = [s for s in service.SIGNS if s != dagdha_sign]
    
    return {
        "date": today.isoformat(),
        "weekday": weekday_names[weekday],
        "dagdha_sign_today": dagdha_sign,
        "safe_signs": safe_signs,
        "recommendation": f"Avoid {dagdha_sign} ascendant today",
        "note": "Choose time when one of the safe signs is rising for auspicious activities"
    }


@router.post("/natal-analysis", response_model=DagdhaNatalAnalysis)
async def analyze_natal_dagdha(
    chart_id: str = Query(..., description="Chart ID"),
    birth_datetime: str = Query(..., description="ISO format birth datetime"),
    latitude: float = Query(..., ge=-90, le=90, description="Birth latitude"),
    longitude: float = Query(..., ge=-180, le=180, description="Birth longitude"),
    location_name: str = Query("Unknown", description="Birth location name")
):
    """
    Analyze Dagdha Lagna in a natal/birth chart.
    
    **Purpose:**
    Determines if a person was born during Dagdha Lagna and provides:
    - Life impact interpretation
    - Challenges that may arise
    - Remedial measures
    - Nullification factors
    
    **Birth during Dagdha Lagna:**
    - Not a curse, but a karmic pattern requiring awareness
    - May cause delays or obstacles in new beginnings
    - Requires careful muhurta selection for major life events
    - Can be mitigated through remedies and timing awareness
    
    **Dagdha Yoga Bhanga (Cancellation):**
    When Moon is in the same sign as ascendant at birth,
    Dagdha effects are cancelled or significantly reduced.
    
    **Important Notes:**
    - This is ONE factor among many in a birth chart
    - Other planetary positions may mitigate effects
    - Strong chart can overcome Dagdha affliction
    - Consult full chart for complete assessment
    
    Returns detailed analysis with life impact, challenges, and remedies.
    """
    try:
        from src.core.planets import PlanetCalculator
        import swisseph as swe
        
        # Parse datetime
        dt = datetime.fromisoformat(birth_datetime.replace('Z', '+00:00'))
        
        # Calculate ascendant and Moon at birth
        year, month, day = dt.year, dt.month, dt.day
        hour = dt.hour + dt.minute / 60.0 + dt.second / 3600.0
        
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        jd = swe.julday(year, month, day, hour)
        
        houses = swe.houses_ex(jd, latitude, longitude, b'W', swe.FLG_SIDEREAL)
        ascendant_degree = houses[1][0]
        
        planet_calc = PlanetCalculator()
        moon_data = planet_calc.calculate_planet_position('Moon', jd)
        moon_degree = moon_data['longitude']
        
        # Perform natal analysis
        service = DagdhaLagnaService()
        result = service.analyze_natal_dagdha(
            chart_id=chart_id,
            birth_datetime=dt,
            ascendant_degree=ascendant_degree,
            moon_degree=moon_degree,
            latitude=latitude,
            longitude=longitude
        )
        
        return result
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid input: {str(e)}")
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Natal Dagdha analysis error: {str(e)}"
        )


@router.get("/best-dates")
async def find_best_dates(
    start_date: str = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: str = Query(..., description="End date (YYYY-MM-DD)"),
    latitude: float = Query(..., ge=-90, le=90, description="Latitude"),
    longitude: float = Query(..., ge=-180, le=180, description="Longitude"),
    activity_type: str = Query("general", description="Activity type (marriage, business, etc)"),
    preferred_time: str = Query("10:00", description="Preferred time (HH:MM)"),
    top_n: int = Query(10, ge=1, le=100, description="Number of top dates to return")
):
    """
    Find best dates without Dagdha Lagna in a given date range.
    
    **Purpose:**
    Searches through a date range to find the most auspicious dates
    (free from Dagdha Lagna) for important activities.
    
    **Use Cases:**
    - Planning wedding dates
    - Selecting business launch dates
    - Finding property purchase dates
    - Scheduling important ceremonies
    - Planning journey start dates
    
    **Quality Scoring:**
    - Excellent (100): No Dagdha, fully auspicious
    - Good (75): Dagdha cancelled by Moon, acceptable
    - Poor (20): Dagdha present, avoid if possible
    
    **Parameters:**
    - start_date, end_date: Date range to search
    - latitude, longitude: Location coordinates
    - activity_type: Type of activity (for reference)
    - preferred_time: Preferred time of day to check
    - top_n: How many best dates to return
    
    **Returns:**
    List of dates ranked by quality score with recommendations.
    
    **Note:**
    This checks only Dagdha Lagna. For complete muhurta,
    also consider Tithi, Nakshatra, Yoga, and planetary positions.
    """
    try:
        from datetime import date
        
        # Parse dates
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)
        
        # Validate date range
        if start > end:
            raise ValueError("start_date must be before or equal to end_date")
        
        days_diff = (end - start).days
        if days_diff > 365:
            raise ValueError("Date range cannot exceed 365 days")
        
        # Find best dates
        service = DagdhaLagnaService()
        all_dates = service.find_best_dates(
            start_date=start,
            end_date=end,
            latitude=latitude,
            longitude=longitude,
            activity_type=activity_type,
            preferred_time=preferred_time
        )
        
        # Return top N dates
        top_dates = all_dates[:top_n]
        
        return {
            "search_parameters": {
                "start_date": start_date,
                "end_date": end_date,
                "days_searched": days_diff + 1,
                "activity_type": activity_type,
                "preferred_time": preferred_time
            },
            "summary": {
                "total_dates_analyzed": len(all_dates),
                "excellent_dates": len([d for d in all_dates if d['quality_score'] == 100]),
                "good_dates": len([d for d in all_dates if d['quality_score'] == 75]),
                "poor_dates": len([d for d in all_dates if d['quality_score'] == 20])
            },
            "best_dates": top_dates,
            "methodology": "Dagdha Lagna check based on Muhurta Chintamani",
            "note": "For complete muhurta, also verify Tithi, Nakshatra, and planetary positions"
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Best dates search error: {str(e)}"
        )
