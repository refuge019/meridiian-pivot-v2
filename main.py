from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

products = [
    {
        "id": 1,
        "name": "Nike Air Max",
        "stock": 15
    },
    {
        "id": 2,
        "name": "Adidas Samba",
        "stock": 8
    }
]


class Product(BaseModel):
    name: str
    stock: int


@app.get("/")
def home():
    return {
        "message": "Northstar inventory system is running",
        "status": "operational"
    }


@app.get("/products")
def get_products():
    return {
        "products": products
    }


@app.post("/products")
def create_product(product: Product):

    new_product = {
        "id": len(products) + 1,
        "name": product.name,
        "stock": product.stock
    }

    products.append(new_product)

    return new_product


@app.get("/products/{product_id}")
def get_product(product_id: int):

    for product in products:
        if product["id"] == product_id:
            return product

    raise HTTPException(
        status_code=404,
        detail="Product not found"
    )


@app.put("/products/{product_id}")
def update_product(product_id: int, product: Product):

    for existing_product in products:
        if existing_product["id"] == product_id:

            existing_product["name"] = product.name
            existing_product["stock"] = product.stock

            return existing_product

    raise HTTPException(
        status_code=404,
        detail="Product not found"
    )


@app.delete("/products/{product_id}")
def delete_product(product_id: int):

    for product in products:
        if product["id"] == product_id:

            products.remove(product)

            return {
                "message": "Product deleted"
            }

    raise HTTPException(
        status_code=404,
        detail="Product not found"
    )


@app.get("/products/{product_id}/availability")
def check_availability(product_id: int):

    for product in products:

        if product["id"] == product_id:

            return {
                "product": product["name"],
                "available": product["stock"] > 0,
                "stock": product["stock"]
            }

    raise HTTPException(
        status_code=404,
        detail="Product not found"
    )