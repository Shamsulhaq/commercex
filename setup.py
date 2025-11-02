#!/usr/bin/env python
"""Setup script for CommerceX."""

from setuptools import find_packages, setup

setup(
    name="commercex",
    version="0.1.0",
    packages=find_packages(),
    include_package_data=True,
    python_requires=">=3.9",
    install_requires=[
        "fastapi>=0.104.0",
        "uvicorn[standard]>=0.24.0",
        "tortoise-orm>=0.20.0",
        "pydantic>=2.0.0",
        "pydantic-settings>=2.0.0",
        "click>=8.0.0",
        "rich>=13.0.0",
        "aerich>=0.7.0",  # For database migrations
    ],
    entry_points={
        "console_scripts": [
            "commercex=commercex.cli.main:cli",
        ],
    },
)