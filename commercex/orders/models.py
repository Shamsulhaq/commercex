"""
Order models for CommerceX.
"""
from enum import Enum
from typing import List, Optional

from tortoise import fields
from tortoise.models import Model


class OrderStatus(str, Enum):
    """Order status enum."""
    
    DRAFT = "draft"
    PENDING = "pending"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class PaymentStatus(str, Enum):
    """Payment status enum."""
    
    PENDING = "pending"
    AUTHORIZED = "authorized"
    PAID = "paid"
    PARTIALLY_PAID = "partially_paid"
    REFUNDED = "refunded"
    PARTIALLY_REFUNDED = "partially_refunded"
    FAILED = "failed"


class Order(Model):
    """Order model."""
    
    id = fields.IntField(pk=True)
    order_number = fields.CharField(max_length=50, unique=True)
    
    customer = fields.ForeignKeyField(
        "models.Customer", related_name="orders", null=True
    )
    
    status = fields.CharEnumField(OrderStatus, default=OrderStatus.DRAFT)
    payment_status = fields.CharEnumField(PaymentStatus, default=PaymentStatus.PENDING)
    
    subtotal = fields.DecimalField(max_digits=10, decimal_places=2)
    shipping_amount = fields.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax_amount = fields.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_amount = fields.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = fields.DecimalField(max_digits=10, decimal_places=2)
    
    shipping_address = fields.ForeignKeyField(
        "models.Address", related_name="shipping_orders", null=True
    )
    billing_address = fields.ForeignKeyField(
        "models.Address", related_name="billing_orders", null=True
    )
    
    notes = fields.TextField(null=True)
    
    # Tenant field for multi-tenant support
    tenant_id = fields.IntField(null=True)
    
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    class Meta:
        table = "orders"
    
    def __str__(self):
        return self.order_number


class OrderItem(Model):
    """Order item model."""
    
    id = fields.IntField(pk=True)
    order = fields.ForeignKeyField(
        "models.Order", related_name="items"
    )
    
    product = fields.ForeignKeyField(
        "models.Product", related_name="order_items", null=True
    )
    product_variant = fields.ForeignKeyField(
        "models.ProductVariant", related_name="order_items", null=True
    )
    
    name = fields.CharField(max_length=255)
    sku = fields.CharField(max_length=100, null=True)
    
    quantity = fields.IntField()
    unit_price = fields.DecimalField(max_digits=10, decimal_places=2)
    subtotal = fields.DecimalField(max_digits=10, decimal_places=2)
    
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    class Meta:
        table = "order_items"
    
    def __str__(self):
        return f"{self.name} x {self.quantity}"


class Cart(Model):
    """Shopping cart model."""
    
    id = fields.IntField(pk=True)
    session_id = fields.CharField(max_length=100, unique=True)
    
    customer = fields.ForeignKeyField(
        "models.Customer", related_name="carts", null=True
    )
    
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    # Tenant field for multi-tenant support
    tenant_id = fields.IntField(null=True)
    
    class Meta:
        table = "carts"
    
    def __str__(self):
        return f"Cart {self.id}"


class CartItem(Model):
    """Shopping cart item model."""
    
    id = fields.IntField(pk=True)
    cart = fields.ForeignKeyField(
        "models.Cart", related_name="items"
    )
    
    product = fields.ForeignKeyField(
        "models.Product", related_name="cart_items", null=True
    )
    product_variant = fields.ForeignKeyField(
        "models.ProductVariant", related_name="cart_items", null=True
    )
    
    quantity = fields.IntField()
    
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    class Meta:
        table = "cart_items"
    
    def __str__(self):
        product_name = self.product.name if self.product else self.product_variant.product.name
        return f"{product_name} x {self.quantity}"