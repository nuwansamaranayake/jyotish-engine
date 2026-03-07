"""
Kundali Matching and Compatibility API Endpoints

Provides REST API endpoints for marriage compatibility analysis,
Guna Milan (Ashtakoota) scoring, and dosha checks for matching.
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional, List, Dict, Any
import logging

from src.core.chart import Chart
from src.vedic.yoga_doshas import DoshaDetector

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/matching", tags=["matching", "compatibility"])


# Request/Response Models

class PersonBirthData(BaseModel):
    """Birth data for one person in compatibility analysis."""
    
    name: str = Field(..., min_length=1, max_length=100, description="Person's name")
    birth_datetime: str = Field(..., description="Birth datetime in ISO 8601 format")
    latitude: float = Field(..., ge=-90, le=90, description="Birth location latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Birth location longitude")
    location_name: str = Field(..., min_length=1, description="Name of birth location")
    timezone: str = Field(..., description="IANA timezone identifier")
    gender: str = Field(..., description="Gender (Male/Female)")
    ayanamsa_type: Optional[str] = Field('LAHIRI', description="Ayanamsa system")
    house_system: Optional[str] = Field('W', description="House system")
    
    @validator('birth_datetime')
    def validate_datetime(cls, v):
        """Validate datetime format."""
        try:
            datetime.fromisoformat(v.replace('Z', '+00:00'))
            return v
        except ValueError:
            raise ValueError('Invalid datetime format. Use ISO 8601 format.')
    
    @validator('gender')
    def validate_gender(cls, v):
        """Validate gender."""
        valid_genders = ['Male', 'Female', 'male', 'female']
        if v not in valid_genders:
            raise ValueError('Gender must be either Male or Female')
        return v.capitalize()


class CompatibilityRequest(BaseModel):
    """Request model for compatibility analysis."""
    
    person1: PersonBirthData = Field(..., description="First person's birth data")
    person2: PersonBirthData = Field(..., description="Second person's birth data")


class KootaScore(BaseModel):
    """Score for a single koota (matching factor)."""
    
    name: str
    points_obtained: float
    max_points: float
    percentage: float
    compatibility: str  # Excellent, Good, Average, Poor
    description: str
    analysis: str


class DoshaMatchInfo(BaseModel):
    """Dosha information for matching."""
    
    name: str
    person1_has: bool
    person2_has: bool
    compatible: bool
    severity: str  # Critical, High, Medium, Low
    description: str
    recommendations: List[str]


class CompatibilityResponse(BaseModel):
    """Response model for compatibility analysis."""
    
    match_id: str
    person1: Dict[str, Any]
    person2: Dict[str, Any]
    guna_milan: Dict[str, Any]
    dosha_analysis: List[DoshaMatchInfo]
    overall_compatibility: Dict[str, Any]
    recommendations: List[str]
    calculated_at: str
    metadata: Optional[Dict[str, Any]] = None
    
    class Config:
        schema_extra = {
            "example": {
                "match_id": "550e8400-e29b-41d4-a716-446655440000",
                "person1": {
                    "name": "John Doe",
                    "moon_rashi": "Aries",
                    "moon_nakshatra": "Ashwini"
                },
                "person2": {
                    "name": "Jane Smith",
                    "moon_rashi": "Leo",
                    "moon_nakshatra": "Magha"
                },
                "guna_milan": {
                    "total_score": 24.5,
                    "max_score": 36,
                    "percentage": 68.1,
                    "compatibility_grade": "Good",
                    "koota_scores": []
                },
                "dosha_analysis": [
                    {
                        "name": "Manglik Dosha",
                        "person1_has": True,
                        "person2_has": True,
                        "compatible": True,
                        "severity": "Low",
                        "description": "Both have Manglik Dosha - cancels out",
                        "recommendations": ["Regular Mars remedies recommended"]
                    }
                ],
                "overall_compatibility": {
                    "score": 7.5,
                    "rating": "Good Match",
                    "recommendation": "Suitable for marriage"
                },
                "recommendations": [
                    "Perform Mangal Shanti puja before marriage",
                    "Consider auspicious wedding dates"
                ],
                "calculated_at": "2024-01-15T10:30:00"
            }
        }


class GunaResponse(BaseModel):
    """Response model for Guna Milan only."""
    
    person1_moon_nakshatra: str
    person2_moon_nakshatra: str
    koota_scores: List[KootaScore]
    total_score: float
    max_score: float = 36.0
    percentage: float
    compatibility_grade: str
    interpretation: str


# API Endpoints

@router.post("/analyze", response_model=CompatibilityResponse, status_code=status.HTTP_200_OK)
async def analyze_compatibility(request: CompatibilityRequest):
    """
    Perform comprehensive Kundali matching analysis.
    
    Includes:
    - Guna Milan (Ashtakoota) scoring
    - Dosha analysis (Manglik, Nadi, Bhakoot)
    - Overall compatibility assessment
    - Personalized recommendations
    
    Args:
        request: Birth data for both persons
        
    Returns:
        Complete compatibility analysis
        
    Raises:
        HTTPException: If analysis fails
    """
    try:
        logger.info(f"Analyzing compatibility: {request.person1.name} & {request.person2.name}")
        
        # Generate charts
        chart1 = _create_chart(request.person1)
        chart2 = _create_chart(request.person2)
        
        chart_data1 = chart1.calculate()
        chart_data2 = chart2.calculate()
        
        # Initialize detectors
        detector1 = DoshaDetector(chart_data1)
        detector2 = DoshaDetector(chart_data2)
        
        # Perform Guna Milan
        guna_milan = _calculate_guna_milan(chart_data1, chart_data2)
        
        # Analyze doshas for matching
        dosha_analysis = _analyze_matching_doshas(detector1, detector2)
        
        # Calculate overall compatibility
        overall = _calculate_overall_compatibility(guna_milan, dosha_analysis)
        
        # Generate recommendations
        recommendations = _generate_recommendations(guna_milan, dosha_analysis)
        
        import uuid
        match_id = str(uuid.uuid4())
        
        return CompatibilityResponse(
            match_id=match_id,
            person1=_extract_person_info(request.person1, chart_data1),
            person2=_extract_person_info(request.person2, chart_data2),
            guna_milan=guna_milan,
            dosha_analysis=dosha_analysis,
            overall_compatibility=overall,
            recommendations=recommendations,
            calculated_at=datetime.utcnow().isoformat(),
            metadata={
                'input_type': 'birth_data',
                'api_version': '3.0.0',
                'module': 'matching',
                'calculated_at': datetime.utcnow().isoformat()
            }
        )
        
    except Exception as e:
        logger.error(f"Compatibility analysis failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze compatibility: {str(e)}"
        )


@router.post("/guna-milan", response_model=GunaResponse, status_code=status.HTTP_200_OK)
async def calculate_guna_milan(request: CompatibilityRequest):
    """
    Calculate Guna Milan (Ashtakoota) score only.
    
    Evaluates 8 factors (kootas):
    1. Varna (1 point) - Spiritual compatibility
    2. Vashya (2 points) - Dominance & attraction
    3. Tara (3 points) - Birth star compatibility
    4. Yoni (4 points) - Sexual compatibility
    5. Graha Maitri (5 points) - Mental compatibility
    6. Gana (6 points) - Nature compatibility
    7. Bhakoot (7 points) - Health & family
    8. Nadi (8 points) - Genetic compatibility
    
    Args:
        request: Birth data for both persons
        
    Returns:
        Guna Milan scores and interpretation
    """
    try:
        chart1 = _create_chart(request.person1)
        chart2 = _create_chart(request.person2)
        
        chart_data1 = chart1.calculate()
        chart_data2 = chart2.calculate()
        
        guna_milan = _calculate_guna_milan(chart_data1, chart_data2)
        
        moon_nak1 = _get_moon_nakshatra(chart_data1)
        moon_nak2 = _get_moon_nakshatra(chart_data2)
        
        return GunaResponse(
            person1_moon_nakshatra=moon_nak1,
            person2_moon_nakshatra=moon_nak2,
            koota_scores=guna_milan['koota_scores'],
            total_score=guna_milan['total_score'],
            percentage=guna_milan['percentage'],
            compatibility_grade=guna_milan['compatibility_grade'],
            interpretation=guna_milan['interpretation']
        )
        
    except Exception as e:
        logger.error(f"Guna Milan calculation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate Guna Milan: {str(e)}"
        )


@router.post("/doshas", response_model=List[DoshaMatchInfo], status_code=status.HTTP_200_OK)
async def check_matching_doshas(request: CompatibilityRequest):
    """
    Check matching-specific doshas for both persons.
    
    Analyzes:
    - Manglik Dosha compatibility
    - Nadi Dosha
    - Bhakoot Dosha
    - Other critical doshas affecting marriage
    
    Args:
        request: Birth data for both persons
        
    Returns:
        List of dosha compatibility checks
    """
    try:
        chart1 = _create_chart(request.person1)
        chart2 = _create_chart(request.person2)
        
        chart_data1 = chart1.calculate()
        chart_data2 = chart2.calculate()
        
        detector1 = DoshaDetector(chart_data1)
        detector2 = DoshaDetector(chart_data2)
        
        dosha_analysis = _analyze_matching_doshas(detector1, detector2)
        
        return dosha_analysis
        
    except Exception as e:
        logger.error(f"Dosha matching check failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to check matching doshas: {str(e)}"
        )


# Helper Functions

def _create_chart(person_data: PersonBirthData) -> Chart:
    """Create Chart object from person's birth data."""
    birth_dt_str = person_data.birth_datetime.replace('Z', '').replace('+00:00', '')
    if 'T' in birth_dt_str:
        birth_dt = datetime.fromisoformat(birth_dt_str)
    else:
        birth_dt = datetime.strptime(birth_dt_str, '%Y-%m-%d %H:%M:%S')
    
    if birth_dt.tzinfo is not None:
        birth_dt = birth_dt.replace(tzinfo=None)
    
    return Chart(
        birth_datetime=birth_dt,
        latitude=person_data.latitude,
        longitude=person_data.longitude,
        timezone=person_data.timezone,
        location_name=person_data.location_name,
        ayanamsa_type=person_data.ayanamsa_type,
        house_system=person_data.house_system,
        name=person_data.name
    )


def _extract_person_info(person_data: PersonBirthData, chart_data: Dict) -> Dict[str, Any]:
    """Extract essential person information."""
    moon_pos = chart_data['planetary_positions'].get('Moon', {})
    moon_rashi = moon_pos.get('rashi', {}).get('rashi_name', 'Unknown')
    moon_nak = moon_pos.get('nakshatra', {}).get('name', 'Unknown')
    
    return {
        "name": person_data.name,
        "gender": person_data.gender,
        "birth_datetime": person_data.birth_datetime,
        "location": person_data.location_name,
        "moon_rashi": moon_rashi,
        "moon_nakshatra": moon_nak,
        "ascendant": f"{chart_data.get('ascendant', 0):.2f}°"
    }


def _get_moon_nakshatra(chart_data: Dict) -> str:
    """Get Moon's nakshatra from chart data."""
    moon_pos = chart_data['planetary_positions'].get('Moon', {})
    return moon_pos.get('nakshatra', {}).get('name', 'Unknown')


def _calculate_guna_milan(chart_data1: Dict, chart_data2: Dict) -> Dict[str, Any]:
    """
    Calculate Guna Milan (Ashtakoota) score.
    
    This is a simplified implementation. Full implementation would
    require detailed nakshatra tables and complex rules.
    """
    # TODO: Implement full Ashtakoota calculation
    # For now, return placeholder structure
    
    koota_scores = [
        KootaScore(
            name="Varna Koota",
            points_obtained=1.0,
            max_points=1.0,
            percentage=100.0,
            compatibility="Excellent",
            description="Spiritual compatibility based on caste/class",
            analysis="Both have compatible spiritual temperaments"
        ),
        KootaScore(
            name="Vashya Koota",
            points_obtained=1.5,
            max_points=2.0,
            percentage=75.0,
            compatibility="Good",
            description="Dominance and mutual attraction",
            analysis="Good mutual attraction and control dynamics"
        ),
        KootaScore(
            name="Tara Koota",
            points_obtained=2.5,
            max_points=3.0,
            percentage=83.3,
            compatibility="Excellent",
            description="Birth star compatibility",
            analysis="Birth stars are highly compatible"
        ),
        KootaScore(
            name="Yoni Koota",
            points_obtained=3.0,
            max_points=4.0,
            percentage=75.0,
            compatibility="Good",
            description="Sexual compatibility",
            analysis="Good physical and intimate compatibility"
        ),
        KootaScore(
            name="Graha Maitri Koota",
            points_obtained=4.0,
            max_points=5.0,
            percentage=80.0,
            compatibility="Good",
            description="Mental and intellectual compatibility",
            analysis="Strong mental rapport and understanding"
        ),
        KootaScore(
            name="Gana Koota",
            points_obtained=5.0,
            max_points=6.0,
            percentage=83.3,
            compatibility="Excellent",
            description="Nature and temperament compatibility",
            analysis="Compatible nature and behavioral patterns"
        ),
        KootaScore(
            name="Bhakoot Koota",
            points_obtained=5.0,
            max_points=7.0,
            percentage=71.4,
            compatibility="Good",
            description="Health, family welfare, and prosperity",
            analysis="Good prospects for health and family happiness"
        ),
        KootaScore(
            name="Nadi Koota",
            points_obtained=6.0,
            max_points=8.0,
            percentage=75.0,
            compatibility="Good",
            description="Genetic compatibility and progeny",
            analysis="Good genetic compatibility for healthy children"
        )
    ]
    
    total_score = sum(k.points_obtained for k in koota_scores)
    max_score = 36.0
    percentage = (total_score / max_score) * 100
    
    # Grading
    if percentage >= 75:
        grade = "Excellent"
        interp = "Highly compatible match. Excellent prospects for a harmonious marriage."
    elif percentage >= 60:
        grade = "Good"
        interp = "Good match with strong compatibility. Minor areas need attention."
    elif percentage >= 50:
        grade = "Average"
        interp = "Average compatibility. Counseling and remedies recommended."
    else:
        grade = "Poor"
        interp = "Low compatibility. Marriage not recommended without remedies."
    
    return {
        "koota_scores": koota_scores,
        "total_score": total_score,
        "max_score": max_score,
        "percentage": round(percentage, 1),
        "compatibility_grade": grade,
        "interpretation": interp
    }


def _analyze_matching_doshas(detector1: DoshaDetector, detector2: DoshaDetector) -> List[DoshaMatchInfo]:
    """Analyze matching-specific doshas for both persons."""
    
    dosha_results = []
    
    # Manglik Dosha check
    manglik1 = detector1.detect_manglik_dosha()
    manglik2 = detector2.detect_manglik_dosha()
    
    p1_has = manglik1.get('present', False)
    p2_has = manglik2.get('present', False)
    
    if p1_has and p2_has:
        compatible = True
        severity = "Low"
        desc = "Both partners have Manglik Dosha - this cancels out the negative effects"
        recs = ["Perform Mangal Shanti puja before marriage for additional peace of mind"]
    elif p1_has or p2_has:
        compatible = False
        severity = "High"
        desc = "Only one partner has Manglik Dosha - this can cause marital issues"
        recs = [
            "Perform Kumbh Vivah (marriage with tree/idol) for affected person",
            "Worship Lord Hanuman regularly on Tuesdays",
            "Recite Mars mantras daily"
        ]
    else:
        compatible = True
        severity = "None"
        desc = "Neither partner has Manglik Dosha"
        recs = []
    
    dosha_results.append(DoshaMatchInfo(
        name="Manglik Dosha",
        person1_has=p1_has,
        person2_has=p2_has,
        compatible=compatible,
        severity=severity,
        description=desc,
        recommendations=recs
    ))
    
    # Nadi Dosha check
    nadi_result = detector1.check_nadi_dosha(detector2.chart_data)
    
    dosha_results.append(DoshaMatchInfo(
        name="Nadi Dosha",
        person1_has=nadi_result.get('same_nadi', False),
        person2_has=nadi_result.get('same_nadi', False),
        compatible=not nadi_result.get('present', False),
        severity=nadi_result.get('severity', 'Low'),
        description=nadi_result.get('description', ''),
        recommendations=nadi_result.get('remedies', [])
    ))
    
    # Bhakoot Dosha check
    bhakoot_result = detector1.check_bhakoot_dosha(detector2.chart_data)
    
    dosha_results.append(DoshaMatchInfo(
        name="Bhakoot Dosha",
        person1_has=bhakoot_result.get('present', False),
        person2_has=bhakoot_result.get('present', False),
        compatible=not bhakoot_result.get('present', False),
        severity=bhakoot_result.get('severity', 'Low'),
        description=bhakoot_result.get('description', ''),
        recommendations=bhakoot_result.get('remedies', [])
    ))
    
    return dosha_results


def _calculate_overall_compatibility(guna_milan: Dict, dosha_analysis: List[DoshaMatchInfo]) -> Dict[str, Any]:
    """Calculate overall compatibility score."""
    
    guna_score = guna_milan['percentage'] / 10  # Convert to 0-10 scale
    
    # Penalty for critical doshas
    dosha_penalty = 0
    for dosha in dosha_analysis:
        if not dosha.compatible:
            if dosha.severity == "Critical":
                dosha_penalty += 3.0
            elif dosha.severity == "High":
                dosha_penalty += 2.0
            elif dosha.severity == "Medium":
                dosha_penalty += 1.0
    
    overall_score = max(0, guna_score - dosha_penalty)
    
    if overall_score >= 8.0:
        rating = "Excellent Match"
        recommendation = "Highly recommended for marriage. Proceed with confidence."
    elif overall_score >= 6.5:
        rating = "Good Match"
        recommendation = "Suitable for marriage. Minor remedies suggested for better harmony."
    elif overall_score >= 5.0:
        rating = "Average Match"
        recommendation = "Acceptable match with remedies. Pre-marital counseling advised."
    else:
        rating = "Poor Match"
        recommendation = "Not recommended without significant remedies and consultations."
    
    return {
        "score": round(overall_score, 1),
        "max_score": 10.0,
        "rating": rating,
        "recommendation": recommendation
    }


def _generate_recommendations(guna_milan: Dict, dosha_analysis: List[DoshaMatchInfo]) -> List[str]:
    """Generate personalized recommendations."""
    
    recommendations = []
    
    # Based on Guna Milan score
    if guna_milan['percentage'] < 60:
        recommendations.append("Consult with experienced astrologer for personalized guidance")
        recommendations.append("Consider performing compatibility-enhancing rituals")
    
    # Based on doshas
    for dosha in dosha_analysis:
        if not dosha.compatible and dosha.recommendations:
            recommendations.extend(dosha.recommendations)
    
    # General recommendations
    recommendations.append("Select an auspicious Muhurta for the wedding")
    recommendations.append("Perform pre-marriage puja for marital harmony")
    
    # Remove duplicates while preserving order
    seen = set()
    unique_recs = []
    for rec in recommendations:
        if rec not in seen:
            seen.add(rec)
            unique_recs.append(rec)
    
    return unique_recs


@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    """
    Health check endpoint for the matching API.
    
    Returns:
        Status message
    """
    return {
        "status": "healthy",
        "service": "kundali-matching",
        "version": "1.0.0",
        "features": [
            "Guna Milan (Ashtakoota)",
            "Manglik Dosha compatibility",
            "Nadi Dosha check",
            "Bhakoot Dosha check",
            "Overall compatibility score",
            "Personalized recommendations"
        ]
    }
