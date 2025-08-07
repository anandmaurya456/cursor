"""
Code generator module.

This module contains the main CodeGenerator class that generates code
from OpenAPI specifications using Jinja2 templates.
"""

import os
import re
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
from jinja2 import Environment, FileSystemLoader, Template
from .parser import OpenAPIParser


class CodeGenerator:
    """Main code generator for OpenAPI specifications."""
    
    def __init__(self, template_dir: Optional[Union[str, Path]] = None):
        """Initialize the code generator.
        
        Args:
            template_dir: Directory containing Jinja2 templates
        """
        self.parser = OpenAPIParser()
        self.template_dir = template_dir or self._get_default_template_dir()
        self.env = Environment(
            loader=FileSystemLoader(self.template_dir),
            trim_blocks=False,
            lstrip_blocks=False
        )
        
        # Add custom filters
        self.env.filters['snake_case'] = self._to_snake_case
        self.env.filters['camel_case'] = self._to_camel_case
        self.env.filters['pascal_case'] = self._to_pascal_case
        self.env.filters['kebab_case'] = self._to_kebab_case
        self.env.filters['upper_case'] = lambda s: str(s).upper()
        self.env.filters['lower_case'] = lambda s: str(s).lower()
        self.env.filters['capitalize'] = lambda s: str(s).capitalize()
        
        # Add custom globals
        self.env.globals['get_python_type'] = self.get_python_type
        
    def _get_default_template_dir(self) -> Path:
        """Get the default template directory."""
        current_dir = Path(__file__).parent
        return current_dir / "templates"
    
    def load_spec(self, source: Union[str, Path]) -> Dict[str, Any]:
        """Load OpenAPI specification from file or URL.
        
        Args:
            source: File path or URL to the OpenAPI specification
            
        Returns:
            Parsed OpenAPI specification
        """
        if str(source).startswith(('http://', 'https://')):
            return self.parser.load_from_url(str(source))
        else:
            return self.parser.load_from_file(source)
    
    def generate(
        self,
        spec_source: Union[str, Path],
        output_dir: Union[str, Path],
        template_name: str = "python_client",
        **template_vars
    ) -> None:
        """Generate code from OpenAPI specification.
        
        Args:
            spec_source: Path or URL to OpenAPI specification
            output_dir: Directory to write generated code
            template_name: Name of the template to use
            **template_vars: Additional variables to pass to templates
        """
        # Load the specification
        spec = self.load_spec(spec_source)
        
        # Prepare template variables
        context = self._prepare_context(spec, **template_vars)
        
        # Generate code files
        self._generate_files(context, output_dir, template_name)
    
    def _prepare_context(self, spec: Dict[str, Any], **extra_vars) -> Dict[str, Any]:
        """Prepare template context from OpenAPI specification.
        
        Args:
            spec: OpenAPI specification dictionary
            **extra_vars: Additional template variables
            
        Returns:
            Template context dictionary
        """
        context = {
            'spec': spec,
            'info': self.parser.get_info(),
            'servers': self.parser.get_servers(),
            'paths': self.parser.get_paths(),
            'components': self.parser.get_components(),
            'schemas': self.parser.get_schemas(),
            'operations': self.parser.get_operations(),
            'models': self.parser.get_models(),
            'api_name': self._get_api_name(),
            'api_version': self._get_api_version(),
            'base_url': self._get_base_url(),
        }
        
        # Add extra variables
        context.update(extra_vars)
        
        return context
    
    def _get_api_name(self) -> str:
        """Get API name from specification."""
        info = self.parser.get_info()
        title = info.get('title', 'API')
        return self._to_snake_case(title)
    
    def _get_api_version(self) -> str:
        """Get API version from specification."""
        info = self.parser.get_info()
        return info.get('version', '1.0.0')
    
    def _get_base_url(self) -> str:
        """Get base URL from specification."""
        servers = self.parser.get_servers()
        if servers:
            return servers[0].get('url', '')
        return ''
    
    def _generate_files(
        self,
        context: Dict[str, Any],
        output_dir: Union[str, Path],
        template_name: str
    ) -> None:
        """Generate code files using templates.
        
        Args:
            context: Template context
            output_dir: Output directory
            template_name: Template name/directory
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        template_path = Path(self.template_dir) / template_name
        
        if not template_path.exists():
            raise ValueError(f"Template directory not found: {template_path}")
        
        # Find all template files
        template_files = list(template_path.rglob("*.j2"))
        
        for template_file in template_files:
            # Get relative path from template directory
            rel_path = template_file.relative_to(template_path)
            
            # Remove .j2 extension
            output_file_path = output_path / str(rel_path)[:-3]
            
            # Create output directory if needed
            output_file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Load and render template
            template_rel_path = template_file.relative_to(self.template_dir)
            template = self.env.get_template(str(template_rel_path))
            
            # Render template with context
            rendered_content = template.render(**context)
            
            # Write to output file
            with open(output_file_path, 'w', encoding='utf-8') as f:
                f.write(rendered_content)
            
            print(f"Generated: {output_file_path}")
    
    def list_templates(self) -> List[str]:
        """List available templates.
        
        Returns:
            List of template names
        """
        template_path = Path(self.template_dir)
        if not template_path.exists():
            return []
        
        templates = []
        for item in template_path.iterdir():
            if item.is_dir():
                templates.append(item.name)
        
        return sorted(templates)
    
    # String conversion utilities
    @staticmethod
    def _to_snake_case(text: str) -> str:
        """Convert text to snake_case."""
        # Replace spaces and hyphens with underscores
        text = re.sub(r'[-\s]+', '_', str(text))
        # Insert underscores before uppercase letters
        text = re.sub(r'([a-z0-9])([A-Z])', r'\1_\2', text)
        return text.lower()
    
    @staticmethod
    def _to_camel_case(text: str) -> str:
        """Convert text to camelCase."""
        snake_case = CodeGenerator._to_snake_case(text)
        components = snake_case.split('_')
        return components[0] + ''.join(word.capitalize() for word in components[1:])
    
    @staticmethod
    def _to_pascal_case(text: str) -> str:
        """Convert text to PascalCase."""
        snake_case = CodeGenerator._to_snake_case(text)
        return ''.join(word.capitalize() for word in snake_case.split('_'))
    
    @staticmethod
    def _to_kebab_case(text: str) -> str:
        """Convert text to kebab-case."""
        return CodeGenerator._to_snake_case(text).replace('_', '-')
    
    def get_python_type(self, schema: Dict[str, Any]) -> str:
        """Convert OpenAPI schema type to Python type hint.
        
        Args:
            schema: OpenAPI schema definition
            
        Returns:
            Python type hint string
        """
        schema_type = schema.get('type', 'string')
        schema_format = schema.get('format', '')
        
        type_mapping = {
            'string': 'str',
            'integer': 'int',
            'number': 'float',
            'boolean': 'bool',
            'array': 'List',
            'object': 'Dict[str, Any]'
        }
        
        base_type = type_mapping.get(schema_type, 'Any')
        
        # Handle specific formats
        if schema_type == 'string':
            if schema_format in ['date', 'date-time']:
                base_type = 'datetime'
            elif schema_format == 'uuid':
                base_type = 'UUID'
        elif schema_type == 'array':
            items = schema.get('items', {})
            item_type = self.get_python_type(items)
            base_type = f'List[{item_type}]'
        
        # Handle nullable types
        if schema.get('nullable', False):
            base_type = f'Optional[{base_type}]'
        
        return base_type