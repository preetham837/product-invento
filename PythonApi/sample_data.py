from database import db as product_db
from decimal import Decimal


def populate_sample_data():
    """Populate the database with sample product categories and products"""
    
    # Create sample categories
    categories = [
        ("Electronics", "Electronic devices and accessories"),
        ("Clothing", "Apparel and fashion items"),
        ("Books", "Books and educational materials"),
        ("Home & Garden", "Home improvement and gardening supplies"),
        ("Sports & Outdoors", "Sports equipment and outdoor gear"),
        ("Beauty & Personal Care", "Cosmetics and personal care products")
    ]
    
    category_ids = {}
    for name, description in categories:
        category_id = product_db.create_category(name, description)
        category_ids[name] = category_id
    
    # Create 20 sample products
    products = [
        # Electronics
        ("ELEC001", "Wireless Bluetooth Headphones", "Premium noise-cancelling wireless headphones", "Electronics", 25, Decimal("149.99")),
        ("ELEC002", "Smartphone Case", "Protective case for latest smartphone models", "Electronics", 100, Decimal("29.99")),
        ("ELEC003", "Laptop Stand", "Adjustable aluminum laptop stand", "Electronics", 50, Decimal("79.99")),
        ("ELEC004", "USB-C Hub", "7-in-1 USB-C hub with HDMI and USB ports", "Electronics", 75, Decimal("59.99")),
        
        # Clothing
        ("CLTH001", "Cotton T-Shirt", "100% organic cotton t-shirt in various colors", "Clothing", 200, Decimal("19.99")),
        ("CLTH002", "Denim Jeans", "Classic fit denim jeans", "Clothing", 80, Decimal("69.99")),
        ("CLTH003", "Winter Jacket", "Waterproof winter jacket with hood", "Clothing", 30, Decimal("129.99")),
        ("CLTH004", "Running Shoes", "Lightweight running shoes for all terrains", "Clothing", 60, Decimal("89.99")),
        
        # Books
        ("BOOK001", "Python Programming Guide", "Complete guide to Python programming", "Books", 40, Decimal("39.99")),
        ("BOOK002", "Science Fiction Novel", "Award-winning science fiction adventure", "Books", 25, Decimal("14.99")),
        ("BOOK003", "Cookbook", "Healthy recipes for everyday cooking", "Books", 35, Decimal("24.99")),
        ("BOOK004", "Business Strategy", "Modern approaches to business strategy", "Books", 20, Decimal("49.99")),
        
        # Home & Garden
        ("HOME001", "Garden Hose", "50ft expandable garden hose with nozzle", "Home & Garden", 45, Decimal("34.99")),
        ("HOME002", "LED Light Bulbs", "Energy-efficient LED bulbs pack of 4", "Home & Garden", 120, Decimal("16.99")),
        ("HOME003", "Storage Containers", "Set of 3 plastic storage containers", "Home & Garden", 90, Decimal("22.99")),
        ("HOME004", "Plant Pot Set", "Ceramic plant pots with drainage - set of 5", "Home & Garden", 65, Decimal("28.99")),
        
        # Sports & Outdoors
        ("SPRT001", "Yoga Mat", "Non-slip yoga mat with carrying strap", "Sports & Outdoors", 85, Decimal("32.99")),
        ("SPRT002", "Water Bottle", "Insulated stainless steel water bottle", "Sports & Outdoors", 150, Decimal("24.99")),
        ("SPRT003", "Camping Tent", "2-person waterproof camping tent", "Sports & Outdoors", 15, Decimal("159.99")),
        
        # Beauty & Personal Care
        ("BEAU001", "Face Moisturizer", "Hydrating face moisturizer with SPF", "Beauty & Personal Care", 70, Decimal("18.99"))
    ]
    
    for sku, name, description, category_name, stock, price in products:
        category_id = category_ids[category_name]
        product_db.create_product(sku, name, description, category_id, stock, price)
    
    print(f"Successfully populated database with:")
    print(f"- {len(categories)} product categories")
    print(f"- {len(products)} products")


if __name__ == "__main__":
    populate_sample_data()