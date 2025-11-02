"""
Product API endpoints.
"""
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from commercex.api.v1.schemas.products import (
    ProductCreate,
    ProductResponse,
    ProductUpdate,
    ProductList
)
from commercex.services.products import ProductService

router = APIRouter()


@router.get("/", response_model=ProductList)
async def list_products(
    skip: int = 0,
    limit: int = 100,
    category_id: Optional[int] = None,
    search: Optional[str] = None,
    sort_by: Optional[str] = None,
    product_service: ProductService = Depends(),
):
    """
    List all products with pagination, filtering, and sorting.
    """
    return await product_service.list_products(
        skip=skip, limit=limit, category_id=category_id, search=search, sort_by=sort_by
    )


@router.post("/", response_model=ProductResponse, status_code=201)
async def create_product(
    product: ProductCreate,
    product_service: ProductService = Depends(),
):
    """
    Create a new product.
    """
    return await product_service.create_product(product)


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int,
    product_service: ProductService = Depends(),
):
    """
    Get a product by ID.
    """
    product = await product_service.get_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int,
    product: ProductUpdate,
    product_service: ProductService = Depends(),
):
    """
    Update a product.
    """
    updated_product = await product_service.update_product(product_id, product)
    if not updated_product:
        raise HTTPException(status_code=404, detail="Product not found")
    return updated_product


@router.delete("/{product_id}", response_model=dict)
async def delete_product(
    product_id: int,
    product_service: ProductService = Depends(),
):
    """
    Delete a product.
    """
    deleted = await product_service.delete_product(product_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"success": True}