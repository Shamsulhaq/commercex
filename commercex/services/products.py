"""
Product service module for CommerceX.
"""
from typing import Dict, List, Optional, Union

from tortoise.expressions import Q
from tortoise.functions import Count

from commercex.products.models import Product, ProductVariant


class ProductService:
    """Service for product operations."""

    @staticmethod
    async def list_products(
        skip: int = 0,
        limit: int = 100,
        filters: Optional[Dict] = None,
        sort_by: str = "created_at",
        sort_desc: bool = False,
    ) -> Dict:
        """
        List products with pagination, filtering and sorting.
        
        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return
            filters: Dictionary of filters to apply
            sort_by: Field to sort by
            sort_desc: Sort in descending order if True
        
        Returns:
            Dictionary with products and total count
        """
        query = Product.all()
        
        # Apply filters
        if filters:
            filter_conditions = []
            
            if "category_id" in filters:
                filter_conditions.append(Q(category_id=filters["category_id"]))
            
            if "search" in filters and filters["search"]:
                search_term = filters["search"]
                filter_conditions.append(
                    Q(name__icontains=search_term) | 
                    Q(description__icontains=search_term) |
                    Q(sku__icontains=search_term)
                )
            
            if "price_min" in filters:
                filter_conditions.append(Q(base_price__gte=filters["price_min"]))
            
            if "price_max" in filters:
                filter_conditions.append(Q(base_price__lte=filters["price_max"]))
            
            if "is_active" in filters:
                filter_conditions.append(Q(is_active=filters["is_active"]))
                
            if filter_conditions:
                query = query.filter(Q(*filter_conditions, join_type="AND"))
        
        # Get total count
        total = await query.count()
        
        # Apply sorting
        sort_field = sort_by
        if sort_desc:
            sort_field = f"-{sort_field}"
        
        # Apply pagination and fetch products
        products = await query.order_by(sort_field).offset(skip).limit(limit).prefetch_related(
            "category", "variants", "images"
        )
        
        return {
            "items": products,
            "total": total,
            "skip": skip,
            "limit": limit,
        }
    
    @staticmethod
    async def create_product(product_data: Dict) -> Product:
        """
        Create a new product.
        
        Args:
            product_data: Product data
        
        Returns:
            Created product
        """
        # Extract nested data
        variants_data = product_data.pop("variants", [])
        images_data = product_data.pop("images", [])
        
        # Create product
        product = await Product.create(**product_data)
        
        # Create variants
        for variant_data in variants_data:
            await ProductVariant.create(**variant_data, product=product)
        
        # Create images (handled in a separate service)
        
        return await Product.get(id=product.id).prefetch_related("category", "variants", "images")
    
    @staticmethod
    async def get_product(product_id: int) -> Optional[Product]:
        """
        Get a product by ID.
        
        Args:
            product_id: Product ID
        
        Returns:
            Product or None if not found
        """
        return await Product.get_or_none(id=product_id).prefetch_related(
            "category", "variants", "images"
        )
    
    @staticmethod
    async def update_product(product_id: int, product_data: Dict) -> Optional[Product]:
        """
        Update a product.
        
        Args:
            product_id: Product ID
            product_data: Product data
        
        Returns:
            Updated product or None if not found
        """
        product = await Product.get_or_none(id=product_id)
        if not product:
            return None
        
        # Extract nested data
        variants_data = product_data.pop("variants", None)
        images_data = product_data.pop("images", None)
        
        # Update product fields
        for key, value in product_data.items():
            setattr(product, key, value)
        
        await product.save()
        
        # Update variants (simplified, in a real app would handle updates/deletes)
        if variants_data is not None:
            # Delete existing variants
            await ProductVariant.filter(product_id=product.id).delete()
            
            # Create new variants
            for variant_data in variants_data:
                await ProductVariant.create(**variant_data, product=product)
        
        # Update images (handled in a separate service)
        
        return await Product.get(id=product.id).prefetch_related("category", "variants", "images")
    
    @staticmethod
    async def delete_product(product_id: int) -> bool:
        """
        Delete a product.
        
        Args:
            product_id: Product ID
        
        Returns:
            True if deleted, False if not found
        """
        product = await Product.get_or_none(id=product_id)
        if not product:
            return False
        
        await product.delete()
        return True
from typing import Dict, List, Optional, Union

from tortoise.expressions import Q
from tortoise.functions import Count

from commercex.api.v1.schemas.products import ProductCreate, ProductUpdate
from commercex.products.models import Category, Product, ProductImage, ProductVariant


class ProductService:
    """Product service for business logic."""
    
    async def list_products(
        self,
        skip: int = 0,
        limit: int = 100,
        category_id: Optional[int] = None,
        search: Optional[str] = None,
        sort_by: Optional[str] = None,
    ) -> Dict:
        """List products with pagination, filtering, and sorting."""
        query = Product.filter(is_active=True)
        
        # Apply category filter
        if category_id:
            query = query.filter(categories__id=category_id)
        
        # Apply search filter
        if search:
            query = query.filter(
                Q(name__icontains=search) | 
                Q(description__icontains=search) |
                Q(sku__icontains=search)
            )
        
        # Apply sorting
        if sort_by:
            if sort_by.startswith("-"):
                query = query.order_by(sort_by)
            else:
                query = query.order_by(sort_by)
        else:
            query = query.order_by("-created_at")
        
        # Get total count
        total = await query.count()
        
        # Apply pagination
        query = query.offset(skip).limit(limit)
        
        # Prefetch related data
        products = await query.prefetch_related(
            "categories", "variants", "variants__attribute_values", "images"
        )
        
        # Calculate pagination info
        page = skip // limit + 1
        pages = (total + limit - 1) // limit
        
        # Format response
        items = []
        for product in products:
            product_dict = {
                "id": product.id,
                "name": product.name,
                "slug": product.slug,
                "description": product.description,
                "short_description": product.short_description,
                "price": product.price,
                "compare_at_price": product.compare_at_price,
                "cost_price": product.cost_price,
                "sku": product.sku,
                "barcode": product.barcode,
                "is_active": product.is_active,
                "is_featured": product.is_featured,
                "is_digital": product.is_digital,
                "meta_title": product.meta_title,
                "meta_description": product.meta_description,
                "meta_keywords": product.meta_keywords,
                "created_at": product.created_at.isoformat(),
                "updated_at": product.updated_at.isoformat(),
                "categories": [
                    {
                        "id": category.id,
                        "name": category.name,
                        "slug": category.slug,
                        "description": category.description,
                        "parent_id": category.parent_id,
                        "image": category.image,
                        "is_active": category.is_active,
                    }
                    for category in product.categories
                ],
                "variants": [
                    {
                        "id": variant.id,
                        "name": variant.name,
                        "price": variant.price,
                        "compare_at_price": variant.compare_at_price,
                        "sku": variant.sku,
                        "barcode": variant.barcode,
                        "is_active": variant.is_active,
                        "attribute_values": [
                            {
                                "id": value.id,
                                "attribute_id": value.attribute_id,
                                "attribute_name": value.attribute.name,
                                "value": value.value,
                            }
                            for value in variant.attribute_values
                        ],
                        "images": [
                            {
                                "id": image.id,
                                "image": image.image,
                                "alt_text": image.alt_text,
                                "is_primary": image.is_primary,
                                "sort_order": image.sort_order,
                            }
                            for image in variant.images
                        ],
                    }
                    for variant in product.variants
                ],
                "images": [
                    {
                        "id": image.id,
                        "image": image.image,
                        "alt_text": image.alt_text,
                        "is_primary": image.is_primary,
                        "sort_order": image.sort_order,
                    }
                    for image in product.images
                ],
            }
            items.append(product_dict)
        
        return {
            "items": items,
            "total": total,
            "page": page,
            "size": limit,
            "pages": pages,
        }
    
    async def create_product(self, product_data: ProductCreate) -> Dict:
        """Create a new product."""
        # Create product
        product = await Product.create(
            name=product_data.name,
            slug=product_data.slug,
            description=product_data.description,
            short_description=product_data.short_description,
            price=product_data.price,
            compare_at_price=product_data.compare_at_price,
            cost_price=product_data.cost_price,
            sku=product_data.sku,
            barcode=product_data.barcode,
            is_active=product_data.is_active,
            is_featured=product_data.is_featured,
            is_digital=product_data.is_digital,
            meta_title=product_data.meta_title,
            meta_description=product_data.meta_description,
            meta_keywords=product_data.meta_keywords,
        )
        
        # Add categories
        if product_data.category_ids:
            categories = await Category.filter(id__in=product_data.category_ids)
            await product.categories.add(*categories)
        
        # Refresh product with related data
        await product.fetch_related("categories")
        
        return {
            "id": product.id,
            "name": product.name,
            "slug": product.slug,
            "description": product.description,
            "short_description": product.short_description,
            "price": product.price,
            "compare_at_price": product.compare_at_price,
            "cost_price": product.cost_price,
            "sku": product.sku,
            "barcode": product.barcode,
            "is_active": product.is_active,
            "is_featured": product.is_featured,
            "is_digital": product.is_digital,
            "meta_title": product.meta_title,
            "meta_description": product.meta_description,
            "meta_keywords": product.meta_keywords,
            "created_at": product.created_at.isoformat(),
            "updated_at": product.updated_at.isoformat(),
            "categories": [
                {
                    "id": category.id,
                    "name": category.name,
                    "slug": category.slug,
                    "description": category.description,
                    "parent_id": category.parent_id,
                    "image": category.image,
                    "is_active": category.is_active,
                }
                for category in product.categories
            ],
            "variants": [],
            "images": [],
        }
    
    async def get_product(self, product_id: int) -> Optional[Dict]:
        """Get a product by ID."""
        product = await Product.filter(id=product_id).prefetch_related(
            "categories", "variants", "variants__attribute_values", "images"
        ).first()
        
        if not product:
            return None
        
        return {
            "id": product.id,
            "name": product.name,
            "slug": product.slug,
            "description": product.description,
            "short_description": product.short_description,
            "price": product.price,
            "compare_at_price": product.compare_at_price,
            "cost_price": product.cost_price,
            "sku": product.sku,
            "barcode": product.barcode,
            "is_active": product.is_active,
            "is_featured": product.is_featured,
            "is_digital": product.is_digital,
            "meta_title": product.meta_title,
            "meta_description": product.meta_description,
            "meta_keywords": product.meta_keywords,
            "created_at": product.created_at.isoformat(),
            "updated_at": product.updated_at.isoformat(),
            "categories": [
                {
                    "id": category.id,
                    "name": category.name,
                    "slug": category.slug,
                    "description": category.description,
                    "parent_id": category.parent_id,
                    "image": category.image,
                    "is_active": category.is_active,
                }
                for category in product.categories
            ],
            "variants": [
                {
                    "id": variant.id,
                    "name": variant.name,
                    "price": variant.price,
                    "compare_at_price": variant.compare_at_price,
                    "sku": variant.sku,
                    "barcode": variant.barcode,
                    "is_active": variant.is_active,
                    "attribute_values": [
                        {
                            "id": value.id,
                            "attribute_id": value.attribute_id,
                            "attribute_name": value.attribute.name,
                            "value": value.value,
                        }
                        for value in variant.attribute_values
                    ],
                    "images": [
                        {
                            "id": image.id,
                            "image": image.image,
                            "alt_text": image.alt_text,
                            "is_primary": image.is_primary,
                            "sort_order": image.sort_order,
                        }
                        for image in variant.images
                    ],
                }
                for variant in product.variants
            ],
            "images": [
                {
                    "id": image.id,
                    "image": image.image,
                    "alt_text": image.alt_text,
                    "is_primary": image.is_primary,
                    "sort_order": image.sort_order,
                }
                for image in product.images
            ],
        }
    
    async def update_product(self, product_id: int, product_data: ProductUpdate) -> Optional[Dict]:
        """Update a product."""
        product = await Product.filter(id=product_id).first()
        
        if not product:
            return None
        
        # Update product fields
        update_data = product_data.dict(exclude_unset=True)
        
        # Handle category IDs separately
        category_ids = update_data.pop("category_ids", None)
        
        # Update product fields
        for key, value in update_data.items():
            setattr(product, key, value)
        
        await product.save()
        
        # Update categories if provided
        if category_ids is not None:
            await product.categories.clear()
            if category_ids:
                categories = await Category.filter(id__in=category_ids)
                await product.categories.add(*categories)
        
        # Refresh product with related data
        await product.fetch_related("categories", "variants", "variants__attribute_values", "images")
        
        return {
            "id": product.id,
            "name": product.name,
            "slug": product.slug,
            "description": product.description,
            "short_description": product.short_description,
            "price": product.price,
            "compare_at_price": product.compare_at_price,
            "cost_price": product.cost_price,
            "sku": product.sku,
            "barcode": product.barcode,
            "is_active": product.is_active,
            "is_featured": product.is_featured,
            "is_digital": product.is_digital,
            "meta_title": product.meta_title,
            "meta_description": product.meta_description,
            "meta_keywords": product.meta_keywords,
            "created_at": product.created_at.isoformat(),
            "updated_at": product.updated_at.isoformat(),
            "categories": [
                {
                    "id": category.id,
                    "name": category.name,
                    "slug": category.slug,
                    "description": category.description,
                    "parent_id": category.parent_id,
                    "image": category.image,
                    "is_active": category.is_active,
                }
                for category in product.categories
            ],
            "variants": [
                {
                    "id": variant.id,
                    "name": variant.name,
                    "price": variant.price,
                    "compare_at_price": variant.compare_at_price,
                    "sku": variant.sku,
                    "barcode": variant.barcode,
                    "is_active": variant.is_active,
                    "attribute_values": [
                        {
                            "id": value.id,
                            "attribute_id": value.attribute_id,
                            "attribute_name": value.attribute.name,
                            "value": value.value,
                        }
                        for value in variant.attribute_values
                    ],
                    "images": [
                        {
                            "id": image.id,
                            "image": image.image,
                            "alt_text": image.alt_text,
                            "is_primary": image.is_primary,
                            "sort_order": image.sort_order,
                        }
                        for image in variant.images
                    ],
                }
                for variant in product.variants
            ],
            "images": [
                {
                    "id": image.id,
                    "image": image.image,
                    "alt_text": image.alt_text,
                    "is_primary": image.is_primary,
                    "sort_order": image.sort_order,
                }
                for image in product.images
            ],
        }
    
    async def delete_product(self, product_id: int) -> bool:
        """Delete a product."""
        product = await Product.filter(id=product_id).first()
        
        if not product:
            return False
        
        await product.delete()
        return True