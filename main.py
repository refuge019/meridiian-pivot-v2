from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {
        "message": "Northstar inventory system is running",
        "status": "operational"
    }

@app.get("/products")
def get_products():
    return {
        "products": [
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
    }