"""
OpenAPI Code Generator

A flexible code generator for OpenAPI specifications that can generate
API clients, server stubs, and data models for various programming languages.
"""

__version__ = "1.0.0"
__author__ = "Your Name"

from .generator import CodeGenerator
from .parser import OpenAPIParser

__all__ = ["CodeGenerator", "OpenAPIParser"]