"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Central settings for the LIMS application.

    Attributes:
        database_url: Async PostgreSQL connection URL.
        database_echo: Whether to echo SQL statements for debugging.
        secret_key: JWT signing key.
        access_token_expire_minutes: Lifetime of access tokens in minutes.
        algorithm: JWT signing algorithm.
        audit_signing_key: HMAC-SHA256 key for audit event integrity.
        audit_genesis_hash: Initial hash for the audit chain.
        log_level: Application log level.
        log_format: Log output format (e.g. ``"json"``).
        app_name: Display name of the application.
        app_version: Semantic version string.
        debug: Enable debug mode.
    """
    # Database
    database_url: str = Field(
        default="postgresql+asyncpg://lims:lims@localhost:5432/lims",
        description="Async PostgreSQL connection URL"
    )
    database_echo: bool = False
    
    # Auth
    secret_key: str = Field(default="CHANGE-ME-IN-PRODUCTION", description="JWT signing key")
    access_token_expire_minutes: int = 480
    algorithm: str = "HS256"
    
    # Audit
    audit_signing_key: str = Field(default="CHANGE-ME-AUDIT-KEY", description="HMAC-SHA256 key for audit events")
    audit_genesis_hash: str = "0" * 64
    
    # Logging
    log_level: str = "INFO"
    log_format: str = "json"
    
    # App
    app_name: str = "LIMS"
    app_version: str = "0.1.0"
    debug: bool = False
    
    model_config = {"env_prefix": "LIMS_", "env_file": ".env", "case_sensitive": False}

settings = Settings()
