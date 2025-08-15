from typing import List, Optional
from models import Product, ProductCategory, ProductWithCategory
import threading
from decimal import Decimal


class ProductInventoryDatabase:
    def __init__(self):
        self._categories: List[ProductCategory] = []
        self._products: List[Product] = []
        self._next_category_id = 1
        self._next_product_id = 1
        self._lock = threading.Lock()
    
    # Category operations
    def get_all_categories(self) -> List[ProductCategory]:
        with self._lock:
            return self._categories.copy()
    
    def get_category_by_id(self, category_id: int) -> Optional[ProductCategory]:
        with self._lock:
            for category in self._categories:
                if category.id == category_id:
                    return category
            return None
    
    def create_category(self, name: str, description: Optional[str] = None) -> int:
        with self._lock:
            category = ProductCategory(
                id=self._next_category_id,
                name=name,
                description=description
            )
            self._categories.append(category)
            self._next_category_id += 1
            return category.id
    
    def update_category(self, category_id: int, name: str, description: Optional[str] = None) -> bool:
        with self._lock:
            for category in self._categories:
                if category.id == category_id:
                    category.name = name
                    category.description = description
                    return True
            return False
    
    def delete_category(self, category_id: int) -> bool:
        with self._lock:
            # Check if any products use this category
            for product in self._products:
                if product.category_id == category_id:
                    return False  # Cannot delete category with products
            
            for i, category in enumerate(self._categories):
                if category.id == category_id:
                    del self._categories[i]
                    return True
            return False
    
    # Product operations
    def get_all_products(self) -> List[Product]:
        with self._lock:
            return self._products.copy()
    
    def get_products_with_categories(self) -> List[ProductWithCategory]:
        with self._lock:
            result = []
            for product in self._products:
                category = self.get_category_by_id(product.category_id)
                if category:
                    product_with_category = ProductWithCategory(
                        id=product.id,
                        sku=product.sku,
                        name=product.name,
                        description=product.description,
                        category=category,
                        stock=product.stock,
                        price=product.price
                    )
                    result.append(product_with_category)
            return result
    
    def get_product_by_id(self, product_id: int) -> Optional[Product]:
        with self._lock:
            for product in self._products:
                if product.id == product_id:
                    return product
            return None
    
    def get_product_by_sku(self, sku: str) -> Optional[Product]:
        with self._lock:
            for product in self._products:
                if product.sku == sku:
                    return product
            return None
    
    def get_products_by_category(self, category_id: int) -> List[Product]:
        with self._lock:
            return [product for product in self._products if product.category_id == category_id]
    
    def create_product(self, sku: str, name: str, description: Optional[str], 
                      category_id: int, stock: int, price: Decimal) -> Optional[int]:
        with self._lock:
            # Check if category exists
            if not any(cat.id == category_id for cat in self._categories):
                return None
            
            # Check if SKU already exists
            if any(product.sku == sku for product in self._products):
                return None
            
            product = Product(
                id=self._next_product_id,
                sku=sku,
                name=name,
                description=description,
                category_id=category_id,
                stock=stock,
                price=price
            )
            self._products.append(product)
            self._next_product_id += 1
            return product.id
    
    def update_product(self, product_id: int, sku: str, name: str, description: Optional[str],
                      category_id: int, stock: int, price: Decimal) -> bool:
        with self._lock:
            # Check if category exists
            if not any(cat.id == category_id for cat in self._categories):
                return False
            
            # Check if SKU already exists for a different product
            for product in self._products:
                if product.sku == sku and product.id != product_id:
                    return False
            
            for product in self._products:
                if product.id == product_id:
                    product.sku = sku
                    product.name = name
                    product.description = description
                    product.category_id = category_id
                    product.stock = stock
                    product.price = price
                    return True
            return False
    
    def delete_product(self, product_id: int) -> bool:
        with self._lock:
            for i, product in enumerate(self._products):
                if product.id == product_id:
                    del self._products[i]
                    return True
            return False
    
    def update_product_stock(self, product_id: int, new_stock: int) -> bool:
        with self._lock:
            for product in self._products:
                if product.id == product_id:
                    product.stock = new_stock
                    return True
            return False


# Global database instance
db = ProductInventoryDatabase()