"""
Authentication Module

API key authentication and authorization for Vedic Astro Engine.
"""

from .api_keys import APIKeyAuth, api_key_auth, get_api_key, get_optional_api_key

__all__ = ["APIKeyAuth", "api_key_auth", "get_api_key", "get_optional_api_key"]
