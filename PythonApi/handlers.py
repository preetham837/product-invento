from typing import List, Optional
from models import *
from database import db


# Command Handlers
class CreateProductCommandHandler:
    async def handle(self, command: CreateProductCommand) -> int:
        result = db.create_product(
            command.sku,
            command.name,
            command.description,
            command.category_id,
            command.stock,
            command.price
        )
        if not result:
            # Check specific error conditions
            if not db.get_category_by_id(command.category_id):
                raise ValueError("Category not found")
            if db.get_product_by_sku(command.sku):
                raise ValueError("Product with this SKU already exists")
            raise ValueError("Failed to create product")
        return result


class UpdateProductCommandHandler:
    async def handle(self, command: UpdateProductCommand, product_id: int) -> bool:
        success = db.update_product(
            product_id,
            command.sku,
            command.name,
            command.description,
            command.category_id,
            command.stock,
            command.price
        )
        if not success:
            if not db.get_product_by_id(product_id):
                raise ValueError("Product not found")
            if not db.get_category_by_id(command.category_id):
                raise ValueError("Category not found")
            existing_product = db.get_product_by_sku(command.sku)
            if existing_product and existing_product.id != product_id:
                raise ValueError("Product with this SKU already exists")
            raise ValueError("Failed to update product")
        return success


class DeleteProductCommandHandler:
    async def handle(self, command: DeleteProductCommand) -> bool:
        success = db.delete_product(command.product_id)
        if not success:
            raise ValueError("Product not found")
        return success


class UpdateProductStockCommandHandler:
    async def handle(self, command: UpdateProductStockCommand) -> bool:
        success = db.update_product_stock(command.product_id, command.new_stock)
        if not success:
            raise ValueError("Product not found")
        return success


class CreateProductCategoryCommandHandler:
    async def handle(self, command: CreateProductCategoryCommand) -> int:
        return db.create_category(command.name, command.description)


class UpdateProductCategoryCommandHandler:
    async def handle(self, command: UpdateProductCategoryCommand, category_id: int) -> bool:
        success = db.update_category(category_id, command.name, command.description)
        if not success:
            raise ValueError("Category not found")
        return success


class DeleteProductCategoryCommandHandler:
    async def handle(self, command: DeleteProductCategoryCommand) -> bool:
        success = db.delete_category(command.category_id)
        if not success:
            if not db.get_category_by_id(command.category_id):
                raise ValueError("Category not found")
            else:
                raise ValueError("Cannot delete category with existing products")
        return success


# Query Handlers
class GetProductsQueryHandler:
    async def handle(self, query: GetProductsQuery) -> List[Product]:
        return db.get_all_products()


class GetProductByIdQueryHandler:
    async def handle(self, query: GetProductByIdQuery) -> Product:
        product = db.get_product_by_id(query.product_id)
        if not product:
            raise ValueError("Product not found")
        return product


class GetProductBySkuQueryHandler:
    async def handle(self, query: GetProductBySkuQuery) -> Product:
        product = db.get_product_by_sku(query.sku)
        if not product:
            raise ValueError("Product not found")
        return product


class GetProductsByCategoryQueryHandler:
    async def handle(self, query: GetProductsByCategoryQuery) -> List[Product]:
        if not db.get_category_by_id(query.category_id):
            raise ValueError("Category not found")
        return db.get_products_by_category(query.category_id)


class GetProductsWithCategoriesQueryHandler:
    async def handle(self, query: GetProductsWithCategoriesQuery) -> List[ProductWithCategory]:
        return db.get_products_with_categories()


class GetCategoriesQueryHandler:
    async def handle(self, query: GetCategoriesQuery) -> List[ProductCategory]:
        return db.get_all_categories()


class GetCategoryByIdQueryHandler:
    async def handle(self, query: GetCategoryByIdQuery) -> ProductCategory:
        category = db.get_category_by_id(query.category_id)
        if not category:
            raise ValueError("Category not found")
        return category


# Simple Mediator Pattern
class Mediator:
    def __init__(self):
        # Command handlers
        self.create_product_handler = CreateProductCommandHandler()
        self.update_product_handler = UpdateProductCommandHandler()
        self.delete_product_handler = DeleteProductCommandHandler()
        self.update_product_stock_handler = UpdateProductStockCommandHandler()
        self.create_category_handler = CreateProductCategoryCommandHandler()
        self.update_category_handler = UpdateProductCategoryCommandHandler()
        self.delete_category_handler = DeleteProductCategoryCommandHandler()
        
        # Query handlers
        self.get_products_handler = GetProductsQueryHandler()
        self.get_product_by_id_handler = GetProductByIdQueryHandler()
        self.get_product_by_sku_handler = GetProductBySkuQueryHandler()
        self.get_products_by_category_handler = GetProductsByCategoryQueryHandler()
        self.get_products_with_categories_handler = GetProductsWithCategoriesQueryHandler()
        self.get_categories_handler = GetCategoriesQueryHandler()
        self.get_category_by_id_handler = GetCategoryByIdQueryHandler()
    
    async def send_command(self, command: Command, **kwargs):
        if isinstance(command, CreateProductCommand):
            return await self.create_product_handler.handle(command)
        elif isinstance(command, UpdateProductCommand):
            return await self.update_product_handler.handle(command, kwargs.get('product_id'))
        elif isinstance(command, DeleteProductCommand):
            return await self.delete_product_handler.handle(command)
        elif isinstance(command, UpdateProductStockCommand):
            return await self.update_product_stock_handler.handle(command)
        elif isinstance(command, CreateProductCategoryCommand):
            return await self.create_category_handler.handle(command)
        elif isinstance(command, UpdateProductCategoryCommand):
            return await self.update_category_handler.handle(command, kwargs.get('category_id'))
        elif isinstance(command, DeleteProductCategoryCommand):
            return await self.delete_category_handler.handle(command)
        else:
            raise ValueError(f"Unknown command type: {type(command)}")
    
    async def send_query(self, query: Query):
        if isinstance(query, GetProductsQuery):
            return await self.get_products_handler.handle(query)
        elif isinstance(query, GetProductByIdQuery):
            return await self.get_product_by_id_handler.handle(query)
        elif isinstance(query, GetProductBySkuQuery):
            return await self.get_product_by_sku_handler.handle(query)
        elif isinstance(query, GetProductsByCategoryQuery):
            return await self.get_products_by_category_handler.handle(query)
        elif isinstance(query, GetProductsWithCategoriesQuery):
            return await self.get_products_with_categories_handler.handle(query)
        elif isinstance(query, GetCategoriesQuery):
            return await self.get_categories_handler.handle(query)
        elif isinstance(query, GetCategoryByIdQuery):
            return await self.get_category_by_id_handler.handle(query)
        else:
            raise ValueError(f"Unknown query type: {type(query)}")


# Global mediator instance
mediator = Mediator()