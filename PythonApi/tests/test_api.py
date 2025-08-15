import pytest
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from fastapi.testclient import TestClient
from main import app
from database import db
from decimal import Decimal


@pytest.fixture(autouse=True)
def reset_database():
    """Reset the database before each test"""
    db._categories.clear()
    db._products.clear()
    db._next_category_id = 1
    db._next_product_id = 1
    yield
    db._categories.clear()
    db._products.clear()
    db._next_category_id = 1
    db._next_product_id = 1


class TestProductInventoryAPI:
    """Integration tests for the Product Inventory API endpoints"""
    
    def setup_method(self):
        """Create a test client for each test"""
        self.client = TestClient(app)
    
    # Category Tests
    def test_get_empty_categories(self):
        """Test getting categories when database is empty"""
        response = self.client.get("/api/categories")
        assert response.status_code == 200
        assert response.json() == []
    
    def test_create_category(self):
        """Test creating a new category"""
        response = self.client.post(
            "/api/categories",
            json={"name": "Electronics", "description": "Electronic devices"}
        )
        assert response.status_code == 200
        assert response.json() == 1
        
        # Verify it was created
        response = self.client.get("/api/categories")
        assert response.status_code == 200
        categories = response.json()
        assert len(categories) == 1
        assert categories[0]["id"] == 1
        assert categories[0]["name"] == "Electronics"
        assert categories[0]["description"] == "Electronic devices"
    
    def test_create_multiple_categories(self):
        """Test creating multiple categories"""
        categories_data = [
            {"name": "Electronics", "description": "Electronic devices"},
            {"name": "Books", "description": "Literature and educational"},
            {"name": "Clothing", "description": "Apparel and accessories"}
        ]
        created_ids = []
        
        for category_data in categories_data:
            response = self.client.post("/api/categories", json=category_data)
            assert response.status_code == 200
            created_ids.append(response.json())
        
        assert created_ids == [1, 2, 3]
        
        # Verify all were created
        response = self.client.get("/api/categories")
        categories = response.json()
        assert len(categories) == 3
        for i, category in enumerate(categories):
            assert category["id"] == i + 1
            assert category["name"] == categories_data[i]["name"]
    
    def test_get_category_by_id(self):
        """Test getting a specific category by ID"""
        # Create a category
        create_response = self.client.post(
            "/api/categories",
            json={"name": "Electronics", "description": "Electronic devices"}
        )
        category_id = create_response.json()
        
        # Get the category
        response = self.client.get(f"/api/categories/{category_id}")
        assert response.status_code == 200
        category = response.json()
        assert category["id"] == category_id
        assert category["name"] == "Electronics"
        assert category["description"] == "Electronic devices"
    
    def test_get_nonexistent_category(self):
        """Test getting a category that doesn't exist"""
        response = self.client.get("/api/categories/999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_update_category(self):
        """Test updating an existing category"""
        # Create a category
        create_response = self.client.post(
            "/api/categories",
            json={"name": "Original", "description": "Original description"}
        )
        category_id = create_response.json()
        
        # Update it
        update_response = self.client.put(
            f"/api/categories/{category_id}",
            json={"name": "Updated", "description": "Updated description"}
        )
        assert update_response.status_code == 200
        
        # Verify the update
        response = self.client.get(f"/api/categories/{category_id}")
        category = response.json()
        assert category["name"] == "Updated"
        assert category["description"] == "Updated description"
    
    def test_update_nonexistent_category(self):
        """Test updating a category that doesn't exist"""
        response = self.client.put(
            "/api/categories/999",
            json={"name": "Updated", "description": "Updated"}
        )
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_delete_category(self):
        """Test deleting an existing category"""
        # Create two categories
        response1 = self.client.post("/api/categories", json={"name": "Category 1", "description": "Description 1"})
        id1 = response1.json()
        response2 = self.client.post("/api/categories", json={"name": "Category 2", "description": "Description 2"})
        id2 = response2.json()
        
        # Delete the first one
        delete_response = self.client.delete(f"/api/categories/{id1}")
        assert delete_response.status_code == 200
        
        # Verify only second remains
        response = self.client.get("/api/categories")
        categories = response.json()
        assert len(categories) == 1
        assert categories[0]["id"] == id2
        assert categories[0]["name"] == "Category 2"
    
    def test_delete_category_with_products(self):
        """Test that category with products cannot be deleted"""
        # Create category and product
        category_response = self.client.post("/api/categories", json={"name": "Electronics", "description": "Electronic devices"})
        category_id = category_response.json()
        
        product_response = self.client.post("/api/products", json={
            "sku": "LAPTOP001",
            "name": "Gaming Laptop",
            "description": "High-end gaming laptop",
            "category_id": category_id,
            "stock": 5,
            "price": "1299.99"
        })
        
        # Try to delete category
        delete_response = self.client.delete(f"/api/categories/{category_id}")
        assert delete_response.status_code == 400
        assert "cannot delete" in delete_response.json()["detail"].lower()
    
    def test_delete_nonexistent_category(self):
        """Test deleting a category that doesn't exist"""
        response = self.client.delete("/api/categories/999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    # Product Tests
    def test_get_empty_products(self):
        """Test getting products when database is empty"""
        response = self.client.get("/api/products")
        assert response.status_code == 200
        assert response.json() == []
    
    def test_create_product(self):
        """Test creating a new product"""
        # First create a category
        category_response = self.client.post("/api/categories", json={"name": "Electronics", "description": "Electronic devices"})
        category_id = category_response.json()
        
        # Create product
        response = self.client.post("/api/products", json={
            "sku": "LAPTOP001",
            "name": "Gaming Laptop",
            "description": "High-end gaming laptop",
            "category_id": category_id,
            "stock": 5,
            "price": "1299.99"
        })
        assert response.status_code == 200
        assert response.json() == 1
        
        # Verify it was created
        response = self.client.get("/api/products")
        assert response.status_code == 200
        products = response.json()
        assert len(products) == 1
        assert products[0]["id"] == 1
        assert products[0]["sku"] == "LAPTOP001"
        assert products[0]["name"] == "Gaming Laptop"
        assert products[0]["category_id"] == category_id
        assert products[0]["stock"] == 5
        assert float(products[0]["price"]) == 1299.99
    
    def test_create_product_with_nonexistent_category(self):
        """Test creating a product with a category that doesn't exist"""
        response = self.client.post("/api/products", json={
            "sku": "LAPTOP001",
            "name": "Gaming Laptop",
            "description": "High-end gaming laptop",
            "category_id": 999,
            "stock": 5,
            "price": "1299.99"
        })
        assert response.status_code == 400
        assert "category not found" in response.json()["detail"].lower()
    
    def test_create_product_with_duplicate_sku(self):
        """Test creating a product with duplicate SKU"""
        # Create category
        category_response = self.client.post("/api/categories", json={"name": "Electronics", "description": "Electronic devices"})
        category_id = category_response.json()
        
        # Create first product
        response1 = self.client.post("/api/products", json={
            "sku": "LAPTOP001",
            "name": "Gaming Laptop",
            "description": "High-end gaming laptop",
            "category_id": category_id,
            "stock": 5,
            "price": "1299.99"
        })
        assert response1.status_code == 200
        
        # Try to create second product with same SKU
        response2 = self.client.post("/api/products", json={
            "sku": "LAPTOP001",
            "name": "Another Laptop",
            "description": "Another laptop",
            "category_id": category_id,
            "stock": 3,
            "price": "999.99"
        })
        assert response2.status_code == 400
        assert "sku already exists" in response2.json()["detail"].lower()
    
    def test_get_product_by_id(self):
        """Test getting a specific product by ID"""
        # Create category and product
        category_response = self.client.post("/api/categories", json={"name": "Electronics", "description": "Electronic devices"})
        category_id = category_response.json()
        
        product_response = self.client.post("/api/products", json={
            "sku": "LAPTOP001",
            "name": "Gaming Laptop",
            "description": "High-end gaming laptop",
            "category_id": category_id,
            "stock": 5,
            "price": "1299.99"
        })
        product_id = product_response.json()
        
        # Get the product
        response = self.client.get(f"/api/products/{product_id}")
        assert response.status_code == 200
        product = response.json()
        assert product["id"] == product_id
        assert product["sku"] == "LAPTOP001"
        assert product["name"] == "Gaming Laptop"
    
    def test_get_product_by_sku(self):
        """Test getting a specific product by SKU"""
        # Create category and product
        category_response = self.client.post("/api/categories", json={"name": "Electronics", "description": "Electronic devices"})
        category_id = category_response.json()
        
        self.client.post("/api/products", json={
            "sku": "LAPTOP001",
            "name": "Gaming Laptop",
            "description": "High-end gaming laptop",
            "category_id": category_id,
            "stock": 5,
            "price": "1299.99"
        })
        
        # Get the product by SKU
        response = self.client.get("/api/products/by-sku/LAPTOP001")
        assert response.status_code == 200
        product = response.json()
        assert product["sku"] == "LAPTOP001"
        assert product["name"] == "Gaming Laptop"
    
    def test_get_nonexistent_product(self):
        """Test getting a product that doesn't exist"""
        response = self.client.get("/api/products/999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_update_product(self):
        """Test updating an existing product"""
        # Create category and product
        category_response = self.client.post("/api/categories", json={"name": "Electronics", "description": "Electronic devices"})
        category_id = category_response.json()
        
        product_response = self.client.post("/api/products", json={
            "sku": "LAPTOP001",
            "name": "Gaming Laptop",
            "description": "High-end gaming laptop",
            "category_id": category_id,
            "stock": 5,
            "price": "1299.99"
        })
        product_id = product_response.json()
        
        # Update the product
        update_response = self.client.put(f"/api/products/{product_id}", json={
            "sku": "LAPTOP002",
            "name": "Updated Laptop",
            "description": "Updated description",
            "category_id": category_id,
            "stock": 10,
            "price": "1399.99"
        })
        assert update_response.status_code == 200
        
        # Verify the update
        response = self.client.get(f"/api/products/{product_id}")
        product = response.json()
        assert product["sku"] == "LAPTOP002"
        assert product["name"] == "Updated Laptop"
        assert product["stock"] == 10
        assert float(product["price"]) == 1399.99
    
    def test_update_nonexistent_product(self):
        """Test updating a product that doesn't exist"""
        # Create category first
        category_response = self.client.post("/api/categories", json={"name": "Electronics", "description": "Electronic devices"})
        category_id = category_response.json()
        
        response = self.client.put("/api/products/999", json={
            "sku": "LAPTOP001",
            "name": "Laptop",
            "description": "Description",
            "category_id": category_id,
            "stock": 5,
            "price": "1299.99"
        })
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_delete_product(self):
        """Test deleting an existing product"""
        # Create category and products
        category_response = self.client.post("/api/categories", json={"name": "Electronics", "description": "Electronic devices"})
        category_id = category_response.json()
        
        response1 = self.client.post("/api/products", json={
            "sku": "LAPTOP001", "name": "Laptop 1", "description": "Description", "category_id": category_id, "stock": 5, "price": "1299.99"
        })
        id1 = response1.json()
        
        response2 = self.client.post("/api/products", json={
            "sku": "LAPTOP002", "name": "Laptop 2", "description": "Description", "category_id": category_id, "stock": 3, "price": "999.99"
        })
        id2 = response2.json()
        
        # Delete the first one
        delete_response = self.client.delete(f"/api/products/{id1}")
        assert delete_response.status_code == 200
        
        # Verify only second remains
        response = self.client.get("/api/products")
        products = response.json()
        assert len(products) == 1
        assert products[0]["id"] == id2
        assert products[0]["sku"] == "LAPTOP002"
    
    def test_delete_nonexistent_product(self):
        """Test deleting a product that doesn't exist"""
        response = self.client.delete("/api/products/999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_update_product_stock(self):
        """Test updating product stock"""
        # Create category and product
        category_response = self.client.post("/api/categories", json={"name": "Electronics", "description": "Electronic devices"})
        category_id = category_response.json()
        
        product_response = self.client.post("/api/products", json={
            "sku": "LAPTOP001", "name": "Gaming Laptop", "description": "Description", "category_id": category_id, "stock": 5, "price": "1299.99"
        })
        product_id = product_response.json()
        
        # Update stock
        response = self.client.patch(f"/api/products/{product_id}/stock?new_stock=15")
        assert response.status_code == 200
        
        # Verify the update
        product_response = self.client.get(f"/api/products/{product_id}")
        product = product_response.json()
        assert product["stock"] == 15
    
    def test_update_stock_negative_value(self):
        """Test updating stock with negative value"""
        response = self.client.patch("/api/products/1/stock?new_stock=-5")
        assert response.status_code == 400
        assert "cannot be negative" in response.json()["detail"].lower()
    
    def test_get_products_by_category(self):
        """Test getting products by category"""
        # Create categories
        cat1_response = self.client.post("/api/categories", json={"name": "Electronics", "description": "Electronic devices"})
        cat1_id = cat1_response.json()
        
        cat2_response = self.client.post("/api/categories", json={"name": "Books", "description": "Literature"})
        cat2_id = cat2_response.json()
        
        # Create products
        self.client.post("/api/products", json={
            "sku": "LAPTOP001", "name": "Laptop", "description": "Description", "category_id": cat1_id, "stock": 5, "price": "1299.99"
        })
        self.client.post("/api/products", json={
            "sku": "PHONE001", "name": "Phone", "description": "Description", "category_id": cat1_id, "stock": 10, "price": "699.99"
        })
        self.client.post("/api/products", json={
            "sku": "BOOK001", "name": "Python Book", "description": "Description", "category_id": cat2_id, "stock": 20, "price": "49.99"
        })
        
        # Get electronics products
        response = self.client.get(f"/api/categories/{cat1_id}/products")
        electronics_products = response.json()
        assert len(electronics_products) == 2
        assert all(p["category_id"] == cat1_id for p in electronics_products)
        
        # Get book products
        response = self.client.get(f"/api/categories/{cat2_id}/products")
        book_products = response.json()
        assert len(book_products) == 1
        assert book_products[0]["sku"] == "BOOK001"
    
    def test_get_products_with_categories(self):
        """Test getting products with category details"""
        # Create category and product
        category_response = self.client.post("/api/categories", json={"name": "Electronics", "description": "Electronic devices"})
        category_id = category_response.json()
        
        self.client.post("/api/products", json={
            "sku": "LAPTOP001", "name": "Gaming Laptop", "description": "Description", "category_id": category_id, "stock": 5, "price": "1299.99"
        })
        
        # Get products with categories
        response = self.client.get("/api/products/with-categories")
        products = response.json()
        assert len(products) == 1
        assert products[0]["sku"] == "LAPTOP001"
        assert products[0]["category"]["name"] == "Electronics"
        assert products[0]["category"]["description"] == "Electronic devices"
    
    def test_cors_headers(self):
        """Test that CORS headers are properly set"""
        response = self.client.get(
            "/api/categories",
            headers={"Origin": "http://localhost:3000"}
        )
        assert response.status_code == 200
        assert "access-control-allow-origin" in response.headers
        assert response.headers["access-control-allow-origin"] == "*"
    
    def test_complex_workflow(self):
        """Test a complex workflow with multiple operations"""
        # Create categories
        cat1_response = self.client.post("/api/categories", json={"name": "Electronics", "description": "Electronic devices"})
        cat1_id = cat1_response.json()
        
        cat2_response = self.client.post("/api/categories", json={"name": "Books", "description": "Literature"})
        cat2_id = cat2_response.json()
        
        # Create products
        product_ids = []
        for i in range(1, 4):
            response = self.client.post("/api/products", json={
                "sku": f"PROD{i:03d}",
                "name": f"Product {i}",
                "description": f"Description {i}",
                "category_id": cat1_id if i <= 2 else cat2_id,
                "stock": i * 5,
                "price": f"{i * 100}.99"
            })
            product_ids.append(response.json())
        
        # Update the middle product
        self.client.put(f"/api/products/{product_ids[1]}", json={
            "sku": "UPDATED002",
            "name": "Updated Product",
            "description": "Updated description",
            "category_id": cat1_id,
            "stock": 20,
            "price": "599.99"
        })
        
        # Delete the first product
        self.client.delete(f"/api/products/{product_ids[0]}")
        
        # Create a new product
        new_response = self.client.post("/api/products", json={
            "sku": "NEW001", "name": "New Product", "description": "Description", "category_id": cat2_id, "stock": 15, "price": "299.99"
        })
        new_id = new_response.json()
        
        # Get all products
        response = self.client.get("/api/products")
        products = response.json()
        
        # Should have 3 products
        assert len(products) == 3
        
        # Check the remaining products
        product_ids_remaining = [p["id"] for p in products]
        assert product_ids[1] in product_ids_remaining  # Updated one still exists
        assert product_ids[2] in product_ids_remaining  # Last one still exists
        assert new_id in product_ids_remaining  # New one exists
        
        # Check the updated product
        updated_product = next(p for p in products if p["id"] == product_ids[1])
        assert updated_product["sku"] == "UPDATED002"
        assert updated_product["name"] == "Updated Product"
        assert updated_product["stock"] == 20