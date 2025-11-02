"""
API module for CommerceX.

This module provides easy access to all API components in the CommerceX framework.
"""

from commercex.api.v1.api import api_router

# Export all API components
__all__ = [
    "api_router",
]