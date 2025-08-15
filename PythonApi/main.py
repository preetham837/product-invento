from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, RedirectResponse
from typing import List
from models import (
    Product, ProductCategory, ProductWithCategory,
    CreateProductCommand, UpdateProductCommand,
    CreateProductCategoryCommand, UpdateProductCategoryCommand,
    DeleteProductCommand, DeleteProductCategoryCommand, UpdateProductStockCommand,
    GetProductsQuery, GetProductByIdQuery, GetProductBySkuQuery,
    GetProductsByCategoryQuery, GetProductsWithCategoriesQuery,
    GetCategoriesQuery, GetCategoryByIdQuery
)
from handlers import mediator
from sample_data import populate_sample_data

app = FastAPI(
    title="Product Inventory API", 
    version="v1", 
    description="API for managing product inventory with categories",
    docs_url="/swagger", 
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize sample data on startup
@app.on_event("startup")
async def startup_event():
    populate_sample_data()

# Redirect root to swagger
@app.get("/")
async def redirect_to_swagger():
    return RedirectResponse(url="/swagger")

# Product Category endpoints
@app.get("/api/categories", response_model=List[ProductCategory], tags=["Categories"], operation_id="GetCategories")
async def get_categories():
    query = GetCategoriesQuery()
    return await mediator.send_query(query)

@app.get("/api/categories/{category_id}", response_model=ProductCategory, tags=["Categories"], operation_id="GetCategory")
async def get_category(category_id: int):
    try:
        query = GetCategoryByIdQuery(category_id=category_id)
        return await mediator.send_query(query)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.post("/api/categories", response_model=int, tags=["Categories"], operation_id="CreateCategory")
async def create_category(command: CreateProductCategoryCommand):
    return await mediator.send_command(command)

@app.put("/api/categories/{category_id}", tags=["Categories"], operation_id="UpdateCategory")
async def update_category(category_id: int, command: UpdateProductCategoryCommand):
    try:
        await mediator.send_command(command, category_id=category_id)
        return Response(status_code=200)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.delete("/api/categories/{category_id}", tags=["Categories"], operation_id="DeleteCategory")
async def delete_category(category_id: int):
    try:
        command = DeleteProductCategoryCommand(category_id=category_id)
        await mediator.send_command(command)
        return Response(status_code=200)
    except ValueError as e:
        if "not found" in str(e):
            raise HTTPException(status_code=404, detail=str(e))
        else:
            raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/categories/{category_id}/products", response_model=List[Product], tags=["Categories"], operation_id="GetProductsByCategory")
async def get_products_by_category(category_id: int):
    try:
        query = GetProductsByCategoryQuery(category_id=category_id)
        return await mediator.send_query(query)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

# Product endpoints
@app.get("/api/products", response_model=List[Product], tags=["Products"], operation_id="GetProducts")
async def get_products():
    query = GetProductsQuery()
    return await mediator.send_query(query)

@app.get("/api/products/with-categories", response_model=List[ProductWithCategory], tags=["Products"], operation_id="GetProductsWithCategories")
async def get_products_with_categories():
    query = GetProductsWithCategoriesQuery()
    return await mediator.send_query(query)

@app.get("/api/products/{product_id}", response_model=Product, tags=["Products"], operation_id="GetProduct")
async def get_product(product_id: int):
    try:
        query = GetProductByIdQuery(product_id=product_id)
        return await mediator.send_query(query)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.get("/api/products/by-sku/{sku}", response_model=Product, tags=["Products"], operation_id="GetProductBySku")
async def get_product_by_sku(sku: str):
    try:
        query = GetProductBySkuQuery(sku=sku)
        return await mediator.send_query(query)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.post("/api/products", response_model=int, tags=["Products"], operation_id="CreateProduct")
async def create_product(command: CreateProductCommand):
    try:
        return await mediator.send_command(command)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.put("/api/products/{product_id}", tags=["Products"], operation_id="UpdateProduct")
async def update_product(product_id: int, command: UpdateProductCommand):
    try:
        await mediator.send_command(command, product_id=product_id)
        return Response(status_code=200)
    except ValueError as e:
        if "not found" in str(e):
            raise HTTPException(status_code=404, detail=str(e))
        else:
            raise HTTPException(status_code=400, detail=str(e))

@app.delete("/api/products/{product_id}", tags=["Products"], operation_id="DeleteProduct")
async def delete_product(product_id: int):
    try:
        command = DeleteProductCommand(product_id=product_id)
        await mediator.send_command(command)
        return Response(status_code=200)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.patch("/api/products/{product_id}/stock", tags=["Products"], operation_id="UpdateProductStock")
async def update_product_stock(product_id: int, new_stock: int):
    if new_stock < 0:
        raise HTTPException(status_code=400, detail="Stock cannot be negative")
    
    try:
        command = UpdateProductStockCommand(product_id=product_id, new_stock=new_stock)
        await mediator.send_command(command)
        return Response(status_code=200)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
