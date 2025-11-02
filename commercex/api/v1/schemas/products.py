"""
Product schemas for API requests and responses.
"""
from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel, Field


class CategoryBase(BaseModel):
    """Base category schema."""
    
    name: str
    slug: str
    description: Optional[str] = None


class CategoryResponse(CategoryBase):
    """Category response schema."""
    
    id: int
    parent_id: Optional[int] = None
    image: Optional[str] = None
    is_active: bool = True


class ProductAttributeResponse(BaseModel):
    """Product attribute response schema."""
    
    id: int
    name: str
    code: str


class ProductAttributeValueResponse(BaseModel):
    """Product attribute value response schema."""
    
    id: int
    attribute_id: int
    attribute_name: str
    value: str


class ProductImageResponse(BaseModel):
    """Product image response schema."""
    
    id: int
    image: str
    alt_text: Optional[str] = None
    is_primary: bool = False
    sort_order: int = 0


class ProductVariantResponse(BaseModel):
    """Product variant response schema."""
    
    id: int
    name: Optional[str] = None
    price: Optional[Decimal] = None
    compare_at_price: Optional[Decimal] = None
    sku: Optional[str] = None
    barcode: Optional[str] = None
    is_active: bool = True
    attribute_values: List[ProductAttributeValueResponse] = []
    images: List[ProductImageResponse] = []


class ProductBase(BaseModel):
    """Base product schema."""
    
    name: str
    slug: str
    description: Optional[str] = None
    short_description: Optional[str] = None
    price: Decimal
    compare_at_price: Optional[Decimal] = None
    cost_price: Optional[Decimal] = None
    sku: Optional[str] = None
    barcode: Optional[str] = None
    is_active: bool = True
    is_featured: bool = False
    is_digital: bool = False
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None
    meta_keywords: Optional[str] = None


class ProductCreate(ProductBase):
    """Product creation schema."""
    
    category_ids: List[int] = []


class ProductUpdate(ProductBase):
    """Product update schema."""
    
    name: Optional[str] = None
    slug: Optional[str] = None
    category_ids: Optional[List[int]] = None


class ProductResponse(ProductBase):
    """Product response schema."""
    
    id: int
    categories: List[CategoryResponse] = []
    variants: List[ProductVariantResponse] = []
    images: List[ProductImageResponse] = []
    created_at: str
    updated_at: str


class ProductList(BaseModel):
    """Product list response schema."""
    
    items: List[ProductResponse]
    total: int
    page: int
    size: int
    pages: int