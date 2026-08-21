from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

products = []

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
    products.append(product)
    return product