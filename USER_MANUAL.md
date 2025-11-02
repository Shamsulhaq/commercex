# CommerceX Framework User Manual

CommerceX is a developer-first e-commerce framework that provides models, services, APIs, and a CLI to help you build modern commerce applications quickly.

## Overview

- Build FastAPI apps using ready-made e-commerce building blocks
- Import models and services directly from `commercex`
- Use the bundled API router for common endpoints
- Manage your app with the `commercex` CLI
- Extend with plugins and custom modules

## Requirements

- Python `>=3.9`
- Recommended: a virtual environment (e.g., `venv`)

## Installation

- Local (editable) install:
  - `python3 -m venv .venv`
  - `source .venv/bin/activate`
  - `pip install -e .`

## Quick Start

- Create a minimal FastAPI app:
  - `from fastapi import FastAPI`
  - `from commercex.api import api_router`
  - `app = FastAPI(title="My CommerceX App")`
  - `app.include_router(api_router, prefix="/api/v1")`
  - Run: `uvicorn your_module:app --reload`

## Using the CLI

- `commercex create <project_name>`: Scaffold a new project
- `commercex run --host 127.0.0.1 --port 8000 --reload`: Launch dev server
- `commercex create_plugin <name>`: Scaffold a plugin
- `commercex list_plugins`: List configured plugins
- Additional commands:
  - `commercex info`: Show framework info
  - `commercex generate_module <module_name>`: Generate a module skeleton

## Application Factory

- Import and use the app factory:
  - `from commercex.main import create_application`
  - `app = create_application()`
  - Includes:
    - CORS configuration
    - API router mount at `settings.API_V1_STR` (default `/api/v1`)
    - Plugin loader hooks
    - DB init/shutdown events
    - Global exception handler

## Configuration

- Settings live in `commercex.core.config.Settings`
- Example override:
  - `from commercex.core.config import Settings`
  - `settings = Settings(PROJECT_NAME="My Shop", API_V1_STR="/api/v1")`
- Key fields:
  - `PROJECT_NAME`, `API_V1_STR`, `SECRET_KEY`
  - `ACCESS_TOKEN_EXPIRE_MINUTES`
  - `BACKEND_CORS_ORIGINS` (list of origins)
  - `PLUGINS_ENABLED`, `INSTALLED_PLUGINS`

## Models

- Import consolidated models from `commercex.models`:
  - Product domain: `Product`, `Category`, `ProductVariant`, `Inventory`, `Warehouse`, `ProductAttribute`, `ProductAttributeValue`, `ProductImage`
  - Customer domain: `Customer`, `Address`, `CustomerGroup`
  - Order/cart domain: `Order`, `OrderItem`, `OrderStatus`, `PaymentStatus`, `Cart`, `CartItem`
- Example (async):
  - `from commercex.models import Product`
  - `product = await Product.create(name="Shirt", sku="SKU-001", base_price=29.99, is_active=True)`

## Services

- Import services from `commercex.services`:
  - `from commercex.services import ProductService`
- Example usage (async):
  - `products = await ProductService.list_products(skip=0, limit=10, filters={"is_active": True})`
  - `p = await ProductService.create_product({"name": "Hat", "sku": "HAT-001", "base_price": 14.99})`

## API Router

- Import the shared router:
  - `from commercex.api import api_router`
  - `app.include_router(api_router, prefix="/api/v1")`
- Included endpoints (out of the box):
  - `auth` (authentication)
  - `products` (product management)
  - Note: some endpoints mentioned in older docs (e.g., `categories`, `customers`, `orders`, `carts`) may not yet be included by default. Integrate custom routers as needed.

## Database

- Tortoise ORM initialization happens on app startup via `init_db`
- Default behavior generates schemas on first run (dev convenience)
- Override or configure DB in your project settings if needed
- The app reads `DATABASE_URL` from `.env`
- Default SQLite: `sqlite://db.sqlite3`
- PostgreSQL example: `postgres://postgres:postgres@localhost:5432/commercex`

## Plugins

- Enable plugins via settings:
  - `PLUGINS_ENABLED = True`
  - `INSTALLED_PLUGINS = ["your_plugin_module"]`
- Create a plugin skeleton:
  - `commercex create_plugin <name>`
  - Adds `plugin_config`, `models.py`, `routes.py`, `README.md`

## Project Scaffolding

- `commercex create myshop` creates:
  - `app/main.py` (starts FastAPI with CommerceX)
  - `app/settings.py` (override base `Settings`)
  - `.env` with `DATABASE_URL` (SQLite by default)
  - Run with: `uvicorn app.main:app --reload`

### Database Selection During Scaffold

- SQLite (default): `commercex create myshop`
- PostgreSQL: `commercex create myshop --db postgresql`
- Custom URL: `commercex create myshop --db-url "postgres://user:pass@localhost:5432/mydb"`
- The scaffold writes `.env` with `DATABASE_URL` which the app reads.

## Database Migrations

CommerceX includes comprehensive database migration commands using Aerich (Tortoise ORM's migration tool):

### Initialize Migrations
```bash
commercex db init
```
- Sets up migration infrastructure
- Creates `migrations/` directory

### Create Migrations
```bash
# Auto-generate migration name
commercex db makemigrations

# Custom migration name
commercex db makemigrations --name "add_user_table"
```
- Detects model changes and creates migration files
- Generates timestamped migration names if not specified

### Apply Migrations
```bash
commercex db migrate
```
- Applies all pending migrations to the database
- Updates database schema to match current models

### Migration Status
```bash
commercex db status
```
- Shows migration history and status
- Displays which migrations have been applied

### Rollback Migrations
```bash
commercex db rollback --version 1
```
- Rolls back database to a specific migration version
- **Warning**: This can result in data loss

### Reset Database
```bash
commercex db reset
```
- **DANGER**: Completely resets the database
- Deletes all data and recreates schema
- Requires confirmation prompt

### Database Shell
```bash
commercex db shell
```
- Opens interactive database shell
- Supports SQLite, PostgreSQL, and MySQL
- Requires appropriate database client installed

### Seed Sample Data
```bash
commercex db seed
```
- Populates database with sample data
- Creates example categories, products, and customers
- Useful for development and testing

## Running the Server

- Using CLI:
  - `commercex run --host 127.0.0.1 --port 8000 --reload`
- Using uvicorn directly:
  - `uvicorn commercex.main:app --reload`

## Troubleshooting

- “externally managed environment” when installing:
  - Use a venv: `python3 -m venv .venv && source .venv/bin/activate && pip install -e .`
- Import error like `cannot import name 'categories'`:
  - Ensure you’re on the latest version; current default router includes `auth` and `products` only.
  - Add or remove routers in `commercex/api/v1/api.py` as needed.
- Missing packages (e.g., `pydantic-settings`):
  - `pip install pydantic-settings`

## Example App

```python
from fastapi import FastAPI
from commercex.api import api_router

app = FastAPI(title="My CommerceX App")
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "CommerceX up"}
```

Run with: `uvicorn your_module:app --reload`

## Versioning

- Framework version is exposed via `commercex.__version__`
- CLI shows version with `commercex info`

## License

- MIT