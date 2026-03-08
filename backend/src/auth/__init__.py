"""
Authentication Module — Disabled for Open Source

All endpoints are open. The dependency functions are retained as no-ops.
"""

from .api_keys import get_api_key, get_optional_api_key, require_admin_key

__all__ = ["get_api_key", "get_optional_api_key", "require_admin_key"]
