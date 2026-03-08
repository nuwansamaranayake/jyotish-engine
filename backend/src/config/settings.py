"""
Application Settings

Configuration management using Pydantic Settings with environment variable support.
"""

import os
from pathlib import Path
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application Info
    app_name: str = Field(default="Jyotish Engine", alias="APP_NAME")
    app_version: str = Field(default="1.0.0", alias="APP_VERSION")
    environment: str = Field(default="development", alias="ENVIRONMENT")
    debug: bool = Field(default=True, alias="DEBUG")
    api_v2_prefix: str = Field(default="/api/v2", alias="API_V2_PREFIX")

    # Server Configuration
    host: str = Field(default="0.0.0.0", alias="HOST")
    port: int = Field(default=8000, alias="PORT")
    workers: int = Field(default=4, alias="WORKERS")
    reload: bool = Field(default=True, alias="RELOAD")

    # Redis Configuration (optional — engine works without it)
    redis_host: str = Field(default="localhost", alias="REDIS_HOST")
    redis_port: int = Field(default=6379, alias="REDIS_PORT")
    redis_db: int = Field(default=0, alias="REDIS_DB")
    redis_password: str = Field(default="", alias="REDIS_PASSWORD")

    # Cache Settings
    cache_enabled: bool = Field(default=True, alias="CACHE_ENABLED")
    cache_ttl_chart: int = Field(default=86400, alias="CACHE_TTL_CHART")  # 24 hours
    cache_ttl_calculation: int = Field(default=3600, alias="CACHE_TTL_CALCULATION")  # 1 hour
    cache_ttl_panchanga: int = Field(default=1800, alias="CACHE_TTL_PANCHANGA")  # 30 minutes

    # Swiss Ephemeris Configuration
    ephemeris_path: str = Field(default="./data/ephemeris", alias="EPHEMERIS_PATH")
    default_ayanamsa: str = Field(default="LAHIRI", alias="DEFAULT_AYANAMSA")
    use_true_node: bool = Field(default=False, alias="USE_TRUE_NODE")  # False = Mean Node

    # Timezone Configuration
    default_timezone: str = Field(default="UTC", alias="DEFAULT_TIMEZONE")
    timezone_lookup_enabled: bool = Field(default=True, alias="TIMEZONE_LOOKUP_ENABLED")

    # API Security
    secret_key: str = Field(
        default="change_this_to_a_random_secret_key_minimum_32_characters",
        alias="SECRET_KEY",
    )
    algorithm: str = Field(default="HS256", alias="ALGORITHM")
    access_token_expire_minutes: int = Field(
        default=60, alias="ACCESS_TOKEN_EXPIRE_MINUTES"
    )

    # CORS Settings
    cors_origins: List[str] = Field(
        default=[
            "http://localhost:3000",
            "http://localhost:4200",
            "http://localhost:4201",
            "http://localhost:5173",
            "http://localhost:8000",
            "https://astroguru.cc",
            "https://www.astroguru.cc",
        ],
        alias="CORS_ORIGINS",
    )
    cors_allow_credentials: bool = Field(default=True, alias="CORS_ALLOW_CREDENTIALS")
    cors_allow_methods: List[str] = ["*"]
    cors_allow_headers: List[str] = ["*"]

    # Rate Limiting
    rate_limit_enabled: bool = Field(default=True, alias="RATE_LIMIT_ENABLED")
    rate_limit_requests: int = Field(default=100, alias="RATE_LIMIT_REQUESTS")
    rate_limit_window: int = Field(default=60, alias="RATE_LIMIT_WINDOW")  # seconds

    # Logging
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    log_format: str = Field(default="json", alias="LOG_FORMAT")  # json or text
    log_file: str = Field(default="logs/app.log", alias="LOG_FILE")

    # Feature Flags
    enable_hr_module: bool = Field(default=True, alias="ENABLE_HR_MODULE")
    enable_admin_endpoints: bool = Field(default=False, alias="ENABLE_ADMIN_ENDPOINTS")

    # External Services (Future)
    geocoding_api_key: str = Field(default="", alias="GEOCODING_API_KEY")
    timezone_api_key: str = Field(default="", alias="TIMEZONE_API_KEY")

    @field_validator("workers", mode="before")
    @classmethod
    def parse_workers(cls, v):
        """Handle empty-string WORKERS env var (e.g., from Docker entrypoint)."""
        if isinstance(v, str) and v.strip() == "":
            return 4  # default
        return v

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse CORS origins from comma-separated string, JSON string, or list."""
        import json
        
        if isinstance(v, str):
            # Handle empty string
            if not v.strip():
                return [
                    "http://localhost:3000",
                    "http://localhost:5173",
                    "http://localhost:8000"
                ]
            # Try to parse as JSON first (for docker-compose list format)
            if v.strip().startswith('['):
                try:
                    parsed = json.loads(v)
                    if isinstance(parsed, list):
                        return parsed
                except json.JSONDecodeError:
                    pass
            # Fall back to comma-separated
            return [origin.strip() for origin in v.split(",")]
        if isinstance(v, list):
            return v
        # Default value
        return [
            "http://localhost:3000",
            "http://localhost:5173",
            "http://localhost:8000"
        ]

    @property
    def redis_url(self) -> str:
        """Construct Redis URL."""
        if self.redis_password:
            return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/{self.redis_db}"
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"

    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment.lower() == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.environment.lower() == "development"
    
    def validate_production_config(self):
        """Validate that production environment has secure configuration."""
        if not self.is_production:
            return
        
        errors = []
        
        # Check for insecure defaults in production
        if "change_this" in self.secret_key.lower() or len(self.secret_key) < 32:
            errors.append("SECRET_KEY must be set to a secure random value (min 32 chars) in production")
        
        if self.debug:
            errors.append("DEBUG must be False in production")
        
        if "localhost" in str(self.cors_origins) and self.is_production:
            import sys
            print("WARNING: CORS includes localhost origins in production. This may be intentional for testing.", file=sys.stderr)
        
        if errors:
            error_msg = "Production configuration errors:\n" + "\n".join(f"  - {e}" for e in errors)
            raise ValueError(error_msg)

    def get_ephemeris_full_path(self) -> Path:
        """Get full path to ephemeris directory."""
        return Path(self.ephemeris_path).resolve()


# Global settings instance
settings = Settings()
