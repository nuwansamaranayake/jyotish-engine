"""
API Key Authentication — Disabled for Open Source

Jyotish Engine is a public, open-source calculation engine.
All endpoints are open — no API key required.

The dependency functions are retained as no-ops so existing
endpoint signatures don't need to change.
"""

from typing import Any, Dict, Optional

from fastapi import Security
from fastapi.security import APIKeyHeader


# Security scheme kept for OpenAPI docs (optional header)
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

# Default key info returned for all requests
_PUBLIC_KEY_INFO: Dict[str, Any] = {
    "key_id": "public",
    "name": "Public Access",
    "tier": "admin",
    "rate_limit": 100000,
    "is_admin": True,
}


async def get_api_key(
    api_key: Optional[str] = Security(api_key_header),
) -> Dict[str, Any]:
    """
    FastAPI dependency — always grants access (open API).

    Retained so endpoint function signatures don't need to change.
    """
    return _PUBLIC_KEY_INFO


async def get_optional_api_key(
    api_key: Optional[str] = Security(api_key_header),
) -> Optional[Dict[str, Any]]:
    """Optional API key dependency — always returns public access."""
    return _PUBLIC_KEY_INFO


async def require_admin_key(
    api_key: Optional[str] = Security(api_key_header),
) -> Dict[str, Any]:
    """Admin key dependency — always grants access (open API)."""
    return _PUBLIC_KEY_INFO
