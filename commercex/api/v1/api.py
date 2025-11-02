"""
API router for CommerceX.
"""
from fastapi import APIRouter

from commercex.api.v1.endpoints import (
    auth,
    products,
)

api_router = APIRouter()

# Include all API endpoints
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(products.router, prefix="/products", tags=["products"])