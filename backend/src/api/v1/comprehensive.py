"""
Comprehensive Chart API endpoints for Vedic Astrology.
Provides complete AI-ready JSON output with all calculations.
"""

import logging

from fastapi import APIRouter, HTTPException, Response, Depends
from fastapi.responses import JSONResponse, FileResponse
from typing import Optional, List
from datetime import datetime
import json
from pathlib import Path
import tempfile
import os

from src.models.comprehensive_chart import ComprehensiveChart

logger = logging.getLogger(__name__)
from src.services.comprehensive_chart_service import ComprehensiveChartService
from src.auth.api_keys import get_api_key
from src.adapters.adapter_factory import AdapterFactory
from pydantic import BaseModel, Field

# BirthData model for comprehensive API
class BirthData(BaseModel):
    name: str = Field(..., description="Full name of the person")
    birth_datetime: datetime = Field(..., description="Birth datetime")
    latitude: float = Field(..., ge=-90, le=90, description="Latitude in decimal degrees")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude in decimal degrees")
    location_name: str = Field(..., description="Birth location name")
    timezone: str = Field(..., description="IANA timezone identifier")
    ayanamsa_type: Optional[str] = Field(default="lahiri", description="Ayanamsa system")
    include_dasha_systems: Optional[List[str]] = Field(
        default=["vimshottari", "yogini", "chara", "kaal_chakra"],
        description="List of dasha systems to include: vimshottari, yogini, chara, kaal_chakra. Default is all four systems for comprehensive analysis."
    )
    include_charts: Optional[List[str]] = Field(
        default=None,
        description="List of divisional charts to include: D1, D3, D6, D7, D9, D10, D12, D16, D20, D24, D27, D60. Default is None (includes all 12 verified charts). Example: ['D1', 'D9', 'D10'] for selective charts."
    )
    include_kp: Optional[bool] = Field(
        default=True,
        description="Include Krishnamurti Paddhati (KP) astrology for precision event timing. KP provides month/week-level timing accuracy through sub-lord theory and Placidus houses."
    )
    include_nadi: Optional[bool] = Field(
        default=True,
        description="Include Nadi astrology for karmic pattern analysis. Nadi provides soul-level insights from ancient palm leaf manuscripts with 150-fold divisions."
    )
    include_varshaphal: Optional[bool] = Field(
        default=False,
        description="Include Varshaphal (Annual Chart) analysis with Muntha, Varshesh, Tajika aspects, and yearly predictions. Requires varshaphal_year to be specified."
    )
    varshaphal_year: Optional[int] = Field(
        default=None,
        description="Year for Varshaphal (annual chart) calculation. If not specified, current year is used when include_varshaphal=True."
    )
    include_brigu_utilities: Optional[bool] = Field(
        default=True,
        description="Include Brigu system utilities: precise age calculation with BCP cycles and planet relationship chains for AI storytelling."
    )

router = APIRouter(prefix="/comprehensive", tags=["Comprehensive Charts"])

def get_comprehensive_service() -> ComprehensiveChartService:
    """Dependency injection for comprehensive chart service."""
    # Use default initialization (all calculators are optional and have defaults)
    return ComprehensiveChartService()

@router.post("/generate")
async def generate_comprehensive_chart(
    birth_data: BirthData,
    service: ComprehensiveChartService = Depends(get_comprehensive_service),
    key_info: dict = Depends(get_api_key)
):
    """
    Generate comprehensive AI-ready chart with all calculations.
    
    Returns complete JSON including:
    - All divisional charts (D1, D3, D6, D7, D9, D10, D12, D16, D20, D24, D27, D60)
    - Panchanga (daily almanac with Tithi, Nakshatra, Yoga, Karana, Vara)
    - Shadbala (planetary strengths with detailed breakdown)
    - Ashtakavarga (house scores and planetary contributions)
    - Dashas (multiple systems: Vimshottari, Yogini, Chara - configurable)
    - Yogas (comprehensive detection of Raj, Dhana, Mahapurusha yogas)
    - Transits (current and future aspects with interpretations)
    - Event triggers (predicted windows based on dasha+transit correlation)
    - KP Astrology (optional - precision timing with sub-lord theory)
    - Nadi Astrology (optional - karmic patterns with 150-fold divisions)
    - AI guidance (interpretation rules for AI systems)
    
    Parameters:
    - include_dasha_systems: List of dasha systems to calculate.
      Options: "vimshottari" (default), "yogini", "chara"
      Example: ["vimshottari", "yogini"] for both systems
    - include_charts: List of divisional charts to include.
      Options: D1, D3, D6, D7, D9, D10, D12, D16, D20, D24, D27, D60
      Default: None (includes all 12 verified charts)
      Example: ["D1", "D9", "D10"] for selective charts (birth, marriage, career)
    - include_kp: Include Krishnamurti Paddhati (KP) for precision timing.
      Default: True
      KP provides month/week-level event timing through sub-lord theory
      and Placidus houses. Combine with Vedic dashas for 85%+ accuracy.
    
    Perfect for:
    - AI-powered predictions and analysis
    - Complete chart storage and archival
    - Advanced astrological research
    - Integration with AI systems like Claude, GPT, etc.
    """
    # Advisory timezone cross-check (non-blocking)
    try:
        from src.core.timezone_resolver import timezone_cross_check
        cross_check = timezone_cross_check(
            latitude=birth_data.latitude,
            longitude=birth_data.longitude,
            claimed_timezone=birth_data.timezone,
        )
        if not cross_check.match:
            logger.warning(
                f"Chart generation with timezone mismatch: "
                f"claimed={cross_check.claimed}, polygon={cross_check.resolved}, "
                f"coords=({birth_data.latitude}, {birth_data.longitude})"
            )
    except Exception:
        pass  # Cross-check is advisory; never block chart generation

    try:
        # Generate comprehensive chart with requested dasha systems and charts
        comprehensive_chart = await service.generate_comprehensive_chart(
            name=birth_data.name,
            birth_datetime=birth_data.birth_datetime,
            latitude=birth_data.latitude,
            longitude=birth_data.longitude,
            location_name=birth_data.location_name,
            timezone_name=birth_data.timezone,
            ayanamsa=birth_data.ayanamsa_type or "lahiri",
            include_dasha_systems=birth_data.include_dasha_systems or ["vimshottari", "yogini", "chara", "kaal_chakra"],
            include_charts=birth_data.include_charts,  # None = all 12 charts
            include_kp=birth_data.include_kp if birth_data.include_kp is not None else True,
            include_nadi=birth_data.include_nadi if birth_data.include_nadi is not None else True,
            include_varshaphal=birth_data.include_varshaphal if birth_data.include_varshaphal is not None else False,
            varshaphal_year=birth_data.varshaphal_year,
            include_brigu_utilities=birth_data.include_brigu_utilities if birth_data.include_brigu_utilities is not None else True
        )

        # Add metadata to comprehensive chart
        chart_dict = comprehensive_chart.model_dump() if hasattr(comprehensive_chart, 'model_dump') else comprehensive_chart
        chart_dict['metadata'] = {
                        "api_version": "1.0.0",
            'module': 'comprehensive',
            'calculated_at': datetime.utcnow().isoformat(),
            'included_modules': {
                'divisional_charts': birth_data.include_charts or 'all',
                'dasha_systems': birth_data.include_dasha_systems or ["vimshottari", "yogini", "chara", "kaal_chakra"],
                'kp': birth_data.include_kp if birth_data.include_kp is not None else True,
                'nadi': birth_data.include_nadi if birth_data.include_nadi is not None else True,
                'varshaphal': birth_data.include_varshaphal if birth_data.include_varshaphal is not None else False,
                'brigu_utilities': birth_data.include_brigu_utilities if birth_data.include_brigu_utilities is not None else True
            }
        }

        return chart_dict

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating comprehensive chart: {str(e)}")

@router.post("/generate/download")
async def download_comprehensive_chart(
    birth_data: BirthData,
    service: ComprehensiveChartService = Depends(get_comprehensive_service),
    key_info: dict = Depends(get_api_key)
):
    """
    Generate and download comprehensive chart as AI-friendly v2.1 JSON file.
    
    Returns JSON in v2.1 AI-optimized format with:
    - meta.schema_version: "2.1"
    - primary.anchors.d1_lagna.ascendant (single source of truth)
    - charts[] array with points.ASC separate from bodies
    - llm_contract with machine-readable rules
    - validation block with integrity checks
    - No duplicate ascendant fields (anti-confusion structure)
    
    Perfect for:
    - Backup and archival of complete chart data
    - Feeding into AI systems (Claude, GPT, etc.)
    - Offline analysis and research
    - Data portability between systems
    - Integration with custom applications
    
    The v2.1 format prevents common AI mistakes like D1/D60 ascendant confusion.
    """
    try:
        # Generate chart with requested dasha systems and charts
        comprehensive_chart = await service.generate_comprehensive_chart(
            name=birth_data.name,
            birth_datetime=birth_data.birth_datetime,
            latitude=birth_data.latitude,
            longitude=birth_data.longitude,
            location_name=birth_data.location_name,
            timezone_name=birth_data.timezone,
            ayanamsa=birth_data.ayanamsa_type or "lahiri",
            include_dasha_systems=birth_data.include_dasha_systems or ["vimshottari", "yogini", "chara", "kaal_chakra"],
            include_charts=birth_data.include_charts,  # None = all 12 charts
            include_kp=birth_data.include_kp if birth_data.include_kp is not None else True,
            include_nadi=birth_data.include_nadi if birth_data.include_nadi is not None else True,
            include_varshaphal=birth_data.include_varshaphal if birth_data.include_varshaphal is not None else False,
            varshaphal_year=birth_data.varshaphal_year,
            include_brigu_utilities=birth_data.include_brigu_utilities if birth_data.include_brigu_utilities is not None else True
        )

        # Convert to v2.1 AI-friendly format
        adapter = AdapterFactory.get_adapter("v2.1")
        v2_1_data = adapter.adapt(comprehensive_chart)
        json_content = json.dumps(v2_1_data, indent=2, ensure_ascii=False)

        # Create safe filename with v2.1 indicator
        safe_name = birth_data.name.replace(" ", "_").replace("/", "_").replace("\\", "_").lower()
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"vedic_chart_v2.1_{safe_name}_{timestamp}.json"

        # Return as downloadable file
        return Response(
            content=json_content,
            media_type="application/json",
            headers={
                "Content-Disposition": f"attachment; filename={filename}",
                "Content-Length": str(len(json_content.encode('utf-8')))
            }
        )

    except Exception as e:
        import logging
        import traceback
        logger = logging.getLogger(__name__)
        logger.error(f"Download endpoint error: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Error generating download: {str(e)}")

@router.get("/chart/{chart_id}/json")
async def get_chart_as_json(
    chart_id: str,
    key_info: dict = Depends(get_api_key)
):
    """
    Retrieve existing chart in comprehensive JSON format.
    
    Use this to get previously calculated and stored charts.
    Currently returns 501 - implementation pending database integration.
    """
    try:
        # TODO: Implement database retrieval
        # This would:
        # 1. Fetch chart from database by ID
        # 2. Convert to comprehensive format if needed
        # 3. Return complete JSON structure
        
        raise HTTPException(
            status_code=501, 
            detail="Chart retrieval not yet implemented. Use generate endpoints for new calculations."
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving chart: {str(e)}")

@router.post("/analyze-with-ai")
async def prepare_for_ai_analysis(
    birth_data: BirthData,
    service: ComprehensiveChartService = Depends(get_comprehensive_service),
    key_info: dict = Depends(get_api_key)
):
    """
    Generate chart optimized for AI analysis with enhanced guidance.
    
    Returns:
    - Complete comprehensive chart JSON
    - Pre-configured analysis prompts for AI systems
    - Key focus areas with specific analysis instructions
    - Detailed interpretation guidelines for accurate readings
    - Confidence indicators for different chart elements
    
    Perfect for:
    - AI-powered astrological consultations
    - Automated report generation
    - Integration with Claude, GPT, and other AI systems
    - Research and pattern analysis
    """
    try:
        # Generate comprehensive chart with requested dasha systems and charts
        chart = await service.generate_comprehensive_chart(
            name=birth_data.name,
            birth_datetime=birth_data.birth_datetime,
            latitude=birth_data.latitude,
            longitude=birth_data.longitude,
            location_name=birth_data.location_name,
            timezone_name=birth_data.timezone,
            ayanamsa=birth_data.ayanamsa_type or "lahiri",
            include_dasha_systems=birth_data.include_dasha_systems or ["vimshottari", "yogini", "chara", "kaal_chakra"],
            include_charts=birth_data.include_charts  # None = all 12 charts
        )

        # Add AI-specific prompts and enhanced guidelines
        ai_package = {
            "chart_data": chart.model_dump(),
            "analysis_prompts": [
                "What are the strongest planetary influences in this chart based on Shadbala scores?",
                "Which career paths are most favored according to D10 chart and 10th house analysis?", 
                "What do the relationship indicators show from D9 chart and 7th house?",
                "What are the effects of the current dasha period and upcoming transitions?",
                "What major transits are approaching and how will they affect this person?",
                "Which yogas are present and what is their combined impact on life themes?",
                "What does the Panchanga reveal about auspicious timing and periods to avoid?",
                "How do the Ashtakavarga scores influence house-based predictions?",
                "What spiritual inclinations and growth opportunities are indicated?",
                "What are the key strengths and challenges shown in this chart?"
            ],
            "focus_areas": {
                "career": {
                    "primary_indicators": "Analyze 10th house lord, planets, and sign + D10 chart",
                    "supporting_factors": "Saturn (discipline), Mars (action), Mercury (skills)",
                    "timing": "Use Saturn and Jupiter transits + relevant dasha periods",
                    "strength_assessment": "Check Shadbala of 10th lord and career significators"
                },
                "relationships": {
                    "primary_indicators": "Analyze 7th house lord, planets, and sign + D9 chart", 
                    "supporting_factors": "Venus (love), Mars (passion), Jupiter (compatibility)",
                    "timing": "Use Venus and Jupiter transits + relationship-relevant dashas",
                    "compatibility": "Cross-reference with partner's chart if available"
                },
                "health": {
                    "primary_indicators": "Analyze 6th house, ascendant strength, and Mars position",
                    "supporting_factors": "Sun (vitality), Moon (emotional health), Saturn (chronic issues)",
                    "timing": "Monitor Saturn and Mars transits for health challenges",
                    "prevention": "Use Ashtakavarga scores for health house assessment"
                },
                "spirituality": {
                    "primary_indicators": "Analyze 9th and 12th houses, Jupiter and Ketu positions",
                    "supporting_factors": "D9 chart strength, spiritual yogas present",
                    "timing": "Jupiter and Ketu transits for spiritual growth periods",
                    "practices": "Recommend based on strong planetary influences"
                },
                "wealth": {
                    "primary_indicators": "Analyze 2nd and 11th houses + Dhana yogas",
                    "supporting_factors": "Jupiter (expansion), Venus (luxury), Mercury (commerce)",
                    "timing": "Jupiter transits and wealth-related dasha periods",
                    "sources": "Identify through planetary combinations and house analysis"
                }
            },
            "interpretation_rules": chart.ai_guidance + [
                "Always consider planetary dignity (exalted/own/debilitated) in predictions",
                "Combine multiple factors: never rely on single planetary position",
                "Dasha periods activate the potential shown in birth chart",
                "Transits trigger events when they align with dasha periods",
                "Stronger yogas (based on planetary strength) have more impact",
                "House lords are more important than planets merely placed in houses",
                "Divisional charts provide specialized insights for their respective domains",
                "Panchanga timing should be considered for event predictions and recommendations",
                "Ashtakavarga scores indicate where a person will find support vs. resistance",
                "Remedies should target the weakest beneficial planets shown by Shadbala"
            ],
            "confidence_indicators": {
                "high_confidence": "Multiple factors align (chart + dasha + transit + yoga)",
                "medium_confidence": "Two factors align with good planetary strength",
                "low_confidence": "Single factor or contradictory indications",
                "requires_clarification": "Birth time accuracy affects house-based predictions"
            },
            "chart_quality_assessment": {
                "planetary_strength_distribution": "Review Shadbala scores for balance",
                "yoga_strength": "Count and assess strength of detected yogas", 
                "house_activation": "Check which houses have planetary influence",
                "dasha_favorability": "Assess current and upcoming dasha periods"
            }
        }

        return JSONResponse(content=ai_package)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error preparing AI analysis: {str(e)}")

@router.get("/schema")
async def get_comprehensive_schema():
    """
    Get the complete JSON schema for comprehensive charts.
    
    Returns the Pydantic model schema showing all available fields,
    data types, and descriptions. Useful for:
    - Understanding the complete data structure
    - API integration and development
    - Documentation and reference
    """
    try:
        schema = ComprehensiveChart.model_json_schema()
        return JSONResponse(content=schema)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving schema: {str(e)}")

@router.post("/validate")
async def validate_birth_data(birth_data: BirthData):
    """
    Validate birth data before generating comprehensive chart.
    
    Checks:
    - Date/time format and validity
    - Coordinate ranges and validity
    - Timezone format
    - Required fields presence
    
    Returns validation results with any errors or warnings.
    """
    try:
        errors = []
        warnings = []
        
        # Basic validation
        if not birth_data.name or len(birth_data.name.strip()) == 0:
            errors.append("Name is required and cannot be empty")
        
        if not birth_data.birth_datetime:
            errors.append("Birth date and time are required")
        elif birth_data.birth_datetime > datetime.now():
            errors.append("Birth date cannot be in the future")
        elif birth_data.birth_datetime.year < 1800:
            warnings.append("Very old birth dates may have reduced accuracy")
        
        if abs(birth_data.latitude) > 90:
            errors.append("Latitude must be between -90 and 90 degrees")
        elif abs(birth_data.latitude) > 66.5:
            warnings.append("Polar region births may have unusual house calculations")
            
        if abs(birth_data.longitude) > 180:
            errors.append("Longitude must be between -180 and 180 degrees")
        
        if not birth_data.timezone:
            errors.append("Timezone is required for accurate calculations")
        
        if not birth_data.location_name:
            warnings.append("Location name is recommended for better record keeping")
        
        # Ayanamsa validation
        valid_ayanamsas = ["lahiri", "raman", "krishnamurti", "yukteshwar"]
        if birth_data.ayanamsa_type and birth_data.ayanamsa_type.lower() not in valid_ayanamsas:
            warnings.append(f"Uncommon ayanamsa '{birth_data.ayanamsa_type}'. Supported: {', '.join(valid_ayanamsas)}")
        
        return JSONResponse(content={
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "ready_for_calculation": len(errors) == 0
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error validating birth data: {str(e)}")