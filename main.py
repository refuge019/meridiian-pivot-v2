from fastapi import FastAPI, HTTPException
from database import get_connection, create_table

app = FastAPI()


@app.on_event("startup")
def startup():
    create_table()


@app.get("/")
def home():
    return {
        "message": "Northstar inventory system is running",
        "status": "operational"
    }


@app.get("/products")
def get_products():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT id, name, stock FROM products"
    )

    rows = cursor.fetchall()

    connection.close()

    products = []

    for row in rows:
        products.append({
            "id": row[0],
            "name": row[1],
            "stock": row[2]
        })

    return {
        "products": products
    }


@app.get("/products/{product_id}/availability")
def check_availability(product_id: int):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT id, name, stock FROM products WHERE id = ?",
        (product_id,)
    )

    product = cursor.fetchone()

    connection.close()

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return {
        "product": product[1],
        "available": product[2] > 0,
        "stock": product[2]
    }