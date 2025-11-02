"""
Database configuration and initialization for CommerceX.
"""
import os
from typing import Dict, List, Optional

from tortoise import Tortoise, connections
from tortoise.contrib.fastapi import register_tortoise

from commercex.core.config import settings


async def init_db(app=None, generate_schemas: bool = False) -> None:
    """Initialize database connection."""
    # Prefer settings.DATABASE_URL; fallback to env; default to SQLite
    db_url = settings.DATABASE_URL or os.getenv("DATABASE_URL", "sqlite://db.sqlite3")
    
    # Dynamically collect models from installed plugins
    models_modules = [
        "commercex.products.models",
        "commercex.orders.models", 
        "commercex.customers.models",
        "aerich.models",
    ]
    
    # Add models from installed plugins
    if settings.PLUGINS_ENABLED and settings.INSTALLED_PLUGINS:
        for plugin in settings.INSTALLED_PLUGINS:
            models_modules.append(f"{plugin}.models")
    
    db_config = {
        "connections": {"default": db_url},
        "apps": {
            "models": {
                "models": models_modules,
                "default_connection": "default",
            }
        },
    }
    
    if app:
        register_tortoise(
            app,
            config=db_config,
            generate_schemas=generate_schemas,
            add_exception_handlers=True,
        )
    else:
        await Tortoise.init(config=db_config)
        if generate_schemas:
            await Tortoise.generate_schemas()


async def close_db_connections() -> None:
    """Close database connections."""
    await connections.close_all()


def get_tortoise_config(db_url: Optional[str] = None) -> Dict:
    """Get Tortoise ORM configuration."""
    if not db_url:
        db_url = settings.DATABASE_URL or os.getenv("DATABASE_URL", "sqlite://db.sqlite3")
    
    models_modules = [
        "commercex.products.models",
        "commercex.orders.models",
        "commercex.customers.models",
        "aerich.models",
    ]
    
    # Add models from installed plugins
    if settings.PLUGINS_ENABLED and settings.INSTALLED_PLUGINS:
        for plugin in settings.INSTALLED_PLUGINS:
            models_modules.append(f"{plugin}.models")
    
    return {
        "connections": {"default": db_url},
        "apps": {
            "models": {
                "models": models_modules,
                "default_connection": "default",
            }
        },
    }