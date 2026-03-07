from fastapi import APIRouter, HTTPException, Request, Header
from datetime import datetime
from typing import Optional
from src.models.showcase import ShowcaseRequest
from src.utils.rate_limiter import rate_limiter
from src.core.chart import Chart
from src.vedic.panchanga_enhanced import EnhancedPanchanga
import logging

router = APIRouter(prefix="/showcase", tags=["showcase"])
logger = logging.getLogger(__name__)


def _check_rate_limit(api_key: Optional[str], client_ip: str) -> tuple[bool, int]:
    """
    Check rate limit based on API key or IP.
    
    Returns: (allowed, remaining_requests)
    """
    if api_key:
        # With API key: 100 requests/day
        identifier = f"key:{api_key}"
        limit = 100
    else:
        # Without API key: 10 requests/day
        identifier = f"ip:{client_ip}"
        limit = 10
    
    return rate_limiter.check_limit(identifier, limit=limit)


def _get_upgrade_info():
    """Marketing content for paid tier."""
    return {
        "current_tier": "Free Showcase",
        "limits": {
            "requests_per_day": "100 with API key, 10 without",
            "features": "Basic profile only (D1, Dasha, Panchang, Transits)"
        },
        "paid_tier_benefits": {
            "unlimited_requests": True,
            "specialized_apis": [
                "KP Astrology (precision timing)",
                "Nadi Astrology (karmic patterns)",
                "Marriage Analysis (5-layer confidence)",
                "Career Analysis (D10 Devata system)",
                "Wealth Analysis (D3 indicators)",
                "Varshaphal (annual predictions)",
                "Matching (compatibility)",
                "Ashtakavarga (strengths)",
                "Jaimini (advanced techniques)",
                "Comprehensive (all-in-one)"
            ],
            "priority_support": True,
            "custom_integrations": True
        },
        "pricing": {
            "starter": "$49/month - 10K requests/day, all APIs",
            "pro": "$199/month - 100K requests/day, priority support",
            "enterprise": "Custom pricing - unlimited, SLA guarantees"
        },
        "contact": {
            "website": "https://github.com/nuwansamaranayake/jyotish-engine",
            "email": "nuwan@jyotish-engine.dev",
            "demo": "https://astroguru.cc"
        },
        "call_to_action": "Upgrade to access 15+ specialized APIs and unlimited requests"
    }


@router.post("/complete-profile")
async def get_complete_profile(
    request: ShowcaseRequest,
    req: Request,
    x_api_key: Optional[str] = Header(None, alias="X-API-Key")
):
    """
    FREE Showcase Endpoint - Complete Astrological Profile
    
    **Included (Free Tier):**
    - D1 Birth Chart (planets, houses, aspects)
    - Current Vimshottari Dasha (maha, antar, pratyantar)
    - Birth Panchang (tithi, nakshara, yoga, karana)
    - Current Transits (positions, aspects to natal)
    
    **Rate Limits:**
    - With API key: 100 requests/day
    - Without API key: 10 requests/day
    
    **Upgrade for:**
    - Unlimited requests
    - 15+ specialized APIs
    - Priority support
    
    Visit: https://github.com/nuwansamaranayake/jyotish-engine
    """
    
    # Get client IP
    client_ip = req.client.host
    
    # Check rate limit
    allowed, remaining = _check_rate_limit(x_api_key, client_ip)
    
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail={
                "error": "Rate limit exceeded",
                "message": "You've reached your daily limit",
                "upgrade_info": _get_upgrade_info()
            }
        )
    
    try:
        # Parse birth datetime
        birth_dt = datetime.fromisoformat(
            request.birth_data.birth_datetime.replace('Z', '+00:00')
        )
        
        # Generate chart
        chart = Chart(
            date=birth_dt,
            latitude=request.birth_data.latitude,
            longitude=request.birth_data.longitude,
            timezone=request.birth_data.timezone
        )
        chart_data = chart.get_all_chart_data()
        
        # 1. D1 CHART
        d1_chart = {
            "ascendant": chart_data["ascendant"],
            "planets": chart_data["planets"],
            "houses": chart_data["houses"],
            "aspects": chart_data.get("aspects", [])
        }
        
        # 2. CURRENT VIMSHOTTARI DASHA
        current_dasha = chart_data.get("dashas", {}).get("vimshottari", {}).get("current", {})
        
        # 3. BIRTH PANCHANG
        panchanga = EnhancedPanchanga(
            date=birth_dt,
            latitude=request.birth_data.latitude,
            longitude=request.birth_data.longitude,
            timezone=request.birth_data.timezone
        )
        panchang_data = panchanga.calculate()
        
        birth_panchang = {
            "tithi": panchang_data["tithi"],
            "nakshatra": panchang_data["nakshatra"],
            "yoga": panchang_data["yoga"],
            "karana": panchang_data["karana"],
            "vara": panchang_data["vara"]
        }
        
        # 4. CURRENT TRANSITS
        now = datetime.utcnow()
        transit_chart = Chart(
            date=now,
            latitude=request.birth_data.latitude,
            longitude=request.birth_data.longitude,
            timezone=request.birth_data.timezone
        )
        transit_data = transit_chart.get_all_chart_data()
        
        current_transits = {
            "calculation_time": now.isoformat(),
            "planets": transit_data["planets"],
            "aspects_to_natal": []  # Calculate aspects between transit and natal
        }
        
        # Build response
        response = {
            "tier": "free",
            "profile": {
                "name": request.birth_data.name,
                "birth_location": request.birth_data.location_name,
                "birth_datetime": request.birth_data.birth_datetime
            },
            "d1_chart": d1_chart,
            "current_dasha": current_dasha,
            "birth_panchang": birth_panchang,
            "current_transits": current_transits,
            "upgrade_info": _get_upgrade_info(),
            "metadata": {
                "api_version": "1.0.0",
                "module": "showcase",
                "tier": "free",
                "rate_limit": {
                    "limit": 100 if x_api_key else 10,
                    "remaining": remaining,
                    "window": "24 hours"
                },
                "timestamp": datetime.utcnow().isoformat()
            }
        }
        
        # Log for analytics
        logger.info(
            f"Showcase API: {request.birth_data.name} | "
            f"IP: {client_ip} | "
            f"Key: {'yes' if x_api_key else 'no'} | "
            f"Email: {request.email or 'none'}"
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Showcase API error: {e}")
        raise HTTPException(
            status_code=500,
            detail="Profile generation failed"
        )


@router.get("/limits")
async def get_limits(
    req: Request,
    x_api_key: Optional[str] = Header(None, alias="X-API-Key")
):
    """
    Check current rate limit status.
    
    Returns remaining requests for current 24-hour window.
    """
    client_ip = req.client.host
    
    if x_api_key:
        identifier = f"key:{x_api_key}"
        limit = 100
    else:
        identifier = f"ip:{client_ip}"
        limit = 10
    
    # Check without incrementing
    entry = rate_limiter.storage.get(identifier)
    
    if not entry:
        remaining = limit
    else:
        remaining = max(0, limit - entry["count"])
    
    return {
        "tier": "free",
        "limit": limit,
        "remaining": remaining,
        "identifier_type": "api_key" if x_api_key else "ip_address",
        "upgrade_for_unlimited": "https://github.com/nuwansamaranayake/jyotish-engine"
    }


@router.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "module": "showcase",
        "version": "1.0.0",
        "tier": "free",
        "features": [
            "d1_chart",
            "vimshottari_dasha",
            "birth_panchang",
            "current_transits"
        ]
    }
