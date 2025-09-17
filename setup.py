#!/usr/bin/env python3
"""
FastAPI Beast Setup Script
Optimized for Termux ARM64 environment
"""

from setuptools import setup, find_packages
import os

# Read requirements
with open('requirements.txt', 'r') as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

# Read long description if exists
long_description = "High-performance API processing library optimized for Termux ARM64 environment"
try:
    with open('README.md', 'r', encoding='utf-8') as f:
        long_description = f.read()
except FileNotFoundError:
    pass

setup(
    name="fastapi-beast",
    version="1.0.0",
    author="FastAPI Beast Team",
    author_email="fastapi.beast@example.com",
    description="High-performance API processing library optimized for mobile environments",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/fastapi-beast/fastapi-beast",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Internet :: WWW/HTTP :: HTTP Servers",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    keywords="api, http, performance, mobile, termux, arm64",
    project_urls={
        "Bug Reports": "https://github.com/fastapi-beast/fastapi-beast/issues",
        "Source": "https://github.com/fastapi-beast/fastapi-beast",
    },
)
