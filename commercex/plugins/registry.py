"""
Plugin registry system for CommerceX.
"""
import importlib
import logging
from typing import Any, Dict, List, Optional, Type

from fastapi import FastAPI

from commercex.core.config import PluginConfig, settings

logger = logging.getLogger(__name__)

# Global registry of plugins
_plugins: Dict[str, PluginConfig] = {}


def register_plugin(plugin_config: PluginConfig) -> None:
    """Register a plugin in the global registry."""
    if plugin_config.name in _plugins:
        logger.warning(f"Plugin {plugin_config.name} already registered, overwriting")
    
    _plugins[plugin_config.name] = plugin_config
    logger.info(f"Registered plugin: {plugin_config.name} v{plugin_config.version}")


def get_plugin(name: str) -> Optional[PluginConfig]:
    """Get a plugin by name."""
    return _plugins.get(name)


def get_all_plugins() -> Dict[str, PluginConfig]:
    """Get all registered plugins."""
    return _plugins


def load_plugins(app: FastAPI) -> None:
    """Load all installed plugins."""
    if not settings.PLUGINS_ENABLED:
        logger.info("Plugin system disabled")
        return
    
    if not settings.INSTALLED_PLUGINS:
        logger.info("No plugins installed")
        return
    
    for plugin_name in settings.INSTALLED_PLUGINS:
        try:
            # Import plugin module
            plugin_module = importlib.import_module(plugin_name)
            
            # Get plugin config
            plugin_config = getattr(plugin_module, "plugin_config", None)
            if not plugin_config:
                logger.warning(f"Plugin {plugin_name} has no plugin_config")
                continue
            
            # Register plugin
            register_plugin(plugin_config)
            
            # Register plugin routes
            if hasattr(plugin_config, "routes") and plugin_config.routes:
                for route in plugin_config.routes:
                    app.include_router(route)
            
            # Register plugin middleware
            if hasattr(plugin_config, "middleware") and plugin_config.middleware:
                for middleware in plugin_config.middleware:
                    app.add_middleware(middleware)
            
            logger.info(f"Loaded plugin: {plugin_config.name} v{plugin_config.version}")
        except Exception as e:
            logger.error(f"Failed to load plugin {plugin_name}: {e}")


class PluginHook:
    """Plugin hook system."""
    
    def __init__(self, name: str):
        self.name = name
        self.callbacks = []
    
    def register(self, callback: callable):
        """Register a callback for this hook."""
        self.callbacks.append(callback)
        return callback
    
    async def execute(self, *args, **kwargs):
        """Execute all callbacks for this hook."""
        results = []
        for callback in self.callbacks:
            try:
                result = callback(*args, **kwargs)
                if hasattr(result, "__await__"):
                    result = await result
                results.append(result)
            except Exception as e:
                logger.error(f"Error executing hook {self.name}: {e}")
        return results


# Global registry of hooks
_hooks: Dict[str, PluginHook] = {}


def get_hook(name: str) -> PluginHook:
    """Get or create a hook by name."""
    if name not in _hooks:
        _hooks[name] = PluginHook(name)
    return _hooks[name]


def register_hook(name: str, callback: callable) -> callable:
    """Register a callback for a hook."""
    hook = get_hook(name)
    return hook.register(callback)


async def execute_hook(name: str, *args, **kwargs) -> List[Any]:
    """Execute a hook with arguments."""
    hook = get_hook(name)
    return await hook.execute(*args, **kwargs)