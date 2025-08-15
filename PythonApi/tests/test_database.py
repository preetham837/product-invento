import pytest
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from database import ProductInventoryDatabase
from models import Product, ProductCategory
from decimal import Decimal


class TestProductInventoryDatabase:
    """Unit tests for the ProductInventoryDatabase class"""
    
    def setup_method(self):
        """Create a fresh database instance for each test"""
        self.db = ProductInventoryDatabase()
    
    def test_initial_state(self):
        """Test that database starts empty"""
        categories = self.db.get_all_categories()
        products = self.db.get_all_products()
        assert categories == []
        assert products == []
        assert len(categories) == 0
        assert len(products) == 0
    
    def test_create_single_category(self):
        """Test creating a single category"""
        category_id = self.db.create_category("Electronics", "Electronic devices")
        assert category_id == 1
        
        categories = self.db.get_all_categories()
        assert len(categories) == 1
        assert categories[0].id == 1
        assert categories[0].name == "Electronics"
        assert categories[0].description == "Electronic devices"
    
    def test_create_multiple_categories(self):
        """Test creating multiple categories with unique IDs"""
        id1 = self.db.create_category("Electronics", "Electronic devices")
        id2 = self.db.create_category("Clothing", "Apparel and accessories")
        id3 = self.db.create_category("Books", "Literature and educational")
        
        assert id1 == 1
        assert id2 == 2
        assert id3 == 3
        
        categories = self.db.get_all_categories()
        assert len(categories) == 3
        assert categories[0].name == "Electronics"
        assert categories[1].name == "Clothing"
        assert categories[2].name == "Books"
    
    def test_update_existing_category(self):
        """Test updating an existing category"""
        category_id = self.db.create_category("Original Name", "Original Description")
        
        success = self.db.update_category(category_id, "Updated Name", "Updated Description")
        assert success == True
        
        category = self.db.get_category_by_id(category_id)
        assert category is not None
        assert category.name == "Updated Name"
        assert category.description == "Updated Description"
    
    def test_update_nonexistent_category(self):
        """Test updating a category that doesn't exist"""
        success = self.db.update_category(999, "Name", "Description")
        assert success == False
    
    def test_delete_existing_category(self):
        """Test deleting an existing category"""
        id1 = self.db.create_category("Category 1", "Description 1")
        id2 = self.db.create_category("Category 2", "Description 2")
        
        success = self.db.delete_category(id1)
        assert success == True
        
        categories = self.db.get_all_categories()
        assert len(categories) == 1
        assert categories[0].id == id2
        assert categories[0].name == "Category 2"
    
    def test_delete_category_with_products(self):
        """Test that category with products cannot be deleted"""
        category_id = self.db.create_category("Electronics", "Electronic devices")
        product_id = self.db.create_product("LAPTOP001", "Gaming Laptop", "High-end gaming laptop", category_id, 5, Decimal("1299.99"))
        
        success = self.db.delete_category(category_id)
        assert success == False  # Should fail because category has products
        
        # Category should still exist
        category = self.db.get_category_by_id(category_id)
        assert category is not None
    
    def test_delete_nonexistent_category(self):
        """Test deleting a category that doesn't exist"""
        success = self.db.delete_category(999)
        assert success == False
    
    def test_get_category_by_id(self):
        """Test retrieving a specific category by ID"""
        id1 = self.db.create_category("Category 1", "Description 1")
        id2 = self.db.create_category("Category 2", "Description 2")
        
        category = self.db.get_category_by_id(id1)
        assert category is not None
        assert category.id == id1
        assert category.name == "Category 1"
        
        category = self.db.get_category_by_id(id2)
        assert category is not None
        assert category.id == id2
        assert category.name == "Category 2"
        
        category = self.db.get_category_by_id(999)
        assert category is None
    
    def test_create_single_product(self):
        """Test creating a single product"""
        category_id = self.db.create_category("Electronics", "Electronic devices")
        product_id = self.db.create_product("LAPTOP001", "Gaming Laptop", "High-end gaming laptop", category_id, 5, Decimal("1299.99"))
        
        assert product_id == 1
        
        products = self.db.get_all_products()
        assert len(products) == 1
        assert products[0].id == 1
        assert products[0].sku == "LAPTOP001"
        assert products[0].name == "Gaming Laptop"
        assert products[0].category_id == category_id
        assert products[0].stock == 5
        assert products[0].price == Decimal("1299.99")
    
    def test_create_product_with_nonexistent_category(self):
        """Test creating a product with a category that doesn't exist"""
        product_id = self.db.create_product("LAPTOP001", "Gaming Laptop", "Description", 999, 5, Decimal("1299.99"))
        assert product_id is None  # Should fail
    
    def test_create_product_with_duplicate_sku(self):
        """Test creating a product with duplicate SKU"""
        category_id = self.db.create_category("Electronics", "Electronic devices")
        product_id1 = self.db.create_product("LAPTOP001", "Gaming Laptop", "Description", category_id, 5, Decimal("1299.99"))
        product_id2 = self.db.create_product("LAPTOP001", "Another Laptop", "Description", category_id, 3, Decimal("999.99"))
        
        assert product_id1 == 1
        assert product_id2 is None  # Should fail due to duplicate SKU
    
    def test_update_existing_product(self):
        """Test updating an existing product"""
        category_id = self.db.create_category("Electronics", "Electronic devices")
        product_id = self.db.create_product("LAPTOP001", "Gaming Laptop", "Description", category_id, 5, Decimal("1299.99"))
        
        success = self.db.update_product(product_id, "LAPTOP002", "Updated Laptop", "Updated Description", category_id, 10, Decimal("1399.99"))
        assert success == True
        
        product = self.db.get_product_by_id(product_id)
        assert product is not None
        assert product.sku == "LAPTOP002"
        assert product.name == "Updated Laptop"
        assert product.stock == 10
        assert product.price == Decimal("1399.99")
    
    def test_update_product_with_nonexistent_category(self):
        """Test updating a product with a category that doesn't exist"""
        category_id = self.db.create_category("Electronics", "Electronic devices")
        product_id = self.db.create_product("LAPTOP001", "Gaming Laptop", "Description", category_id, 5, Decimal("1299.99"))
        
        success = self.db.update_product(product_id, "LAPTOP002", "Updated Laptop", "Description", 999, 10, Decimal("1399.99"))
        assert success == False
    
    def test_update_nonexistent_product(self):
        """Test updating a product that doesn't exist"""
        category_id = self.db.create_category("Electronics", "Electronic devices")
        success = self.db.update_product(999, "LAPTOP001", "Laptop", "Description", category_id, 5, Decimal("1299.99"))
        assert success == False
    
    def test_delete_existing_product(self):
        """Test deleting an existing product"""
        category_id = self.db.create_category("Electronics", "Electronic devices")
        id1 = self.db.create_product("LAPTOP001", "Laptop 1", "Description", category_id, 5, Decimal("1299.99"))
        id2 = self.db.create_product("LAPTOP002", "Laptop 2", "Description", category_id, 3, Decimal("999.99"))
        
        success = self.db.delete_product(id1)
        assert success == True
        
        products = self.db.get_all_products()
        assert len(products) == 1
        assert products[0].id == id2
        assert products[0].sku == "LAPTOP002"
    
    def test_delete_nonexistent_product(self):
        """Test deleting a product that doesn't exist"""
        success = self.db.delete_product(999)
        assert success == False
    
    def test_get_product_by_id(self):
        """Test retrieving a specific product by ID"""
        category_id = self.db.create_category("Electronics", "Electronic devices")
        id1 = self.db.create_product("LAPTOP001", "Laptop 1", "Description", category_id, 5, Decimal("1299.99"))
        id2 = self.db.create_product("LAPTOP002", "Laptop 2", "Description", category_id, 3, Decimal("999.99"))
        
        product = self.db.get_product_by_id(id1)
        assert product is not None
        assert product.id == id1
        assert product.sku == "LAPTOP001"
        
        product = self.db.get_product_by_id(id2)
        assert product is not None
        assert product.id == id2
        assert product.sku == "LAPTOP002"
        
        product = self.db.get_product_by_id(999)
        assert product is None
    
    def test_get_product_by_sku(self):
        """Test retrieving a specific product by SKU"""
        category_id = self.db.create_category("Electronics", "Electronic devices")
        product_id = self.db.create_product("LAPTOP001", "Gaming Laptop", "Description", category_id, 5, Decimal("1299.99"))
        
        product = self.db.get_product_by_sku("LAPTOP001")
        assert product is not None
        assert product.id == product_id
        assert product.name == "Gaming Laptop"
        
        product = self.db.get_product_by_sku("NONEXISTENT")
        assert product is None
    
    def test_get_products_by_category(self):
        """Test retrieving products by category"""
        cat1_id = self.db.create_category("Electronics", "Electronic devices")
        cat2_id = self.db.create_category("Books", "Literature")
        
        prod1_id = self.db.create_product("LAPTOP001", "Laptop", "Description", cat1_id, 5, Decimal("1299.99"))
        prod2_id = self.db.create_product("PHONE001", "Phone", "Description", cat1_id, 10, Decimal("699.99"))
        prod3_id = self.db.create_product("BOOK001", "Python Book", "Description", cat2_id, 20, Decimal("49.99"))
        
        electronics_products = self.db.get_products_by_category(cat1_id)
        assert len(electronics_products) == 2
        assert electronics_products[0].sku in ["LAPTOP001", "PHONE001"]
        assert electronics_products[1].sku in ["LAPTOP001", "PHONE001"]
        
        book_products = self.db.get_products_by_category(cat2_id)
        assert len(book_products) == 1
        assert book_products[0].sku == "BOOK001"
    
    def test_update_product_stock(self):
        """Test updating product stock"""
        category_id = self.db.create_category("Electronics", "Electronic devices")
        product_id = self.db.create_product("LAPTOP001", "Gaming Laptop", "Description", category_id, 5, Decimal("1299.99"))
        
        success = self.db.update_product_stock(product_id, 15)
        assert success == True
        
        product = self.db.get_product_by_id(product_id)
        assert product.stock == 15
    
    def test_update_stock_nonexistent_product(self):
        """Test updating stock for a product that doesn't exist"""
        success = self.db.update_product_stock(999, 10)
        assert success == False
    
    def test_get_products_with_categories(self):
        """Test retrieving products with category details"""
        cat1_id = self.db.create_category("Electronics", "Electronic devices")
        cat2_id = self.db.create_category("Books", "Literature")
        
        prod1_id = self.db.create_product("LAPTOP001", "Laptop", "Description", cat1_id, 5, Decimal("1299.99"))
        prod2_id = self.db.create_product("BOOK001", "Python Book", "Description", cat2_id, 20, Decimal("49.99"))
        
        products_with_categories = self.db.get_products_with_categories()
        assert len(products_with_categories) == 2
        
        laptop_product = next(p for p in products_with_categories if p.sku == "LAPTOP001")
        assert laptop_product.category.name == "Electronics"
        assert laptop_product.category.description == "Electronic devices"
        
        book_product = next(p for p in products_with_categories if p.sku == "BOOK001")
        assert book_product.category.name == "Books"
        assert book_product.category.description == "Literature"
    
    def test_id_persistence_after_deletion(self):
        """Test that IDs continue incrementing even after deletions"""
        cat1_id = self.db.create_category("Category 1", "Description 1")
        cat2_id = self.db.create_category("Category 2", "Description 2")
        
        # Delete all categories
        self.db.delete_category(cat1_id)
        self.db.delete_category(cat2_id)
        
        # Create new categories - IDs should continue from 3
        cat3_id = self.db.create_category("Category 3", "Description 3")
        cat4_id = self.db.create_category("Category 4", "Description 4")
        
        assert cat3_id == 3
        assert cat4_id == 4
        
        categories = self.db.get_all_categories()
        assert len(categories) == 2
        assert categories[0].id == 3
        assert categories[1].id == 4
    
    def test_concurrent_operations(self):
        """Test thread safety with concurrent operations"""
        import threading
        
        results = []
        
        def create_categories():
            for i in range(10):
                category_id = self.db.create_category(f"Concurrent {i}", f"Description {i}")
                results.append(category_id)
        
        # Create multiple threads
        threads = [threading.Thread(target=create_categories) for _ in range(3)]
        
        # Start all threads
        for t in threads:
            t.start()
        
        # Wait for completion
        for t in threads:
            t.join()
        
        # Check that we have 30 categories with unique IDs
        categories = self.db.get_all_categories()
        assert len(categories) == 30
        assert len(set(results)) == 30  # All IDs should be unique