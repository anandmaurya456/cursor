# OpenAPI Code Generator

A flexible and extensible code generator that transforms OpenAPI specifications into client libraries, server stubs, and data models for various programming languages.

## Features

- 🔄 **Multiple Input Formats**: Supports JSON and YAML OpenAPI specifications
- 🌐 **Remote Specifications**: Load specifications from URLs
- 🐍 **Python Client Generation**: Generate fully-featured Python API clients
- 🎨 **Template-Based**: Extensible Jinja2 template system
- 🛠️ **CLI Interface**: Easy-to-use command-line interface
- ✅ **Validation**: Built-in OpenAPI specification validation
- 🔧 **Customizable**: Support for custom templates and configurations

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Install the package in development mode
pip install -e .
```

## Quick Start

### Basic Usage

Generate a Python client from an OpenAPI specification:

```bash
# From a local file
openapi-codegen examples/petstore.json

# From a URL
openapi-codegen https://api.example.com/openapi.json

# Specify output directory
openapi-codegen examples/petstore.json -o ./my-client
```

### Python API Usage

```python
from openapi_codegen import CodeGenerator

# Initialize the generator
generator = CodeGenerator()

# Generate code
generator.generate(
    spec_source="examples/petstore.json",
    output_dir="./generated-client",
    template_name="python_client"
)
```

### Using Generated Client

```python
# Import the generated client
from generated_client import PetstoreApiClient

# Initialize the client
client = PetstoreApiClient(
    base_url="https://petstore.example.com/api/v1",
    api_key="your-api-key"
)

# Use the client
pets = client.list_pets(limit=10)
pet = client.get_pet_by_id(pet_id=123)
new_pet = client.create_pet(data={
    "name": "Buddy",
    "status": "available"
})
```

## CLI Commands

### Generate Code

```bash
openapi-codegen [OPTIONS] SPEC_SOURCE
```

**Options:**
- `-o, --output`: Output directory (default: ./generated)
- `-t, --template`: Template to use (default: python_client)
- `--template-dir`: Custom template directory
- `--package-name`: Override package name
- `--author`: Author name for generated code
- `--author-email`: Author email
- `-v, --verbose`: Enable verbose output

### Validate Specification

```bash
openapi-codegen validate examples/petstore.json
```

### List Templates

```bash
openapi-codegen templates
```

## Templates

### Available Templates

- **python_client**: Generates a Python API client using requests and Pydantic

### Template Structure

Templates are organized in the `openapi_codegen/templates/` directory:

```
templates/
├── python_client/
│   ├── __init__.py.j2
│   ├── client.py.j2
│   ├── models.py.j2
│   └── exceptions.py.j2
```

### Custom Templates

You can create custom templates by:

1. Creating a new directory in `openapi_codegen/templates/`
2. Adding Jinja2 template files (`.j2` extension)
3. Using the available template variables

#### Template Variables

Templates have access to:

- `spec`: Full OpenAPI specification
- `info`: API information (title, version, description)
- `servers`: Server configurations
- `paths`: API endpoints
- `operations`: Parsed operations with metadata
- `models`: Data models from schemas
- `api_name`: Sanitized API name
- `api_version`: API version
- `base_url`: Primary server URL

#### Template Filters

Available Jinja2 filters:

- `snake_case`: Convert to snake_case
- `camel_case`: Convert to camelCase
- `pascal_case`: Convert to PascalCase
- `kebab_case`: Convert to kebab-case
- `upper_case`: Convert to UPPER_CASE
- `lower_case`: Convert to lower_case

## Generated Client Features

### Python Client

The generated Python client includes:

- **Type Hints**: Full type annotations using Pydantic models
- **Error Handling**: Structured exception hierarchy
- **Retry Logic**: Configurable retry strategy for failed requests
- **Authentication**: Built-in support for API key authentication
- **Validation**: Request/response validation using Pydantic
- **Documentation**: Auto-generated docstrings from OpenAPI descriptions

### Client Configuration

```python
client = PetstoreApiClient(
    base_url="https://api.example.com",
    api_key="your-api-key",
    timeout=30,
    retries=3
)
```

### Error Handling

```python
from generated_client.exceptions import (
    PetstoreApiHTTPError,
    PetstoreApiAuthenticationError,
    PetstoreApiNotFoundError
)

try:
    pet = client.get_pet_by_id(pet_id=999)
except PetstoreApiNotFoundError:
    print("Pet not found")
except PetstoreApiAuthenticationError:
    print("Invalid API key")
except PetstoreApiHTTPError as e:
    print(f"HTTP error: {e.status_code} - {e}")
```

## Development

### Project Structure

```
openapi-codegen/
├── openapi_codegen/           # Main package
│   ├── __init__.py           # Package initialization
│   ├── parser.py             # OpenAPI specification parser
│   ├── generator.py          # Code generator engine
│   ├── cli.py                # Command-line interface
│   └── templates/            # Code generation templates
│       └── python_client/    # Python client templates
├── examples/                 # Example specifications
│   └── petstore.json        # Sample OpenAPI spec
├── requirements.txt          # Python dependencies
├── setup.py                 # Package configuration
└── README.md                # This file
```

### Adding New Templates

1. Create a new directory in `openapi_codegen/templates/`
2. Add `.j2` template files
3. Use template variables and filters
4. Test with example specifications

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## Examples

See the `examples/` directory for sample OpenAPI specifications that you can use to test the generator.

## License

This project is licensed under the MIT License - see the LICENSE file for details.
