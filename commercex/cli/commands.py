"""
Additional CLI commands for CommerceX.
"""
import asyncio
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.table import Table

from commercex.core.config import settings

console = Console()


def register_commands(cli):
    """Register additional commands to the CLI group."""
    
    @cli.command()
    def info():
        """Display information about the CommerceX installation."""
        from commercex import __version__
        
        console.print(f"[bold green]CommerceX[/] version: {__version__}")
        console.print(f"Project name: {settings.PROJECT_NAME}")
        console.print(f"API version: {settings.API_V1_STR}")
        console.print(f"Debug mode: {'[green]Enabled[/]' if settings.DEBUG else '[red]Disabled[/]'}")
        console.print(f"Plugin system: {'[green]Enabled[/]' if settings.PLUGINS_ENABLED else '[red]Disabled[/]'}")
        
        if settings.PLUGINS_ENABLED and settings.INSTALLED_PLUGINS:
            console.print(f"\nInstalled plugins: {len(settings.INSTALLED_PLUGINS)}")
            for plugin in settings.INSTALLED_PLUGINS:
                console.print(f"  - {plugin}")
    
    @cli.command()
    @click.argument("module_name")
    def generate_module(module_name):
        """Generate a new module with basic structure."""
        import os
        from pathlib import Path
        
        try:
            # Create module directory
            module_dir = Path("commercex") / module_name
            os.makedirs(module_dir, exist_ok=True)
            
            # Create __init__.py
            with open(module_dir / "__init__.py", "w") as f:
                f.write(f'"""\n{module_name.capitalize()} module for CommerceX.\n"""\n')
            
            # Create models.py
            with open(module_dir / "models.py", "w") as f:
                f.write(f'"""\n{module_name.capitalize()} models for CommerceX.\n"""\n')
                f.write('from tortoise import fields\nfrom tortoise.models import Model\n\n')
                f.write(f'# Define your {module_name} models here\n')
            
            # Create service.py
            with open(module_dir / "service.py", "w") as f:
                f.write(f'"""\n{module_name.capitalize()} service for CommerceX.\n"""\n')
                f.write('from typing import Dict, List, Optional\n\n')
                f.write(f'# Define your {module_name} service here\n')
            
            # Create API directory and files
            api_dir = Path("commercex") / "api" / "v1" / "endpoints"
            os.makedirs(api_dir, exist_ok=True)
            
            with open(api_dir / f"{module_name}.py", "w") as f:
                f.write(f'"""\n{module_name.capitalize()} API endpoints for CommerceX.\n"""\n')
                f.write('from fastapi import APIRouter, Depends, HTTPException\n\n')
                f.write(f'router = APIRouter(prefix="/{module_name}", tags=["{module_name}"])\n\n')
                f.write('@router.get("/")\n')
                f.write(f'async def list_{module_name}():\n')
                f.write(f'    """List all {module_name}."""\n')
                f.write('    return {"message": "Not implemented yet"}\n')
            
            console.print(f"[bold green]Success:[/] Generated module '{module_name}'")
            
        except Exception as e:
            console.print(f"[bold red]Error:[/] Failed to generate module: {e}")
    
    @cli.command()
    def check_system():
        """Check system requirements and configuration."""
        import sys
        import pkg_resources
        
        console.print("[bold]System Check[/]")
        
        # Check Python version
        python_version = sys.version.split()[0]
        required_python = "3.8"
        if python_version < required_python:
            console.print(f"[red]✗[/] Python version: {python_version} (required: >= {required_python})")
        else:
            console.print(f"[green]✓[/] Python version: {python_version}")
        
        # Check required packages
        required_packages = {
            "fastapi": "0.68.0",
            "uvicorn": "0.15.0",
            "tortoise-orm": "0.17.8",
            "pydantic": "1.8.2",
        }
        
        for package, version in required_packages.items():
            try:
                installed_version = pkg_resources.get_distribution(package).version
                if installed_version >= version:
                    console.print(f"[green]✓[/] {package}: {installed_version}")
                else:
                    console.print(f"[yellow]⚠[/] {package}: {installed_version} (recommended: >= {version})")
            except pkg_resources.DistributionNotFound:
                console.print(f"[red]✗[/] {package}: Not installed")
        
        # Check database connection
        try:
            from commercex.db.base import get_tortoise_config
            config = get_tortoise_config()
            console.print(f"[green]✓[/] Database configuration found")
        except Exception as e:
            console.print(f"[red]✗[/] Database configuration error: {e}")
        
        # Check if running in development mode
        if settings.DEBUG:
            console.print("[yellow]⚠[/] Running in DEBUG mode - not recommended for production")
        
        console.print("\nSystem check complete.")
    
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
            
            # Initialize aerich if not already done
            aerich_config_path = Path("aerich.ini")
            if not aerich_config_path.exists():
                console.print("[yellow]Aerich not initialized. Run 'commercex db init' first.[/]")
                return
            
            # Generate migration name if not provided
            if not name:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                name = f"migration_{timestamp}"
            
            console.print(f"[bold blue]Creating migration:[/] {name}")
            
            # Run aerich migrate command
            command = Command(tortoise_config="aerich.ini", app="models")
            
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
            
            aerich_config_path = Path("aerich.ini")
            if not aerich_config_path.exists():
                console.print("[yellow]Aerich not initialized. Run 'commercex db init' first.[/]")
                return
            
            console.print("[bold blue]Applying migrations...[/]")
            
            command = Command(tortoise_config="aerich.ini", app="models")
            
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
            
            # Create aerich.ini file
            aerich_config = f"""[aerich]
tortoise_orm = aerich.ini
location = ./migrations
src_folder = ./
"""
            
            with open("aerich.ini", "w") as f:
                f.write(aerich_config)
            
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
            
            aerich_config_path = Path("aerich.ini")
            if not aerich_config_path.exists():
                console.print("[yellow]Aerich not initialized. Run 'commercex db init' first.[/]")
                return
            
            command = Command(tortoise_config="aerich.ini", app="models")
            
            async def show_status():
                await command.init()
                
                # Get migration history
                history = await command.history()
                
                if not history:
                    console.print("[yellow]No migrations found[/]")
                    return
                
                table = Table(title="Migration Status")
                table.add_column("Version", style="cyan")
                table.add_column("Name", style="green")
                table.add_column("Applied", style="yellow")
                
                for migration in history:
                    table.add_row(
                        str(migration.version),
                        migration.app,
                        "✓" if migration.upgrade_sql else "✗"
                    )
                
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
            
            aerich_config_path = Path("aerich.ini")
            if not aerich_config_path.exists():
                console.print("[yellow]Aerich not initialized. Run 'commercex db init' first.[/]")
                return
            
            if not version:
                console.print("[bold red]Error:[/] Please specify a version to rollback to")
                return
            
            console.print(f"[bold blue]Rolling back to version:[/] {version}")
            
            command = Command(tortoise_config="aerich.ini", app="models")
            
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
                
                # Import models
                from commercex.models import Product, Category, Customer
                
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