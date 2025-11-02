"""
Product models for CommerceX.
"""
from typing import List, Optional

from tortoise import fields
from tortoise.models import Model


class Category(Model):
    """Product category model."""
    
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=100)
    slug = fields.CharField(max_length=100, unique=True)
    description = fields.TextField(null=True)
    parent = fields.ForeignKeyField(
        "models.Category", related_name="children", null=True
    )
    image = fields.CharField(max_length=255, null=True)
    is_active = fields.BooleanField(default=True)
    
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    class Meta:
        table = "categories"
    
    def __str__(self):
        return self.name


class ProductAttribute(Model):
    """Product attribute model (e.g., color, size)."""
    
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=100)
    code = fields.CharField(max_length=50, unique=True)
    
    class Meta:
        table = "product_attributes"
    
    def __str__(self):
        return self.name


class ProductAttributeValue(Model):
    """Product attribute value model (e.g., red, XL)."""
    
    id = fields.IntField(pk=True)
    attribute = fields.ForeignKeyField(
        "models.ProductAttribute", related_name="values"
    )
    value = fields.CharField(max_length=100)
    
    class Meta:
        table = "product_attribute_values"
    
    def __str__(self):
        return f"{self.attribute.name}: {self.value}"


class Product(Model):
    """Product model."""
    
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=255)
    slug = fields.CharField(max_length=255, unique=True)
    description = fields.TextField(null=True)
    short_description = fields.TextField(null=True)
    
    price = fields.DecimalField(max_digits=10, decimal_places=2)
    compare_at_price = fields.DecimalField(max_digits=10, decimal_places=2, null=True)
    cost_price = fields.DecimalField(max_digits=10, decimal_places=2, null=True)
    
    sku = fields.CharField(max_length=100, unique=True, null=True)
    barcode = fields.CharField(max_length=100, null=True)
    
    is_active = fields.BooleanField(default=True)
    is_featured = fields.BooleanField(default=False)
    is_digital = fields.BooleanField(default=False)
    
    categories = fields.ManyToManyField(
        "models.Category", related_name="products", through="product_categories"
    )
    
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    # SEO fields
    meta_title = fields.CharField(max_length=255, null=True)
    meta_description = fields.TextField(null=True)
    meta_keywords = fields.CharField(max_length=255, null=True)
    
    # Tenant field for multi-tenant support
    tenant_id = fields.IntField(null=True)
    
    class Meta:
        table = "products"
    
    def __str__(self):
        return self.name


class ProductVariant(Model):
    """Product variant model (e.g., Red T-shirt size XL)."""
    
    id = fields.IntField(pk=True)
    product = fields.ForeignKeyField(
        "models.Product", related_name="variants"
    )
    name = fields.CharField(max_length=255, null=True)
    
    price = fields.DecimalField(max_digits=10, decimal_places=2, null=True)
    compare_at_price = fields.DecimalField(max_digits=10, decimal_places=2, null=True)
    cost_price = fields.DecimalField(max_digits=10, decimal_places=2, null=True)
    
    sku = fields.CharField(max_length=100, unique=True, null=True)
    barcode = fields.CharField(max_length=100, null=True)
    
    is_active = fields.BooleanField(default=True)
    
    attribute_values = fields.ManyToManyField(
        "models.ProductAttributeValue", 
        related_name="variants",
        through="product_variant_attribute_values"
    )
    
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    class Meta:
        table = "product_variants"
    
    def __str__(self):
        return f"{self.product.name} - {self.name}"


class ProductImage(Model):
    """Product image model."""
    
    id = fields.IntField(pk=True)
    product = fields.ForeignKeyField(
        "models.Product", related_name="images"
    )
    variant = fields.ForeignKeyField(
        "models.ProductVariant", related_name="images", null=True
    )
    
    image = fields.CharField(max_length=255)
    alt_text = fields.CharField(max_length=255, null=True)
    is_primary = fields.BooleanField(default=False)
    sort_order = fields.IntField(default=0)
    
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    class Meta:
        table = "product_images"
    
    def __str__(self):
        return f"Image for {self.product.name}"


class Inventory(Model):
    """Inventory model for tracking stock levels."""
    
    id = fields.IntField(pk=True)
    product = fields.ForeignKeyField(
        "models.Product", related_name="inventory", null=True
    )
    variant = fields.ForeignKeyField(
        "models.ProductVariant", related_name="inventory", null=True
    )
    
    warehouse = fields.ForeignKeyField(
        "models.Warehouse", related_name="inventory"
    )
    
    quantity = fields.IntField(default=0)
    reserved_quantity = fields.IntField(default=0)
    
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    class Meta:
        table = "inventory"
    
    def __str__(self):
        product_name = self.product.name if self.product else self.variant.product.name
        return f"Inventory for {product_name} at {self.warehouse.name}"


class Warehouse(Model):
    """Warehouse model for multi-warehouse support."""
    
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=100)
    code = fields.CharField(max_length=50, unique=True)
    
    address_line1 = fields.CharField(max_length=255, null=True)
    address_line2 = fields.CharField(max_length=255, null=True)
    city = fields.CharField(max_length=100, null=True)
    state = fields.CharField(max_length=100, null=True)
    postal_code = fields.CharField(max_length=20, null=True)
    country = fields.CharField(max_length=100, null=True)
    
    is_active = fields.BooleanField(default=True)
    is_default = fields.BooleanField(default=False)
    
    # Tenant field for multi-tenant support
    tenant_id = fields.IntField(null=True)
    
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    class Meta:
        table = "warehouses"
    
    def __str__(self):
        return self.name