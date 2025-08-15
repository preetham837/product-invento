# Product Inventory API - Python FastAPI Implementation

A FastAPI implementation of a Product Inventory API with CQRS (Command Query Responsibility Segregation) pattern for managing products and categories.

## Features

- RESTful API for Product and Category CRUD operations
- CQRS pattern with command and query handlers
- Mediator pattern for handling commands and queries
- In-memory database with thread-safe operations  
- CORS enabled for cross-origin requests
- Comprehensive test coverage
- Auto-generated API documentation at `/swagger`
- Sample data initialization on startup

## Installation

```bash
pip install -r requirements.txt
```

## Running the Application

```bash
python main.py
```

Or with uvicorn:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`
- Swagger documentation: `http://localhost:8000/swagger`
- ReDoc documentation: `http://localhost:8000/redoc`

## API Endpoints

### Categories
- `GET /api/categories` - Get all categories
- `GET /api/categories/{category_id}` - Get category by ID
- `POST /api/categories` - Create a new category
- `PUT /api/categories/{category_id}` - Update an existing category
- `DELETE /api/categories/{category_id}` - Delete a category
- `GET /api/categories/{category_id}/products` - Get products by category

### Products
- `GET /api/products` - Get all products
- `GET /api/products/with-categories` - Get products with category details
- `GET /api/products/{product_id}` - Get product by ID
- `GET /api/products/by-sku/{sku}` - Get product by SKU
- `POST /api/products` - Create a new product
- `PUT /api/products/{product_id}` - Update an existing product
- `DELETE /api/products/{product_id}` - Delete a product
- `PATCH /api/products/{product_id}/stock` - Update product stock

## Architecture

This implementation follows **CQRS (Command Query Responsibility Segregation)** pattern:

- **Commands**: Handle write operations (Create, Update, Delete)
- **Queries**: Handle read operations (Get, List)
- **Handlers**: Separate classes for processing commands and queries
- **Mediator**: Routes commands and queries to appropriate handlers

### Key Components

- `models.py` - Domain models, commands, queries, and CQRS base classes
- `handlers.py` - Command/query handlers and mediator implementation
- `database.py` - In-memory database with thread-safe operations
- `main.py` - FastAPI application and API endpoints
- `sample_data.py` - Sample data initialization

## Testing

The project includes comprehensive unit and integration tests for both the database layer and API endpoints.

### Run all tests
```bash
pytest
```

### Run tests quietly (less verbose)
```bash
pytest -q
```

### Run specific test file
```bash
pytest tests/test_database.py  # Unit tests for database operations
pytest tests/test_api.py       # Integration tests for API endpoints
```

### Run specific test
```bash
pytest tests/test_api.py::TestProductInventoryAPI::test_create_product
```

The tests include:
- **Unit tests** (`test_database.py`): Test database operations for products and categories
- **Integration tests** (`test_api.py`): Test complete API endpoints with CQRS handlers
- **Edge cases**: Invalid inputs, duplicate SKUs, category constraints
- **Complex workflows**: Multi-step operations and data integrity

## Data Models

### Product
- `id` - Unique identifier
- `sku` - Stock Keeping Unit (unique)
- `name` - Product name
- `description` - Product description (optional)
- `category_id` - Reference to category
- `stock` - Available quantity (non-negative)
- `price` - Product price (positive decimal)

### ProductCategory
- `id` - Unique identifier
- `name` - Category name
- `description` - Category description (optional)

## Business Rules

- SKUs must be unique across all products
- Stock quantities cannot be negative
- Product prices must be positive
- Categories with existing products cannot be deleted
- All operations are validated through command/query handlers

## Project Structure

```
PythonApi/
├── main.py                 # FastAPI application and endpoints
├── models.py              # Domain models, commands, queries, CQRS classes
├── handlers.py            # Command/query handlers and mediator
├── database.py            # In-memory database implementation
├── sample_data.py         # Sample data initialization
├── requirements.txt       # Python dependencies
├── pytest.ini            # Pytest configuration
├── README.md             # This file
└── tests/                # Test directory
    ├── __init__.py       # Tests package marker
    ├── test_database.py  # Unit tests for database operations
    └── test_api.py       # Integration tests for API endpoints
```

## CQRS Implementation

The API implements CQRS pattern with:

- **Command Models**: `CreateProductCommand`, `UpdateProductCommand`, etc.
- **Query Models**: `GetProductsQuery`, `GetProductByIdQuery`, etc.
- **Command Handlers**: Process write operations with business logic
- **Query Handlers**: Process read operations with data retrieval
- **Mediator**: Central dispatcher for commands and queries

This architecture provides:
- Clear separation between read and write operations
- Better testability and maintainability
- Scalable and extensible design
- Consistent error handling

## Integration with Aspire

This project is designed to be orchestrated by .NET Aspire. Container orchestration is handled at the Aspire level, not within this Python project.