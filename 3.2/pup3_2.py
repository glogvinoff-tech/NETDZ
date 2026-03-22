from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI()


class Product(BaseModel):
    product_id: int
    name: str
    category: str
    price: float


sample_product_1 = {
    "product_id": 123,
    "name": "Laptop Pro 15",
    "category": "electronics",
    "price": 159999.99,
}
sample_product_2 = {
    "product_id": 456,
    "name": "Wireless Mouse",
    "category": "accessories",
    "price": 2499.99,
}
sample_products = [
    sample_product_1,
    sample_product_2,
]


@app.get("/product/{product_id}", response_model=Product)
async def get_product(product_id: int):
    for product in sample_products:
        if product["product_id"] == product_id:
            return product

    raise HTTPException(
        status_code=404,
        detail=f"Product with ID {product_id} was not found",
    )


@app.get("/products/search", response_model=List[Product])
async def search_products(
    keyword: str = Query(..., description="Keyword for product search"),
    category: Optional[str] = Query(None, description="Optional product category filter"),
    limit: int = Query(10, ge=1, description="Maximum number of results"),
):
    results = []
    for product in sample_products:
        if keyword.lower() not in product["name"].lower():
            continue
        if category and product["category"] != category:
            continue
        results.append(product)
        if len(results) >= limit:
            break
    return results
