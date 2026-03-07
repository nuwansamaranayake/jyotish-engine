"""
API Key Authentication System — Stateless

Environment-based API key validation for Jyotish Engine.
No database required. Keys are validated against environment variables.

Features:
- Two-tier key system: JE_ADMIN_ and JE_CLIENT_ prefixes
- Per-key rate limiting (in-memory)
- Configurable via VALID_API_KEYS env var or hardcoded dev key

Security:
- Admin keys (JE_ADMIN_) have full access
- Client keys (JE_CLIENT_) have restricted access
- Dev key auto-enabled in non-production environments
"""

import hashlib
import os
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

from fastapi import Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader

from src.config.settings import settings


# Security scheme - looks for X-API-Key header
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

# Dev key for local development (always accepted in non-production)
_DEV_KEY = "JE_ADMIN_dev_key_2026"


def _load_valid_keys() -> Dict[str, Dict[str, Any]]:
    """
    Load valid API keys from environment.

    VALID_API_KEYS format: comma-separated keys.
    Each key's tier is inferred from its prefix.
    """
    keys: Dict[str, Dict[str, Any]] = {}

    # Always include dev key in non-production
    if not settings.is_production:
        keys[_DEV_KEY] = {
            "name": "Development Key",
            "tier": "admin",
            "rate_limit": 100000,
            "is_admin": True,
        }

    # Load from environment
    raw = os.environ.get("VALID_API_KEYS", "")
    for key in raw.split(","):
        key = key.strip()
        if not key:
            continue
        is_admin = key.startswith("JE_ADMIN_")
        keys[key] = {
            "name": f"{'Admin' if is_admin else 'Client'} Key",
            "tier": "admin" if is_admin else "client",
            "rate_limit": 100000 if is_admin else 1000,
            "is_admin": is_admin,
        }

    return keys


# Loaded once at import time; reload on settings change is not needed
# for a stateless computation service.
_VALID_KEYS = _load_valid_keys()


class APIKeyAuth:
    """Stateless API key authentication with in-memory rate limiting."""

    def __init__(self):
        self.rate_limits: Dict[str, list] = {}

    @staticmethod
    def generate_api_key(tier: str = "free") -> tuple[str, str]:
        """Generate new API key. Returns (raw_key, sha256_hash)."""
        prefix = "JE_ADMIN_" if tier.lower() == "admin" else "JE_CLIENT_"
        random_part = secrets.token_urlsafe(32)
        api_key = f"{prefix}{random_part}"
        hashed_key = hashlib.sha256(api_key.encode()).hexdigest()
        return api_key, hashed_key

    def validate_api_key(self, api_key: str) -> Optional[Dict[str, Any]]:
        """Validate API key against known keys. No DB needed."""
        if not api_key:
            return None

        key_info = _VALID_KEYS.get(api_key)
        if key_info is None:
            return None

        key_id = hashlib.sha256(api_key.encode()).hexdigest()[:16]
        return {
            "key_id": key_id,
            "name": key_info["name"],
            "tier": key_info["tier"],
            "rate_limit": key_info["rate_limit"],
            "is_admin": key_info["is_admin"],
        }

    def check_rate_limit(self, key_id: str, limit_per_hour: int) -> bool:
        """In-memory sliding window rate limiter."""
        now = datetime.now(timezone.utc)
        hour_ago = now - timedelta(hours=1)

        if key_id not in self.rate_limits:
            self.rate_limits[key_id] = []

        # Prune expired entries
        self.rate_limits[key_id] = [
            ts for ts in self.rate_limits[key_id] if ts > hour_ago
        ]

        if len(self.rate_limits[key_id]) >= limit_per_hour:
            return False

        self.rate_limits[key_id].append(now)
        return True


# Global instance
api_key_auth = APIKeyAuth()


async def get_api_key(
    api_key: str = Security(api_key_header),
) -> Dict[str, Any]:
    """
    FastAPI dependency — validates API key (stateless).

    Raises:
        HTTPException: 401 if invalid, 429 if rate-limited
    """
    key_info = api_key_auth.validate_api_key(api_key)

    if not key_info:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired API key",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    if not api_key_auth.check_rate_limit(key_info["key_id"], key_info["rate_limit"]):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded: {key_info['rate_limit']} requests/hour.",
        )

    return key_info


async def get_optional_api_key(
    api_key: Optional[str] = Security(api_key_header),
) -> Optional[Dict[str, Any]]:
    """Optional API key dependency — doesn't fail if missing."""
    if not api_key:
        return None

    key_info = api_key_auth.validate_api_key(api_key)
    if not key_info:
        return None

    if not api_key_auth.check_rate_limit(key_info["key_id"], key_info["rate_limit"]):
        return None

    return key_info


async def require_admin_key(
    key_info: dict = Depends(get_api_key),
) -> dict:
    """Require admin-tier API key (JE_ADMIN_ prefix)."""
    if not key_info.get("is_admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required. Only JE_ADMIN_ keys can access this endpoint.",
        )
    return key_info
