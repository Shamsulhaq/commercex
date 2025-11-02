"""
Customer models for CommerceX.
"""
from typing import List, Optional

from tortoise import fields
from tortoise.models import Model


class Customer(Model):
    """Customer model for e-commerce users."""
    
    id = fields.IntField(pk=True)
    email = fields.CharField(max_length=255, unique=True)
    password_hash = fields.CharField(max_length=255)
    
    first_name = fields.CharField(max_length=100, null=True)
    last_name = fields.CharField(max_length=100, null=True)
    phone = fields.CharField(max_length=50, null=True)
    
    is_active = fields.BooleanField(default=True)
    is_verified = fields.BooleanField(default=False)
    
    # Tenant field for multi-tenant support
    tenant_id = fields.IntField(null=True)
    
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    last_login = fields.DatetimeField(null=True)
    
    class Meta:
        table = "customers"
    
    def __str__(self):
        return self.email


class Address(Model):
    """Customer address model."""
    
    id = fields.IntField(pk=True)
    customer = fields.ForeignKeyField(
        "models.Customer", related_name="addresses"
    )
    
    address_line1 = fields.CharField(max_length=255)
    address_line2 = fields.CharField(max_length=255, null=True)
    city = fields.CharField(max_length=100)
    state = fields.CharField(max_length=100, null=True)
    postal_code = fields.CharField(max_length=20)
    country = fields.CharField(max_length=100)
    
    is_default_shipping = fields.BooleanField(default=False)
    is_default_billing = fields.BooleanField(default=False)
    
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    class Meta:
        table = "addresses"
    
    def __str__(self):
        return f"{self.address_line1}, {self.city}, {self.country}"


class CustomerGroup(Model):
    """Customer group model for segmentation."""
    
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=100)
    description = fields.TextField(null=True)
    
    # Tenant field for multi-tenant support
    tenant_id = fields.IntField(null=True)
    
    customers = fields.ManyToManyField(
        "models.Customer", related_name="groups", through="customer_groups"
    )
    
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    class Meta:
        table = "customer_groups"
    
    def __str__(self):
        return self.name