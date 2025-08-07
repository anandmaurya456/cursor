"""
OpenAPI specification parser module.

This module handles parsing and validating OpenAPI specifications from JSON or YAML files.
"""

import json
import yaml
from pathlib import Path
from typing import Dict, Any, Union, List, Optional
from jsonschema import validate, ValidationError
import requests


class OpenAPIParser:
    """Parser for OpenAPI specifications."""
    
    def __init__(self):
        self.spec: Dict[str, Any] = {}
        self.version: str = ""
        
    def load_from_file(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Load OpenAPI specification from a file.
        
        Args:
            file_path: Path to the OpenAPI specification file (JSON or YAML)
            
        Returns:
            Parsed OpenAPI specification as a dictionary
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If the file format is invalid
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"OpenAPI specification file not found: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                if file_path.suffix.lower() in ['.yaml', '.yml']:
                    self.spec = yaml.safe_load(f)
                elif file_path.suffix.lower() == '.json':
                    self.spec = json.load(f)
                else:
                    # Try to parse as JSON first, then YAML
                    content = f.read()
                    try:
                        self.spec = json.loads(content)
                    except json.JSONDecodeError:
                        try:
                            self.spec = yaml.safe_load(content)
                        except yaml.YAMLError as e:
                            raise ValueError(f"Invalid file format. Could not parse as JSON or YAML: {e}")
        except Exception as e:
            raise ValueError(f"Error reading OpenAPI specification: {e}")
        
        self._validate_spec()
        self.version = self.spec.get('openapi', self.spec.get('swagger', ''))
        return self.spec
    
    def load_from_url(self, url: str) -> Dict[str, Any]:
        """Load OpenAPI specification from a URL.
        
        Args:
            url: URL to the OpenAPI specification
            
        Returns:
            Parsed OpenAPI specification as a dictionary
            
        Raises:
            requests.RequestException: If the URL cannot be fetched
            ValueError: If the response format is invalid
        """
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            content_type = response.headers.get('content-type', '').lower()
            
            if 'application/json' in content_type:
                self.spec = response.json()
            elif 'application/yaml' in content_type or 'text/yaml' in content_type:
                self.spec = yaml.safe_load(response.text)
            else:
                # Try to parse as JSON first, then YAML
                try:
                    self.spec = response.json()
                except json.JSONDecodeError:
                    try:
                        self.spec = yaml.safe_load(response.text)
                    except yaml.YAMLError as e:
                        raise ValueError(f"Invalid response format. Could not parse as JSON or YAML: {e}")
        except requests.RequestException as e:
            raise requests.RequestException(f"Error fetching OpenAPI specification from URL: {e}")
        except Exception as e:
            raise ValueError(f"Error parsing OpenAPI specification: {e}")
        
        self._validate_spec()
        self.version = self.spec.get('openapi', self.spec.get('swagger', ''))
        return self.spec
    
    def _validate_spec(self) -> None:
        """Validate the loaded OpenAPI specification.
        
        Raises:
            ValueError: If the specification is invalid
        """
        if not isinstance(self.spec, dict):
            raise ValueError("OpenAPI specification must be a dictionary")
        
        # Check for required fields
        if 'openapi' not in self.spec and 'swagger' not in self.spec:
            raise ValueError("Invalid OpenAPI specification: missing 'openapi' or 'swagger' field")
        
        if 'info' not in self.spec:
            raise ValueError("Invalid OpenAPI specification: missing 'info' field")
        
        if 'paths' not in self.spec:
            raise ValueError("Invalid OpenAPI specification: missing 'paths' field")
    
    def get_info(self) -> Dict[str, Any]:
        """Get API information from the specification."""
        return self.spec.get('info', {})
    
    def get_servers(self) -> List[Dict[str, Any]]:
        """Get server information from the specification."""
        return self.spec.get('servers', [])
    
    def get_paths(self) -> Dict[str, Any]:
        """Get all paths from the specification."""
        return self.spec.get('paths', {})
    
    def get_components(self) -> Dict[str, Any]:
        """Get components (schemas, responses, etc.) from the specification."""
        return self.spec.get('components', {})
    
    def get_schemas(self) -> Dict[str, Any]:
        """Get schema definitions from the specification."""
        components = self.get_components()
        return components.get('schemas', {})
    
    def get_operations(self) -> List[Dict[str, Any]]:
        """Get all operations from the specification.
        
        Returns:
            List of operations with their details
        """
        operations = []
        paths = self.get_paths()
        
        for path, path_item in paths.items():
            if isinstance(path_item, dict):
                for method, operation in path_item.items():
                    if method.lower() in ['get', 'post', 'put', 'patch', 'delete', 'head', 'options']:
                        if isinstance(operation, dict):
                            op_data = {
                                'path': path,
                                'method': method.upper(),
                                'operation_id': operation.get('operationId', f"{method}_{path}".replace('/', '_').replace('{', '').replace('}', '')),
                                'summary': operation.get('summary', ''),
                                'description': operation.get('description', ''),
                                'parameters': operation.get('parameters', []),
                                'request_body': operation.get('requestBody', {}),
                                'responses': operation.get('responses', {}),
                                'tags': operation.get('tags', []),
                                'security': operation.get('security', [])
                            }
                            operations.append(op_data)
        
        return operations
    
    def get_models(self) -> List[Dict[str, Any]]:
        """Get all data models from the specification.
        
        Returns:
            List of model definitions
        """
        models = []
        schemas = self.get_schemas()
        
        for name, schema in schemas.items():
            if isinstance(schema, dict):
                model_data = {
                    'name': name,
                    'type': schema.get('type', 'object'),
                    'properties': schema.get('properties', {}),
                    'required': schema.get('required', []),
                    'description': schema.get('description', ''),
                    'example': schema.get('example', None),
                    'enum': schema.get('enum', None)
                }
                models.append(model_data)
        
        return models