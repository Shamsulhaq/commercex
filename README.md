# CommerceX

A developer-first e-commerce framework built with Python (FastAPI) and Tortoise ORM.

## Features

- **Layered Architecture**: API, Service, Data, Plugin, Event Bus, Search, AI, and Integration layers
- **Developer Extensibility**: Overridable models, services, and endpoints
- **E-Commerce Features**: Products, inventory, cart, checkout, orders, payments, and more
- **Plugin & App Store**: Marketplace for developers and tenants
- **Communication System**: WebSocket, notifications, and chatbot integration
- **Search & AI**: Fast product search and recommendation engine
- **Storefront SDK**: React hooks for products, cart, checkout, and authentication
- **Security**: CSRF, XSS, SQL injection protection, rate limiting

## Installation

```bash
pip install commercex
```

## Quick Start

### Create a new project

```bash
# Create a new CommerceX project
commercex create mystore

# Navigate to the project directory
cd mystore

# Start the development server
python -m app.main
```

### Use as a framework in your existing project

```python
# Import models directly
from commercex.models import Product, Customer, Order

# Create a new product
product = await Product.create(
    name="Example Product",
    description="This is an example product",
    base_price=19.99,
    sku="PROD-001",
    is_active=True
)

# Use services
from commercex.services import ProductService

# List products with pagination and filtering
products = await ProductService.list_products(
    skip=0,
    limit=10,
    filters={"is_active": True},
    sort_by="created_at",
    sort_desc=True
)

# Use the API router in your FastAPI app
from fastapi import FastAPI
from commercex.api import api_router

app = FastAPI()
app.include_router(api_router)
```

## Documentation

For detailed documentation, visit [docs.commercex.io](https://docs.commercex.io).

## License

MIT