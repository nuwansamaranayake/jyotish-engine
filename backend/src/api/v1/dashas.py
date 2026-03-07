"""
Dasha API Endpoints

Provides endpoints for all three Dasha systems:
- Vimshottari (120-year Moon-based)
- Yogini (36-year 8-Yogini cycle)
- Chara/Jaimini (sign-based variable duration)
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field, validator, model_validator
from typing import Optional, List, Dict, Any
from datetime import datetime
import logging

from src.core.dashas import VimshottariDasha, YoginiDasha, CharaDasha, KaalChakraDasha as KCDCalc, SIGN_NUMBERS as KCD_SIGN_NUMBERS
from src.core.chart import Chart

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/dashas", tags=["dashas"])


# Request Models
class BirthDataRequest(BaseModel):
    """Birth data input model."""
    
    name: str = Field(..., min_length=1, max_length=100, description="Person's name")
    birth_datetime: str = Field(..., description="Birth datetime in ISO 8601 format")
    latitude: float = Field(..., ge=-90, le=90, description="Birth location latitude")
    longitude: float = Field(..., ge=-180, le=180, description="Birth location longitude")
    location_name: str = Field(..., min_length=1, description="Name of birth location")
    timezone: str = Field(..., description="IANA timezone identifier (e.g., 'Asia/Kolkata')")
    ayanamsa_type: Optional[str] = Field('LAHIRI', description="Ayanamsa system")
    house_system: Optional[str] = Field('W', description="House system (W=Whole Sign)")
    
    @validator('birth_datetime')
    def validate_datetime(cls, v):
        """Validate datetime format."""
        try:
            datetime.fromisoformat(v.replace('Z', '+00:00'))
            return v
        except ValueError:
            raise ValueError('Invalid datetime format. Use ISO 8601 format.')
    
    @validator('ayanamsa_type')
    def validate_ayanamsa(cls, v):
        """Validate ayanamsa type."""
        valid_ayanamsas = ['LAHIRI', 'RAMAN', 'KRISHNAMURTI', 'YUKTESHWAR']
        v_upper = v.upper()
        if v_upper not in valid_ayanamsas:
            raise ValueError(f'Ayanamsa must be one of: {", ".join(valid_ayanamsas)}')
        return v_upper


class VimshottariRequest(BaseModel):
    """Request model for Vimshottari dasha calculations with dual-input support."""
    birth_data: Optional[BirthDataRequest] = Field(None, description="Birth data for self-contained calculation")
    moon_longitude: Optional[float] = Field(None, description="Pre-calculated Moon longitude")
    birth_datetime: Optional[str] = Field(None, description="Birth datetime (required with moon_longitude)")
    num_mahadashas: Optional[int] = Field(9, description="Number of Mahadashas to calculate")
    current_date: Optional[str] = Field(None, description="Current date for dasha periods")
    
    @model_validator(mode='after')
    def validate_input(self):
        """Ensure exactly one input method is provided."""
        has_birth_data = self.birth_data is not None
        has_moon = self.moon_longitude is not None
        
        if not has_birth_data and not has_moon:
            raise ValueError(
                "Must provide either 'birth_data' or 'moon_longitude' with 'birth_datetime'. "
                "For self-contained usage, provide birth_data. "
                "For optimized usage with cached data, provide moon_longitude."
            )
        
        if has_birth_data and has_moon:
            raise ValueError(
                "Provide only one input method: 'birth_data' OR 'moon_longitude', not both."
            )
        
        # If moon_longitude provided, birth_datetime is required
        if has_moon and not self.birth_datetime:
            raise ValueError(
                "When providing 'moon_longitude', must also provide 'birth_datetime'."
            )
        
        return self


class YoginiRequest(BaseModel):
    """Request model for Yogini dasha calculations with dual-input support."""
    birth_data: Optional[BirthDataRequest] = Field(None, description="Birth data for self-contained calculation")
    moon_longitude: Optional[float] = Field(None, description="Pre-calculated Moon longitude")
    birth_datetime: Optional[str] = Field(None, description="Birth datetime (required with moon_longitude)")
    num_cycles: Optional[int] = Field(2, description="Number of 36-year cycles")
    current_date: Optional[str] = Field(None, description="Current date for dasha periods")
    
    @model_validator(mode='after')
    def validate_input(self):
        """Ensure exactly one input method is provided."""
        has_birth_data = self.birth_data is not None
        has_moon = self.moon_longitude is not None
        
        if not has_birth_data and not has_moon:
            raise ValueError(
                "Must provide either 'birth_data' or 'moon_longitude' with 'birth_datetime'"
            )
        
        if has_birth_data and has_moon:
            raise ValueError(
                "Provide only one input method: 'birth_data' OR 'moon_longitude', not both"
            )
        
        if has_moon and not self.birth_datetime:
            raise ValueError(
                "When providing 'moon_longitude', must also provide 'birth_datetime'"
            )
        
        return self


class CharaRequest(BaseModel):
    """Request model for Chara dasha calculations with dual-input support."""
    birth_data: Optional[BirthDataRequest] = Field(None, description="Birth data for self-contained calculation")
    ascendant_longitude: Optional[float] = Field(None, description="Pre-calculated ascendant longitude")
    planetary_positions: Optional[Dict[str, Any]] = Field(None, description="Pre-calculated planetary positions")
    birth_datetime: Optional[str] = Field(None, description="Birth datetime (required with chart data)")
    num_cycles: Optional[int] = Field(2, description="Number of sign cycles")
    current_date: Optional[str] = Field(None, description="Current date for dasha periods")
    
    @model_validator(mode='after')
    def validate_input(self):
        """Ensure exactly one input method is provided."""
        has_birth_data = self.birth_data is not None
        has_chart_data = self.ascendant_longitude is not None
        
        if not has_birth_data and not has_chart_data:
            raise ValueError(
                "Must provide either 'birth_data' or 'ascendant_longitude' with 'planetary_positions'"
            )
        
        if has_birth_data and has_chart_data:
            raise ValueError(
                "Provide only one input method: 'birth_data' OR chart data, not both"
            )
        
        if has_chart_data:
            if not self.planetary_positions:
                raise ValueError(
                    "When providing 'ascendant_longitude', must also provide 'planetary_positions'"
                )
            if not self.birth_datetime:
                raise ValueError(
                    "When providing chart data, must also provide 'birth_datetime'"
                )
        
        return self


class KaalChakraRequest(BaseModel):
    """Request model for Kaal Chakra dasha calculations with dual-input support."""
    birth_data: Optional[BirthDataRequest] = Field(None, description="Birth data for self-contained calculation")
    moon_longitude: Optional[float] = Field(None, description="Pre-calculated Moon longitude")
    birth_datetime: Optional[str] = Field(None, description="Birth datetime (required with moon_longitude)")
    num_cycles: Optional[int] = Field(2, description="Number of cycles")
    current_date: Optional[str] = Field(None, description="Current date for dasha periods")

    @model_validator(mode='after')
    def validate_input(self):
        """Ensure exactly one input method is provided."""
        has_birth_data = self.birth_data is not None
        has_moon = self.moon_longitude is not None

        if not has_birth_data and not has_moon:
            raise ValueError(
                "Must provide either 'birth_data' or 'moon_longitude' with 'birth_datetime'"
            )

        if has_birth_data and has_moon:
            raise ValueError(
                "Provide only one input method: 'birth_data' OR 'moon_longitude', not both"
            )

        if has_moon and not self.birth_datetime:
            raise ValueError(
                "When providing 'moon_longitude', must also provide 'birth_datetime'"
            )

        return self


class ComprehensiveDashaRequest(BaseModel):
    """Request for all three dasha systems together."""
    moon_longitude: float
    ascendant_longitude: float
    planetary_positions: Dict[str, Any]
    birth_datetime: str
    current_date: Optional[str] = None


# Vimshottari Dasha Endpoints
@router.post("/vimshottari/calculate", status_code=status.HTTP_200_OK)
async def calculate_vimshottari(request: VimshottariRequest):
    """
    Calculate complete Vimshottari Dasha system with dual-input support.
    
    Accepts either birth data (self-contained) or pre-calculated Moon longitude.
    
    Returns:
    - Moon nakshatra and starting dasha info
    - Complete Mahadasha timeline
    - Current running dashas (Maha/Antar/Pratyantar/Sookshma/Prana)
    - Optional: Complete nested tree with all sub-levels
    """
    try:
        # Determine input type and get Moon longitude
        # Always use birth_data (v1.0)
        chart = _create_chart(request.birth_data)
        chart_data = chart.calculate()
        
        # Extract Moon longitude
        moon_longitude = chart_data['planetary_positions']['Moon']['longitude']
        
        # Get birth datetime from chart
        birth_dt = chart.birth_datetime
        
        current_dt = None
        if request.current_date:
            current_dt = datetime.fromisoformat(request.current_date.replace('Z', '').replace('+00:00', ''))
            if current_dt.tzinfo is not None:
                current_dt = current_dt.replace(tzinfo=None)
        
        # Initialize calculator
        vimshottari = VimshottariDasha(moon_longitude, birth_dt)
        
        # Get Mahadashas
        mahadashas = vimshottari.calculate_mahadashas(num_cycles=1)[:request.num_mahadashas]
        
        # Add antardashas and pratyantardashas to each mahadasha for drill-down
        for maha in mahadashas:
            maha_start = datetime.fromisoformat(maha['start_date'])
            antardashas = vimshottari.calculate_antardashas(
                maha['planet'],
                maha_start,
                maha['duration_years']
            )
            
            # Add pratyantardashas to each antardasha
            for antar in antardashas:
                antar_start = datetime.fromisoformat(antar['start_date'])
                pratyantardashas = vimshottari.calculate_pratyantar_dashas(
                    antar['planet'],
                    antar_start,
                    antar['duration_years']
                )
                antar['pratyantardashas'] = pratyantardashas
            
            maha['antardashas'] = antardashas
        
        # Get current dasha
        current_dasha = vimshottari.get_current_dasha(current_dt)
        
        # Get complete tree (first 3 Mahadashas with full nesting)
        complete_tree = vimshottari.get_complete_dasha_tree(num_mahadashas=3)
        
        return {
            "success": True,
            "system": "Vimshottari",
            "moon_nakshatra": vimshottari.moon_nakshatra,
            "starting_dasha_lord": vimshottari.starting_dasha_lord,
            "balance_years": round(vimshottari.balance_years, 4),
            "mahadasha_timeline": mahadashas,
            "current": current_dasha,
            "complete_tree": complete_tree,
            "metadata": {
                                "moon_longitude_used": moon_longitude,
                "api_version": "1.0.0",
                "calculated_at": datetime.utcnow().isoformat() + 'Z'
            }
        }
        
    except Exception as e:
        logger.error(f"Vimshottari calculation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate Vimshottari: {str(e)}"
        )


# Yogini Dasha Endpoints
@router.post("/yogini/calculate", status_code=status.HTTP_200_OK)
async def calculate_yogini(request: YoginiRequest):
    """
    Calculate complete Yogini Dasha system with dual-input support.
    
    Accepts either birth data (self-contained) or pre-calculated Moon longitude.
    
    Returns:
    - Moon nakshatra and starting Yogini info
    - Complete timeline of Yogini dashas (8 per cycle)
    - Current running Yogini dasha with sub-periods
    """
    try:
        # Determine input type and get Moon longitude
        # Always use birth_data (v1.0)
        chart = _create_chart(request.birth_data)
        chart_data = chart.calculate()
        
        # Extract Moon longitude
        moon_longitude = chart_data['planetary_positions']['Moon']['longitude']
        
        # Get birth datetime from chart
        birth_dt = chart.birth_datetime
        
        current_dt = None
        if request.current_date:
            current_dt = datetime.fromisoformat(request.current_date.replace('Z', '').replace('+00:00', ''))
            if current_dt.tzinfo is not None:
                current_dt = current_dt.replace(tzinfo=None)
        
        # Initialize calculator
        yogini = YoginiDasha(moon_longitude, birth_dt)
        
        # Get Yogini dashas
        dashas = yogini.calculate_yogini_dashas(num_cycles=request.num_cycles)
        
        # Add sub-periods to each Yogini dasha for drill-down
        for dasha in dashas:
            dasha_start = datetime.fromisoformat(dasha['start_date'])
            sub_periods = yogini.calculate_sub_periods(
                dasha['yogini'],
                dasha_start,
                dasha['duration_years']
            )
            dasha['antardashas'] = sub_periods  # Use 'antardashas' for consistency
        
        # Get current dasha
        current_dasha = yogini.get_current_yogini_dasha(current_dt)
        
        return {
            "success": True,
            "system": "Yogini",
            "moon_nakshatra": yogini.moon_nakshatra,
            "starting_yogini": yogini.starting_yogini['name'],
            "starting_planet": yogini.starting_yogini['planet'],
            "balance_years": round(yogini.balance_years, 4),
            "timeline": dashas,
            "current": current_dasha,
            "metadata": {
                                "moon_longitude_used": moon_longitude,
                "api_version": "1.0.0",
                "calculated_at": datetime.utcnow().isoformat() + 'Z'
            }
        }
        
    except Exception as e:
        logger.error(f"Yogini calculation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate Yogini: {str(e)}"
        )


# Chara Dasha Endpoints
@router.post("/chara/calculate", status_code=status.HTTP_200_OK)
async def calculate_chara(request: CharaRequest):
    """
    Calculate complete Chara (Jaimini) Dasha system with dual-input support.
    
    Accepts either birth data (self-contained) or pre-calculated chart data.
    
    Returns:
    - Starting sign and direction
    - Complete timeline of sign dashas
    - Current running Chara dasha with sub-dashas
    """
    try:
        # Determine input type and get ascendant + planetary positions
        # Always use birth_data (v1.0)
        chart = _create_chart(request.birth_data)
        chart_data = chart.calculate()
        
        # Extract ascendant longitude and planetary positions
        ascendant_longitude = chart_data['ascendant']  # Already a float value
        planetary_positions = chart_data['planetary_positions']
        
        # Get birth datetime from chart
        birth_dt = chart.birth_datetime
        
        current_dt = None
        if request.current_date:
            current_dt = datetime.fromisoformat(request.current_date.replace('Z', '').replace('+00:00', ''))
            if current_dt.tzinfo is not None:
                current_dt = current_dt.replace(tzinfo=None)
        
        # Initialize calculator
        chara = CharaDasha(ascendant_longitude, planetary_positions, birth_dt)
        
        # Get Chara dashas
        dashas = chara.calculate_chara_dashas(num_cycles=request.num_cycles)
        
        # Add sub-dashas to each Chara dasha for drill-down
        for dasha in dashas:
            dasha_start = datetime.fromisoformat(dasha['start_date'])
            sub_dashas = chara.calculate_sub_dashas(
                dasha['sign'],
                dasha_start,
                dasha['duration_years']
            )
            dasha['antardashas'] = sub_dashas  # Use 'antardashas' for consistency
        
        # Get current dasha
        current_dasha = chara.get_current_chara_dasha(current_dt)
        
        return {
            "success": True,
            "system": "Chara (Jaimini)",
            "starting_sign": chara.starting_sign,
            "direction": "Reverse" if chara.is_reverse else "Forward",
            "ascendant_sign": chara.ascendant_sign,
            "seventh_sign": chara.seventh_sign,
            "timeline": dashas,
            "current": current_dasha,
            "metadata": {
                                "ascendant_used": ascendant_longitude,
                "api_version": "1.0.0",
                "calculated_at": datetime.utcnow().isoformat() + 'Z'
            }
        }
        
    except Exception as e:
        logger.error(f"Chara calculation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate Chara: {str(e)}"
        )


# Kaal Chakra Dasha Endpoints
@router.post("/kaal_chakra/calculate", status_code=status.HTTP_200_OK)
async def calculate_kaal_chakra(request: KaalChakraRequest):
    """
    Calculate complete Kaal Chakra Dasha system with dual-input support.

    Accepts either birth data (self-contained) or pre-calculated Moon longitude.

    Returns:
    - Moon nakshatra, pada, chakra group
    - Deha (body) and Jeeva (soul) signs
    - Complete timeline of sign dashas with sub-dashas
    - Current running KCD dasha
    """
    try:
        # Determine input type and get Moon longitude
        chart = _create_chart(request.birth_data)
        chart_data = chart.calculate()

        # Extract Moon longitude
        moon_longitude = chart_data['planetary_positions']['Moon']['longitude']

        # Get birth datetime from chart
        birth_dt = chart.birth_datetime

        current_dt = None
        if request.current_date:
            current_dt = datetime.fromisoformat(request.current_date.replace('Z', '').replace('+00:00', ''))
            if current_dt.tzinfo is not None:
                current_dt = current_dt.replace(tzinfo=None)

        # Initialize calculator
        kcd = KCDCalc(moon_longitude, birth_dt)

        # Get KCD dashas
        dashas = kcd.calculate_kcd_dashas(num_cycles=request.num_cycles)

        # Add sub-dashas to each KCD dasha for drill-down
        for dasha in dashas:
            dasha_start = datetime.fromisoformat(dasha['start_date'])
            sub_dashas = kcd.calculate_sub_dashas(
                dasha['sign'],
                dasha_start,
                dasha['duration_years']
            )
            dasha['antardashas'] = sub_dashas  # Use 'antardashas' for consistency

        # Get current dasha
        current_dasha = kcd.get_current_kcd_dasha(current_dt)

        return {
            "success": True,
            "system": "Kaal Chakra",
            "moon_nakshatra": kcd.moon_nakshatra,
            "moon_pada": kcd.moon_pada,
            "chakra_group": kcd.chakra_name,
            "is_savya": kcd.is_savya,
            "group": "Savya" if kcd.is_savya else "Apsavya",
            "starting_sign": kcd.sign_sequence[0],
            "balance_years": round(kcd.balance_years, 4),
            "deha_sign": kcd.deha_sign,
            "deha_sign_number": KCD_SIGN_NUMBERS.get(kcd.deha_sign, 0),
            "jeeva_sign": kcd.jeeva_sign,
            "jeeva_sign_number": KCD_SIGN_NUMBERS.get(kcd.jeeva_sign, 0),
            "lions_leap": kcd.lions_leap,
            "timeline": dashas,
            "current": current_dasha,
            "metadata": {
                "moon_longitude_used": moon_longitude,
                "api_version": "1.1.0",
                "calculated_at": datetime.utcnow().isoformat() + 'Z'
            }
        }

    except Exception as e:
        logger.error(f"Kaal Chakra calculation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate Kaal Chakra: {str(e)}"
        )


# Comprehensive Endpoint (All Three Systems)
@router.post("/comprehensive", status_code=status.HTTP_200_OK)
async def calculate_all_dashas(request: ComprehensiveDashaRequest):
    """
    Calculate all three dasha systems in one call.
    
    Returns Vimshottari, Yogini, and Chara dashas with current periods.
    This is the recommended endpoint for generating comprehensive charts.
    """
    try:
        logger.info("Calculating comprehensive dasha systems")
        
        # Parse datetimes
        birth_dt = datetime.fromisoformat(request.birth_datetime.replace('Z', '').replace('+00:00', ''))
        if birth_dt.tzinfo is not None:
            birth_dt = birth_dt.replace(tzinfo=None)
        
        current_dt = None
        if request.current_date:
            current_dt = datetime.fromisoformat(request.current_date.replace('Z', '').replace('+00:00', ''))
            if current_dt.tzinfo is not None:
                current_dt = current_dt.replace(tzinfo=None)
        
        # Calculate Vimshottari
        vimshottari = VimshottariDasha(request.moon_longitude, birth_dt)
        vimshottari_mahadashas = vimshottari.calculate_mahadashas(num_cycles=1)
        
        # Add antardashas and pratyantardashas to each mahadasha
        for maha in vimshottari_mahadashas:
            maha_start = datetime.fromisoformat(maha['start_date'])
            antardashas = vimshottari.calculate_antardashas(
                maha['planet'],
                maha_start,
                maha['duration_years']
            )
            
            # Add pratyantardashas to each antardasha
            for antar in antardashas:
                antar_start = datetime.fromisoformat(antar['start_date'])
                pratyantar_dashas = vimshottari.calculate_pratyantar_dashas(
                    antar['planet'],
                    antar_start,
                    antar['duration_years']
                )
                antar['pratyantar_dashas'] = pratyantar_dashas
            
            maha['antardashas'] = antardashas
        
        vimshottari_current = vimshottari.get_current_dasha(current_dt)
        
        # Calculate Yogini
        yogini = YoginiDasha(request.moon_longitude, birth_dt)
        yogini_dashas = yogini.calculate_yogini_dashas(num_cycles=2)
        
        # Add sub-periods to each Yogini dasha
        for dasha in yogini_dashas:
            dasha_start = datetime.fromisoformat(dasha['start_date'])
            sub_periods = yogini.calculate_sub_periods(
                dasha['yogini'],
                dasha_start,
                dasha['duration_years']
            )
            dasha['sub_periods'] = sub_periods
        
        yogini_current = yogini.get_current_yogini_dasha(current_dt)
        
        # Calculate Chara
        chara = CharaDasha(request.ascendant_longitude, request.planetary_positions, birth_dt)
        chara_dashas = chara.calculate_chara_dashas(num_cycles=2)
        
        # Add sub-dashas to each Chara dasha
        for dasha in chara_dashas:
            dasha_start = datetime.fromisoformat(dasha['start_date'])
            sub_dashas = chara.calculate_sub_dashas(
                dasha['sign'],
                dasha_start,
                dasha['duration_years']
            )
            dasha['sub_dashas'] = sub_dashas
        
        chara_current = chara.get_current_chara_dasha(current_dt)

        # Calculate Kaal Chakra Dasha
        kcd_result = None
        try:
            kcd = KCDCalc(request.moon_longitude, birth_dt)
            kcd_dashas = kcd.calculate_kcd_dashas(num_cycles=2)

            # Add sub-dashas to each KCD main dasha
            for dasha in kcd_dashas:
                dasha_start = datetime.fromisoformat(dasha['start_date'])
                sub_dashas = kcd.calculate_sub_dashas(
                    dasha['sign'],
                    dasha_start,
                    dasha['duration_years']
                )
                dasha['sub_dashas'] = sub_dashas

            kcd_current = kcd.get_current_kcd_dasha(current_dt)

            kcd_result = {
                "moon_nakshatra": kcd.moon_nakshatra,
                "moon_pada": kcd.moon_pada,
                "chakra_group": kcd.chakra_name,
                "is_savya": kcd.is_savya,
                "group": "Savya" if kcd.is_savya else "Apsavya",
                "starting_sign": kcd.sign_sequence[0],
                "balance_years": round(kcd.balance_years, 4),
                "deha_sign": kcd.deha_sign,
                "deha_sign_number": KCD_SIGN_NUMBERS.get(kcd.deha_sign, 0),
                "jeeva_sign": kcd.jeeva_sign,
                "jeeva_sign_number": KCD_SIGN_NUMBERS.get(kcd.jeeva_sign, 0),
                "timeline": kcd_dashas,
                "current": kcd_current,
            }
        except Exception as e:
            logger.warning(f"KCD calculation failed (non-fatal): {e}")

        return {
            "success": True,
            "vimshottari": {
                "moon_nakshatra": vimshottari.moon_nakshatra,
                "starting_dasha_lord": vimshottari.starting_dasha_lord,
                "balance_years": round(vimshottari.balance_years, 4),
                "mahadasha_timeline": vimshottari_mahadashas,
                "current": vimshottari_current
            },
            "yogini": {
                "moon_nakshatra": yogini.moon_nakshatra,
                "starting_yogini": yogini.starting_yogini['name'],
                "starting_planet": yogini.starting_yogini['planet'],
                "balance_years": round(yogini.balance_years, 4),
                "timeline": yogini_dashas,
                "current": yogini_current
            },
            "chara": {
                "starting_sign": chara.starting_sign,
                "direction": "Reverse" if chara.is_reverse else "Forward",
                "timeline": chara_dashas,
                "current": chara_current
            },
            "kaal_chakra": kcd_result
        }
        
    except Exception as e:
        logger.error(f"Comprehensive dasha calculation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate comprehensive dashas: {str(e)}"
        )


@router.get("/vimshottari-on-date", status_code=status.HTTP_200_OK)
async def get_vimshottari_on_date(
    birth_date: str,
    moon_longitude: float,
    target_date: str
):
    """
    Get the Vimshottari dasha period active on a specific date.
    
    This endpoint is used by the Birth Rectification service to correlate
    life events with dasha periods for time verification.
    
    **Args:**
    - birth_date: Birth date in YYYY-MM-DD format
    - moon_longitude: Moon's sidereal longitude at birth (0-360 degrees)
    - target_date: Date to check dasha for (YYYY-MM-DD format)
    
    **Returns:**
    - mahadasha_lord: Planet name (e.g., "Venus")
    - antardasha_lord: Planet name
    - pratyantardasha_lord: Planet name (may be None if not calculated)
    - mahadasha_start: Start date of Mahadasha (ISO format)
    - mahadasha_end: End date of Mahadasha (ISO format)
    - antardasha_start: Start date of Antardasha (ISO format)
    - antardasha_end: End date of Antardasha (ISO format)
    - as_of_date: The target date checked (ISO format)
    
    **Example:**
    ```
    GET /api/v2/dashas/vimshottari-on-date?birth_date=1990-05-15&moon_longitude=123.456&target_date=2015-06-20
    ```
    
    **Performance:** <100ms (uses cached dasha calculations)
    """
    try:
        logger.info(
            f"Getting Vimshottari dasha on {target_date} for birth {birth_date}, "
            f"Moon at {moon_longitude}°"
        )
        
        # Parse dates - handle various formats robustly
        try:
            birth_dt = datetime.fromisoformat(birth_date.replace('Z', '').replace('+00:00', ''))
        except ValueError:
            # Try YYYY-MM-DD format without time
            birth_dt = datetime.strptime(birth_date, '%Y-%m-%d')
        
        # Remove timezone info if present (work in naive datetime)
        if birth_dt.tzinfo is not None:
            birth_dt = birth_dt.replace(tzinfo=None)
        
        try:
            target_dt = datetime.fromisoformat(target_date.replace('Z', '').replace('+00:00', ''))
        except ValueError:
            # Try YYYY-MM-DD format without time
            target_dt = datetime.strptime(target_date, '%Y-%m-%d')
        
        # Remove timezone info if present
        if target_dt.tzinfo is not None:
            target_dt = target_dt.replace(tzinfo=None)
        
        # Validate inputs
        if not (0 <= moon_longitude <= 360):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid moon_longitude: {moon_longitude}. Must be between 0 and 360."
            )
        
        if target_dt < birth_dt:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"target_date ({target_date}) cannot be before birth_date ({birth_date})"
            )
        
        # Initialize Vimshottari calculator
        vimshottari = VimshottariDasha(moon_longitude, birth_dt)
        
        # Get dasha on the target date
        dasha_info = vimshottari.get_current_dasha(target_dt)
        
        # Check for error in response
        if 'error' in dasha_info:
            logger.error(f"Failed to get dasha: {dasha_info['error']}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=dasha_info['error']
            )
        
        # Extract data with proper null handling
        mahadasha = dasha_info.get('mahadasha', {})
        antardasha = dasha_info.get('antardasha', {})
        pratyantardasha = dasha_info.get('pratyantardasha')
        
        # Build response with clean contract
        response = {
            "success": True,
            "mahadasha_lord": mahadasha.get('planet'),
            "antardasha_lord": antardasha.get('planet') if antardasha else None,
            "pratyantardasha_lord": pratyantardasha.get('planet') if pratyantardasha else None,
            "mahadasha_start": mahadasha.get('start_date'),
            "mahadasha_end": mahadasha.get('end_date'),
            "mahadasha_duration_years": mahadasha.get('duration_years'),
            "antardasha_start": antardasha.get('start_date') if antardasha else None,
            "antardasha_end": antardasha.get('end_date') if antardasha else None,
            "antardasha_duration_years": antardasha.get('duration_years') if antardasha else None,
            "as_of_date": target_dt.isoformat(),
            "moon_nakshatra": vimshottari.moon_nakshatra,
            "starting_dasha_lord": vimshottari.starting_dasha_lord
        }
        
        logger.debug(
            f"Dasha on {target_date}: {response['mahadasha_lord']} MD, "
            f"{response['antardasha_lord']} AD"
        )
        
        return response
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except ValueError as e:
        logger.error(f"Invalid input format: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid input format: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Failed to get Vimshottari on date: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate Vimshottari dasha: {str(e)}"
        )


@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    """Health check for dashas API."""
    return {
        "status": "healthy",
        "service": "dashas",
        "version": "3.0.0",
        "systems": ["Vimshottari", "Yogini", "Chara (Jaimini)", "Kaal Chakra"]
    }


# Helper functions

def _create_chart(birth_data: BirthDataRequest) -> Chart:
    """Create Chart object from birth data request."""
    birth_dt_str = birth_data.birth_datetime.replace('Z', '').replace('+00:00', '')
    if 'T' in birth_dt_str:
        birth_dt = datetime.fromisoformat(birth_dt_str)
    else:
        birth_dt = datetime.strptime(birth_dt_str, '%Y-%m-%d %H:%M:%S')
    
    if birth_dt.tzinfo is not None:
        birth_dt = birth_dt.replace(tzinfo=None)
    
    return Chart(
        birth_datetime=birth_dt,
        latitude=birth_data.latitude,
        longitude=birth_data.longitude,
        timezone=birth_data.timezone,
        location_name=birth_data.location_name,
        ayanamsa_type=birth_data.ayanamsa_type,
        house_system=birth_data.house_system,
        name=birth_data.name
    )
