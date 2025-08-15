from pydantic import BaseModel, Field
from typing import Optional, List
from decimal import Decimal
from abc import ABC, abstractmethod


class ProductCategory(BaseModel):
    id: int
    name: str
    description: Optional[str] = None


class Product(BaseModel):
    id: int
    sku: str = Field(..., description="Stock Keeping Unit")
    name: str
    description: Optional[str] = None
    category_id: int
    stock: int = Field(..., ge=0, description="Stock quantity, must be non-negative")
    price: Decimal = Field(..., gt=0, description="Product price, must be positive")


class CreateProductCategoryCommand(BaseModel):
    name: str
    description: Optional[str] = None


class UpdateProductCategoryCommand(BaseModel):
    name: str
    description: Optional[str] = None


class CreateProductCommand(BaseModel):
    sku: str
    name: str
    description: Optional[str] = None
    category_id: int
    stock: int = Field(..., ge=0)
    price: Decimal = Field(..., gt=0)


class UpdateProductCommand(BaseModel):
    sku: str
    name: str
    description: Optional[str] = None
    category_id: int
    stock: int = Field(..., ge=0)
    price: Decimal = Field(..., gt=0)


class ProductWithCategory(BaseModel):
    id: int
    sku: str
    name: str
    description: Optional[str] = None
    category: ProductCategory
    stock: int
    price: Decimal


# CQRS Base Classes
class Command(BaseModel, ABC):
    """Base class for all commands (write operations)"""
    pass


class Query(BaseModel, ABC):
    """Base class for all queries (read operations)"""
    pass


# Query Models
class GetProductsQuery(Query):
    """Query to get all products"""
    pass


class GetProductByIdQuery(Query):
    product_id: int


class GetProductBySkuQuery(Query):
    sku: str


class GetProductsByCategoryQuery(Query):
    category_id: int


class GetProductsWithCategoriesQuery(Query):
    """Query to get all products with category details"""
    pass


class GetCategoriesQuery(Query):
    """Query to get all categories"""
    pass


class GetCategoryByIdQuery(Query):
    category_id: int


# Command Models (extending existing ones)
class CreateProductCategoryCommand(Command):
    name: str
    description: Optional[str] = None


class UpdateProductCategoryCommand(Command):
    name: str
    description: Optional[str] = None


class DeleteProductCategoryCommand(Command):
    category_id: int


class CreateProductCommand(Command):
    sku: str
    name: str
    description: Optional[str] = None
    category_id: int
    stock: int = Field(..., ge=0)
    price: Decimal = Field(..., gt=0)


class UpdateProductCommand(Command):
    sku: str
    name: str
    description: Optional[str] = None
    category_id: int
    stock: int = Field(..., ge=0)
    price: Decimal = Field(..., gt=0)


class DeleteProductCommand(Command):
    product_id: int


class UpdateProductStockCommand(Command):
    product_id: int
    new_stock: int = Field(..., ge=0)