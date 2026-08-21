# meridian-
# Meridian Pivot — Northstar Retail Inventory MVP

## 1. Project Overview

This project is a Minimum Viable Product (MVP) for a fictional company called **Northstar Retail Co.**

The system allows customer-support staff to check whether a product is currently available in the warehouse.

The original requirement was:

> Check the warehouse every five minutes, store the latest stock information, and allow support staff to ask whether a product is available.

### Original Architecture

```text
Warehouse
    ↓
Polling Service
    ↓
SQLite Database
    ↓
FastAPI REST API
    ↓
Support Staff
```

---

# 2. Technology Stack

* Python 3.13
* FastAPI
* Uvicorn
* Pydantic
* SQLite
* Git
* GitHub
* Swagger / OpenAPI

---

# 3. Project Structure

```text
Meridian-pivot/
│
├── main.py
├── warehouse.py
├── database.py
├── polling.py
├── inventory.db
├── README.md
└── .gitignore
```

---

# 4. Day 1–2: REST API Learning

The first stage of the project focused on learning REST APIs independently using Python and FastAPI.

The main concepts I learned were:

* Client and server
* HTTP
* REST APIs
* Endpoints
* GET requests
* POST requests
* JSON
* Request bodies
* Path parameters
* Query parameters
* HTTP status codes
* CRUD
* Pydantic validation
* API error handling
* Swagger/OpenAPI documentation

The objective was not only to make the code work, but to understand how requests move between a client and a backend server.

---

# 5. Day 1–2 Learning Process and Mistakes

## Mistake 1 — Understanding the First FastAPI Endpoint

My first endpoint was:

```python
@app.get("/")
def home():
    return {
        "message": "Northstar inventory system is running",
        "status": "operational"
    }
```

At first, I interpreted:

```python
@app.get("/")
```

as essentially telling the application to "get the home page."

I also initially thought that anything between quotation marks automatically determined what Swagger would display as the response.

Through testing the endpoint and looking at the generated Swagger documentation, I learned that:

* `@app.get()` is a route decorator.
* `"/"` is the URL path.
* `GET` is the HTTP method.
* `def home()` defines the Python function that runs when that route receives a request.
* The returned Python dictionary is converted into a JSON response.

---

## Mistake 2 — Understanding POST Requests

I initially thought that because GET was written as:

```python
@app.get("/products")
```

a POST request would need to contain the product information directly inside the route, something like:

```python
@app.post("/products/Nike/Something")
```

I later understood that the endpoint defines **where the request goes**, while the request body contains the information being sent.

For example:

```python
@app.post("/products")
def create_product(product: Product):
    products.append(product)
    return product
```

The product data is sent as JSON:

```json
{
    "name": "Samsung Galaxy S26",
    "stock": 12
}
```

This helped me understand the difference between an endpoint and the data sent to that endpoint.

---

## Mistake 3 — Sending Invalid JSON

I attempted to send two JSON objects in one request:

```json
{
    "name": "Samsung Galaxy S26",
    "stock": 12
}

{
    "name": "iPhone 17",
    "stock": 7
}
```

The API returned:

```text
422 Unprocessable Content
```

The important part of the error was:

```text
JSON decode error
Extra data
```

I initially thought the API itself was broken.

After investigating the error, I learned that one HTTP request body must contain valid JSON.

For one product, the correct request is:

```json
{
    "name": "Samsung Galaxy S26",
    "stock": 12
}
```

If multiple products are required, they must be represented using an appropriate JSON structure such as an array.

---

## Mistake 4 — Missing Required Path Parameter

When testing:

```text
GET /products/{product_id}/availability
```

Swagger showed:

```text
For 'product_id': Required field is not provided.
```

I initially didn't understand why Swagger was stopping the request.

I learned that:

```python
@app.get("/products/{product_id}/availability")
```

contains a required path parameter.

For example:

```text
/products/1/availability
```

means:

> Check the availability of product with ID 1.

The parameter must be supplied because the API needs to know which product to check.

---

## Mistake 5 — Uvicorn Was Not Recognized

Initially I tried:

```powershell
uvicorn main:app --reload
```

PowerShell returned:

```text
uvicorn : The term 'uvicorn' is not recognized...
```

The FastAPI installation had succeeded, but the Uvicorn executable was not available directly through my PATH.

Instead of reinstalling everything, I investigated the problem and used:

```powershell
python -m uvicorn main:app --reload
```

This successfully started the server:

```text
Uvicorn running on http://127.0.0.1:8000
```

This taught me that Python modules can be executed through the Python interpreter using:

```text
python -m
```

---

## Mistake 6 — Git Repository Conflict

While setting up GitHub, I initially attempted to push the local repository to a remote repository that already contained commits.

Git returned:

```text
! [rejected] main -> main (fetch first)
```

I then encountered a `.gitignore` merge conflict while attempting to reconcile the repositories.

Instead of continuing with a confusing repository state, I reset the local Git setup and created a clean repository history.

The final repository was initialized again and pushed successfully.

This reinforced the importance of understanding repository state before attempting merges or rebases.

---

# 6. Day 2 — Small Inventory REST API

After learning the REST API fundamentals, I built a small inventory API before starting the main Northstar MVP.

The API supported:

* Creating products
* Retrieving products
* Updating stock
* Deleting products
* Checking product availability
* Handling invalid requests
* Handling products that do not exist

This mini-project demonstrated that I understood the core REST API concepts before applying them to the larger MVP.

---

# 7. Day 3 — Northstar Retail MVP

The Day 3 objective was to transform the REST API knowledge into a working inventory system.

The MVP consists of four main components:

```text
Warehouse
    ↓
Polling Service
    ↓
SQLite Database
    ↓
FastAPI REST API
```

---

# 8. Warehouse Simulation

`warehouse.py` simulates the warehouse system.

Example inventory:

```python
warehouse_inventory = [
    {
        "id": 1,
        "name": "Nike Air Max",
        "stock": 15
    },
    {
        "id": 2,
        "name": "Adidas Samba",
        "stock": 8
    },
    {
        "id": 3,
        "name": "Samsung Galaxy S26",
        "stock": 12
    }
]
```

The function:

```python
def get_warehouse_inventory():
    return warehouse_inventory
```

represents retrieving the latest inventory information from the warehouse.

In a production system, this would be replaced by an actual warehouse management system or external API.

---

# 9. Database

SQLite is used to persist inventory information.

The database contains a `products` table:

```text
products
├── id
├── name
└── stock
```

Example database records:

```text
1 | Nike Air Max       | 15
2 | Adidas Samba       | 8
3 | Samsung Galaxy S26 | 12
```

The database provides persistent storage instead of keeping inventory only in memory.

---

# 10. Polling Service

The polling service retrieves inventory from the simulated warehouse and synchronizes it with SQLite.

The intended production interval is:

```python
time.sleep(300)
```

because:

```text
300 seconds = 5 minutes
```

During development, I temporarily used:

```python
time.sleep(10)
```

to make testing faster.

The synchronization process is:

```text
Get warehouse inventory
        ↓
Connect to database
        ↓
Update products
        ↓
Commit changes
        ↓
Close database connection
        ↓
Wait
        ↓
Repeat
```

---

# 11. FastAPI REST API

The FastAPI application provides the interface through which support staff can interact with the inventory system.

## GET `/`

Checks whether the system is operational.

Example response:

```json
{
    "message": "Northstar inventory system is running",
    "status": "operational"
}
```

---

## GET `/products`

Returns all products stored in the inventory database.

Example response:

```json
{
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
        },
        {
            "id": 3,
            "name": "Samsung Galaxy S26",
            "stock": 12
        }
    ]
}
```

---

## GET `/products/{product_id}/availability`

Checks whether a specific product is available.

Example:

```text
GET /products/1/availability
```

Response:

```json
{
    "product": "Nike Air Max",
    "available": true,
    "stock": 15
}
```

If the product does not exist:

```text
GET /products/999/availability
```

the API returns:

```text
404 Product not found
```

---

# 12. Day 3 Engineering Mistakes

## Mistake 1 — Creating Multiple Sources of Truth

Initially, inventory could exist both in the API's Python list and in the simulated warehouse.

This could create a situation such as:

```text
Warehouse: Nike Air Max = 20
API:       Nike Air Max = 15
```

This created ambiguity about which value was correct.

### Resolution

The warehouse was treated as the source of truth.

The database stores a synchronized copy of the latest warehouse state.

### Lesson

A system should have a clear source of truth for important business data.

---

## Mistake 2 — Forgetting Database Commit

Database changes require:

```python
connection.commit()
```

Without committing the transaction, changes may not be persisted.

### Lesson

Writing data to a database and successfully saving that data are not necessarily the same thing.

---

## Mistake 3 — Confusing Seconds and Minutes

The polling requirement was five minutes.

I initially used a shorter interval during development.

The correct production value is:

```python
time.sleep(300)
```

because:

```text
5 × 60 = 300 seconds
```

### Lesson

Time-based system requirements need to be translated carefully into the units expected by the programming language.

---

## Mistake 4 — Treating a Missing Product as an Unavailable Product

There is an important difference between:

```text
Product exists + stock = 0
```

and:

```text
Product does not exist
```

The first means the product is known but currently unavailable.

The second means the requested product cannot be found.

### Resolution

The API returns:

```text
200
```

with:

```json
{
    "available": false,
    "stock": 0
}
```

when the product exists but has no stock.

For a product that does not exist, the API returns:

```text
404 Product not found
```

### Lesson

Business logic should distinguish between different failure and availability states.

---

# 13. Debugging Approach

Throughout the project, I used the following process when something failed:

```text
Error
  ↓
Read the error message
  ↓
Identify what the system is complaining about
  ↓
Check the relevant documentation
  ↓
Form a hypothesis
  ↓
Change one thing
  ↓
Run the system again
  ↓
Test the result
  ↓
Record the lesson
```

This became an important part of the learning process.

---

# 14. Development Environment

The API can be started using:

```powershell
python -m uvicorn main:app --reload
```

The interactive Swagger documentation is available at:

```text
http://127.0.0.1:8000/docs
```

The database can be initialized using:

```powershell
python database.py
```

The polling service can be started using:

```powershell
python polling.py
```

---

# 15. Definition of Done — Pre-Pivot MVP

The initial MVP is considered complete because:

* [x] REST API created
* [x] Warehouse simulation created
* [x] Polling service created
* [x] Five-minute polling interval defined
* [x] SQLite database created
* [x] Inventory synchronization implemented
* [x] Product retrieval implemented
* [x] Product availability implemented
* [x] Missing products handled
* [x] API tested through Swagger
* [x] Database verified
* [x] Git repository created
* [x] Development history committed to GitHub
* [x] MVP architecture documented

---

# 16. Current Limitations

This is intentionally an MVP.

The current system does not include:

* A frontend dashboard
* User authentication
* Role-based access control
* Production warehouse integration
* Production deployment
* Monitoring
* Alerting
* Advanced database infrastructure
* Real-time inventory updates
* Automated tests
* Production-grade background job management

These features were intentionally excluded so that the MVP could focus on the core requirement.

---

# 17. Git Development History

The project was developed incrementally.

Current commit history:

```text
Day 3: build Northstar inventory polling MVP
Day 2: complete inventory CRUD and error handling
Day 1: add in-memory inventory storage
Day 1: initial FastAPI setup
```

Each commit represents a stage in the evolution of the system.

---

# 18. Pre-Pivot System State

Before the client introduces any change to the requirements, the system works using:

```text
Warehouse
    ↓
Polling every 5 minutes
    ↓
SQLite
    ↓
FastAPI
    ↓
Support Staff
```

The polling architecture is therefore the **baseline architecture** for the Meridian Pivot.

Any changes introduced after this point will be documented separately.

---

# 19. Final Pre-Pivot Status

**Status: MVP COMPLETE**

The Northstar Retail inventory MVP successfully demonstrates:

1. Independent REST API learning
2. Practical FastAPI development
3. Database integration
4. Inventory synchronization
5. Polling
6. API-based product availability checking
7. Error handling
8. Debugging and recovery
9. Incremental Git-based development

The system is now ready for the next phase of the Meridian Pivot assignment.
