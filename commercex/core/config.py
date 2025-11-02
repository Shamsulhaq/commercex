"""
Configuration settings for CommerceX framework.
"""
import os
from functools import lru_cache
from typing import Any, Dict, List, Optional, Union

from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    
    PROJECT_NAME: str = "CommerceX"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "development_secret_key")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    
    # CORS
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = []

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)
    
    # Database
    # Accept any DSN string to support SQLite by default and Postgres optionally
    DATABASE_URL: Optional[str] = os.getenv("DATABASE_URL", "sqlite://db.sqlite3")
    DATABASE_SCHEMA: Optional[str] = None
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Search
    SEARCH_ENGINE: str = "meilisearch"  # Options: meilisearch, elasticsearch
    SEARCH_URL: str = "http://localhost:7700"
    SEARCH_API_KEY: Optional[str] = None
    
    # Plugin system
    PLUGINS_ENABLED: bool = True
    INSTALLED_PLUGINS: List[str] = []
    
    # Tenant settings
    MULTI_TENANT_ENABLED: bool = False
    TENANT_MODEL: str = "commercex.tenants.models.Tenant"
    
    # Event bus
    EVENT_BUS_ENABLED: bool = True
    EVENT_BUS_BACKEND: str = "redis"  # Options: redis, kafka
    
    # AI features
    AI_ENABLED: bool = False
    AI_RECOMMENDATION_MODEL: str = "collaborative-filtering"
    
    # Payment providers
    STRIPE_API_KEY: Optional[str] = None
    PAYPAL_CLIENT_ID: Optional[str] = None
    PAYPAL_CLIENT_SECRET: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Global settings instance
settings = get_settings()


class PluginConfig:
    """Base configuration for plugins."""
    
    name: str
    version: str
    description: str
    author: str
    dependencies: List[str] = []
    
    # Plugin hooks
    hooks: Dict[str, Any] = {}
    
    # Plugin routes
    routes: List[Any] = []
    
    # Plugin models
    models: List[Any] = []
    
    # Plugin services
    services: Dict[str, Any] = {}
    
    # Plugin middleware
    middleware: List[Any] = []
    
    # Plugin settings
    settings: Dict[str, Any] = {}