"""
Main CLI module for CommerceX.
"""
import asyncio
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import click
import uvicorn
from rich.console import Console
from rich.table import Table

from commercex import __version__
from commercex.core.config import settings

console = Console()


@click.group()
@click.version_option(version=__version__)
def cli():
    """CommerceX CLI - E-commerce framework management tool."""
    pass


@cli.command()
@click.argument("project_name")
@click.option("--directory", "-d", help="Directory to create the project in")
@click.option(
    "--db",
    type=click.Choice(["sqlite", "postgresql"], case_sensitive=False),
    default="sqlite",
    help="Database to configure for the project (default: sqlite)",
)
@click.option(
    "--db-url",
    help="Database URL to put in .env (overrides --db)",
)
def create(project_name: str, directory: Optional[str] = None, db: str = "sqlite", db_url: Optional[str] = None):
    """Create a new CommerceX project."""
    if directory:
        project_dir = Path(directory) / project_name
    else:
        project_dir = Path.cwd() / project_name
    
    if project_dir.exists():
        console.print(f"[bold red]Error:[/] Directory {project_dir} already exists")
        sys.exit(1)
    
    try:
        # Create project directory
        project_dir.mkdir(parents=True)
        
        # Create basic structure
        (project_dir / "app").mkdir()
        (project_dir / "app" / "__init__.py").touch()
        
        # Create main.py
        with open(project_dir / "app" / "main.py", "w") as f:
            f.write("""from fastapi import FastAPI
from commercex.main import create_application

app = create_application()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
""")
        
        # Create settings.py
        with open(project_dir / "app" / "settings.py", "w") as f:
            f.write("""from commercex.core.config import Settings

# Override CommerceX settings here
settings = Settings(
    PROJECT_NAME="My CommerceX Project",
    API_V1_STR="/api/v1",
    # Add your custom settings here
)
""")
        
        # Create requirements.txt (include ORM and migration tools)
        with open(project_dir / "requirements.txt", "w") as f:
            f.write(f"commercex=={__version__}\n")
            f.write("uvicorn>=0.15.0,<0.16.0\n")
            f.write("tortoise-orm>=0.20.0\n")
            f.write("aerich>=0.9.2\n")
            f.write("aiosqlite>=0.19.0\n")
            # Include asyncpg to allow Postgres out of the box
            f.write("asyncpg>=0.29.0\n")
        
        # Create README.md
        with open(project_dir / "README.md", "w") as f:
            f.write(f"# {project_name}\n\n")
            f.write("A CommerceX project\n\n")
            f.write("## Getting Started\n\n")
            f.write("1. Install dependencies:\n")
            f.write("```\npip install -r requirements.txt\n```\n\n")
            f.write("2. Run the development server:\n")
            f.write("```\npython -m app.main\n```\n\n")
        
        # Database selection and .env creation
        if not db_url:
            if db.lower() == "sqlite":
                db_url = "sqlite://db.sqlite3"
            elif db.lower() == "postgresql":
                db_url = "postgres://postgres:postgres@localhost:5432/commercex"
        # Write .env with DATABASE_URL
        with open(project_dir / ".env", "w") as f:
            f.write(f"DATABASE_URL={db_url}\n")
            f.write("# SECRET_KEY=change_me\n")

        console.print(f"[bold green]Success:[/] Created CommerceX project '{project_name}'")
        console.print(f"\nTo get started:")
        console.print(f"  cd {project_name}")
        console.print(f"  pip install -r requirements.txt")
        console.print(f"  # Edit .env if needed (DATABASE_URL)")
        console.print(f"  python -m app.main")
        
    except Exception as e:
        console.print(f"[bold red]Error:[/] Failed to create project: {e}")
        # Clean up if something went wrong
        if project_dir.exists():
            shutil.rmtree(project_dir)
        sys.exit(1)


@cli.command()
@click.option("--host", "-h", default="127.0.0.1", help="Host to bind the server to")
@click.option("--port", "-p", default=8000, help="Port to bind the server to")
@click.option("--reload", is_flag=True, help="Enable auto-reload")
def run(host: str, port: int, reload: bool):
    """Run the CommerceX development server."""
    try:
        console.print(f"[bold green]Starting CommerceX server[/] at http://{host}:{port}")
        uvicorn.run(
            "commercex.main:app",
            host=host,
            port=port,
            reload=reload,
        )
    except Exception as e:
        console.print(f"[bold red]Error:[/] {e}")
        sys.exit(1)


@cli.command()
@click.argument("name")
def create_plugin(name: str):
    """Create a new CommerceX plugin."""
    plugin_dir = Path.cwd() / name
    
    if plugin_dir.exists():
        console.print(f"[bold red]Error:[/] Directory {plugin_dir} already exists")
        sys.exit(1)
    
    try:
        # Create plugin directory
        plugin_dir.mkdir()
        
        # Create __init__.py with plugin config
        with open(plugin_dir / "__init__.py", "w") as f:
            f.write(f'''"""
{name.capitalize()} plugin for CommerceX.
"""
from commercex.core.config import PluginConfig

plugin_config = PluginConfig(
    name="{name}",
    version="0.1.0",
    description="{name.capitalize()} plugin for CommerceX",
    author="",
    author_email="",
    routes=[],
    middleware=[],
)
''')
        
        # Create models.py
        with open(plugin_dir / "models.py", "w") as f:
            f.write('''"""
Models for the plugin.
"""
from tortoise import fields
from tortoise.models import Model

# Define your models here
''')
        
        # Create routes.py
        with open(plugin_dir / "routes.py", "w") as f:
            f.write('''"""
API routes for the plugin.
"""
from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def root():
    """Root endpoint for the plugin."""
    return {"message": "Plugin is working!"}
''')
        
        # Create README.md
        with open(plugin_dir / "README.md", "w") as f:
            f.write(f"# {name.capitalize()}\n\n")
            f.write("A CommerceX plugin\n\n")
            f.write("## Installation\n\n")
            f.write("1. Install the plugin:\n")
            f.write("```\npip install -e .\n```\n\n")
            f.write("2. Add the plugin to your CommerceX settings:\n")
            f.write("```python\n")
            f.write("# In your settings.py\n")
            f.write(f'INSTALLED_PLUGINS = ["commercex_plugin_{name}"]\n')
            f.write("```\n\n")
        
        # Create setup.py
        with open(plugin_dir / "setup.py", "w") as f:
            f.write(f'''from setuptools import setup, find_packages

setup(
    name="commercex-plugin-{name}",
    version="0.1.0",
    description="{name.capitalize()} plugin for CommerceX",
    author="",
    author_email="",
    packages=find_packages(),
    install_requires=[
        "commercex",
    ],
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
    ],
)
''')
        
        console.print(f"[bold green]Success:[/] Created CommerceX plugin '{name}'")
        console.print(f"\nTo install the plugin:")
        console.print(f"  cd {name}")
        console.print(f"  pip install -e .")
        console.print(f"  # Add '{name}' to INSTALLED_PLUGINS in your settings")
        
    except Exception as e:
        console.print(f"[bold red]Error:[/] Failed to create plugin: {e}")
        # Clean up if something went wrong
        if plugin_dir.exists():
            shutil.rmtree(plugin_dir)
        sys.exit(1)


@cli.command()
def list_plugins():
    """List installed CommerceX plugins."""
    table = Table(title="Installed Plugins")
    
    table.add_column("Name", style="cyan")
    table.add_column("Version", style="green")
    table.add_column("Description", style="yellow")
    
    if not settings.INSTALLED_PLUGINS:
        console.print("[yellow]No plugins installed[/]")
        return
    
    for plugin_name in settings.INSTALLED_PLUGINS:
        try:
            plugin_module = __import__(plugin_name)
            plugin_config = getattr(plugin_module, "plugin_config", None)
            
            if plugin_config:
                table.add_row(
                    plugin_config.name,
                    plugin_config.version,
                    plugin_config.description,
                )
            else:
                table.add_row(plugin_name, "Unknown", "No plugin_config found")
        except ImportError:
            table.add_row(plugin_name, "Error", "Failed to import plugin")
    
    console.print(table)


# Database migration commands
@cli.group()
def db():
    """Database management commands."""
    pass


@db.command()
@click.option("--name", "-n", help="Migration name")
def makemigrations(name: Optional[str] = None):
    """Create new database migrations."""
    try:
        from aerich import Command
        from commercex.db.base import get_tortoise_config

        # Generate migration name if not provided
        if not name:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name = f"migration_{timestamp}"
        
        console.print(f"[bold blue]Creating migration:[/] {name}")
        # Build tortoise configuration dict for Aerich
        config = get_tortoise_config()
        # Run aerich migrate command using dict config (avoids ini parsing issues)
        command = Command(tortoise_config=config, app="models")
        
        async def run_migrate():
            await command.init()
            result = await command.migrate(name=name)
            if result:
                console.print(f"[bold green]Success:[/] Migration '{name}' created")
            else:
                console.print("[yellow]No changes detected[/]")
        
        asyncio.run(run_migrate())
        
    except ImportError:
        console.print("[bold red]Error:[/] aerich not installed. Install with: pip install aerich")
    except Exception as e:
        console.print(f"[bold red]Error:[/] {e}")


@db.command()
def migrate():
    """Apply pending migrations."""
    try:
        from aerich import Command
        from commercex.db.base import get_tortoise_config

        console.print("[bold blue]Applying migrations...[/]")
        # Use dict config directly to avoid ini parsing issues
        config = get_tortoise_config()
        command = Command(tortoise_config=config, app="models")
        
        async def run_upgrade():
            await command.init()
            result = await command.upgrade()
            if result:
                console.print("[bold green]Success:[/] Migrations applied")
            else:
                console.print("[yellow]No pending migrations[/]")
        
        asyncio.run(run_upgrade())
        
    except ImportError:
        console.print("[bold red]Error:[/] aerich not installed. Install with: pip install aerich")
    except Exception as e:
        console.print(f"[bold red]Error:[/] {e}")


@db.command()
def init():
    """Initialize database migrations."""
    try:
        from aerich import Command
        from commercex.db.base import get_tortoise_config
        
        # Create aerich configuration
        config = get_tortoise_config()
        
        # Create migrations directory
        migrations_dir = Path("migrations")
        migrations_dir.mkdir(exist_ok=True)
        
        console.print("[bold blue]Initializing database migrations...[/]")
        
        command = Command(tortoise_config=config, app="models")
        
        async def run_init():
            await command.init_db(safe=True)
            console.print("[bold green]Success:[/] Database migrations initialized")
            console.print("Run 'commercex db makemigrations' to create your first migration")
        
        asyncio.run(run_init())
        
    except ImportError:
        console.print("[bold red]Error:[/] aerich not installed. Install with: pip install aerich")
    except Exception as e:
        console.print(f"[bold red]Error:[/] {e}")


@db.command()
def status():
    """Show migration status."""
    try:
        from aerich import Command
        from commercex.db.base import get_tortoise_config
        
        config = get_tortoise_config()
        command = Command(tortoise_config=config, app="models")
        
        async def show_status():
            await command.init()
            
            # Get migration history
            history = await command.history()

            if not history:
                console.print("[yellow]No migrations found[/]")
                return

            table = Table(title="Migration Status")
            table.add_column("Entry", style="cyan")
            table.add_column("Details", style="green")

            for item in history:
                # Handle various possible structures returned by Aerich
                if isinstance(item, dict):
                    version = str(item.get("version", "?"))
                    name = item.get("name") or item.get("app") or "unknown"
                    applied = "✓" if item.get("upgrade_sql") else "✗"
                    table.add_row(version, f"{name} ({applied})")
                elif hasattr(item, "version"):
                    # Some versions may return objects with attributes
                    version = str(getattr(item, "version", "?"))
                    name = getattr(item, "app", getattr(item, "name", "unknown"))
                    applied = "✓" if getattr(item, "upgrade_sql", None) else "✗"
                    table.add_row(version, f"{name} ({applied})")
                else:
                    # Fallback: print the string representation
                    table.add_row("-", str(item))

            console.print(table)
        
        asyncio.run(show_status())
        
    except ImportError:
        console.print("[bold red]Error:[/] aerich not installed. Install with: pip install aerich")
    except Exception as e:
        console.print(f"[bold red]Error:[/] {e}")


@db.command()
@click.option("--version", "-v", help="Migration version to rollback to")
def rollback(version: Optional[str] = None):
    """Rollback database migrations."""
    try:
        from aerich import Command
        from commercex.db.base import get_tortoise_config
        
        if not version:
            console.print("[bold red]Error:[/] Please specify a version to rollback to")
            return
        
        console.print(f"[bold blue]Rolling back to version:[/] {version}")
        config = get_tortoise_config()
        command = Command(tortoise_config=config, app="models", location="./migrations", src_folder="./")
        
        async def run_rollback():
            await command.init()
            result = await command.downgrade(version=int(version))
            if result:
                console.print(f"[bold green]Success:[/] Rolled back to version {version}")
            else:
                console.print("[yellow]No rollback performed[/]")
        
        asyncio.run(run_rollback())
        
    except ImportError:
        console.print("[bold red]Error:[/] aerich not installed. Install with: pip install aerich")
    except ValueError:
        console.print("[bold red]Error:[/] Version must be a number")
    except Exception as e:
        console.print(f"[bold red]Error:[/] {e}")


@db.command()
def reset():
    """Reset database (WARNING: This will delete all data!)."""
    if not click.confirm("This will delete ALL data in your database. Are you sure?"):
        console.print("[yellow]Operation cancelled[/]")
        return
    
    try:
        from commercex.db.base import init_db, close_db_connections
        from tortoise import Tortoise
        
        console.print("[bold red]Resetting database...[/]")
        
        async def reset_db():
            await init_db(generate_schemas=False)
            await Tortoise.generate_schemas(safe=False)
            await close_db_connections()
            console.print("[bold green]Success:[/] Database reset complete")
        
        asyncio.run(reset_db())
        
    except Exception as e:
        console.print(f"[bold red]Error:[/] {e}")


@db.command()
def shell():
    """Open database shell."""
    try:
        import subprocess
        
        db_url = os.getenv("DATABASE_URL", "sqlite://db.sqlite3")
        
        if db_url.startswith("sqlite"):
            # Extract database file path
            db_file = db_url.replace("sqlite://", "")
            console.print(f"[bold blue]Opening SQLite shell for:[/] {db_file}")
            subprocess.run(["sqlite3", db_file])
        elif db_url.startswith("postgresql"):
            console.print("[bold blue]Opening PostgreSQL shell...[/]")
            subprocess.run(["psql", db_url])
        elif db_url.startswith("mysql"):
            console.print("[bold blue]Opening MySQL shell...[/]")
            subprocess.run(["mysql", db_url])
        else:
            console.print(f"[bold red]Error:[/] Unsupported database type: {db_url}")
            
    except FileNotFoundError as e:
        console.print(f"[bold red]Error:[/] Database client not found: {e}")
    except Exception as e:
        console.print(f"[bold red]Error:[/] {e}")


@db.command()
def seed():
    """Seed database with sample data."""
    try:
        from commercex.db.base import init_db, close_db_connections
        
        console.print("[bold blue]Seeding database with sample data...[/]")
        
        async def seed_data():
            await init_db()
            
            # Import models from actual modules
            from commercex.products.models import Product, Category
            from commercex.customers.models import Customer
            
            # Create sample categories
            electronics = await Category.create(
                name="Electronics",
                description="Electronic devices and gadgets",
                is_active=True
            )
            
            clothing = await Category.create(
                name="Clothing",
                description="Fashion and apparel",
                is_active=True
            )
            
            # Create sample products
            await Product.create(
                name="Smartphone",
                description="Latest smartphone with advanced features",
                base_price=699.99,
                sku="PHONE-001",
                category=electronics,
                is_active=True
            )
            
            await Product.create(
                name="T-Shirt",
                description="Comfortable cotton t-shirt",
                base_price=29.99,
                sku="SHIRT-001",
                category=clothing,
                is_active=True
            )
            
            # Create sample customer
            await Customer.create(
                email="john.doe@example.com",
                first_name="John",
                last_name="Doe",
                is_active=True
            )
            
            await close_db_connections()
            console.print("[bold green]Success:[/] Sample data created")
        
        asyncio.run(seed_data())
        
    except Exception as e:
        console.print(f"[bold red]Error:[/] {e}")


if __name__ == "__main__":
    cli()