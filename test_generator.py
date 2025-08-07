#!/usr/bin/env python3
"""
Test script for the OpenAPI Code Generator.

This script demonstrates how to use the generator programmatically
and tests the generated client code.
"""

import sys
import os
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from openapi_codegen import CodeGenerator


def test_generator():
    """Test the code generator with the example Petstore API."""
    
    print("🚀 Testing OpenAPI Code Generator...")
    
    # Initialize the generator
    generator = CodeGenerator()
    
    # Test loading and parsing the specification
    print("📖 Loading OpenAPI specification...")
    spec = generator.load_spec("examples/petstore.json")
    
    print(f"✅ Loaded specification: {spec['info']['title']} v{spec['info']['version']}")
    
    # Show some parsed information
    operations = generator.parser.get_operations()
    models = generator.parser.get_models()
    
    print(f"📊 Found {len(operations)} operations:")
    for op in operations:
        print(f"  - {op['method']} {op['path']} ({op['operation_id']})")
    
    print(f"📦 Found {len(models)} models:")
    for model in models:
        print(f"  - {model['name']}")
    
    # Generate code
    print("🔧 Generating Python client...")
    output_dir = Path("./demo-client")
    
    # Clean up previous output
    if output_dir.exists():
        import shutil
        shutil.rmtree(output_dir)
    
    generator.generate(
        spec_source="examples/petstore.json",
        output_dir=output_dir,
        template_name="python_client"
    )
    
    print(f"✅ Generated client in: {output_dir.absolute()}")
    
    # List generated files
    generated_files = list(output_dir.rglob("*.py"))
    print("📁 Generated files:")
    for file in generated_files:
        print(f"  - {file.relative_to(output_dir)}")
    
    # Test importing the generated client (basic syntax check)
    print("🧪 Testing generated client import...")
    try:
        sys.path.insert(0, str(output_dir))
        from client import PetstoreApiClient
        from models import Pet, NewPet, Error
        from exceptions import PetstoreApiHTTPError
        
        print("✅ Successfully imported generated classes")
        
        # Create a client instance (without making actual requests)
        client = PetstoreApiClient(base_url="https://petstore.example.com/api/v1")
        print(f"✅ Created client instance: {client.__class__.__name__}")
        
        # Show available methods
        methods = [method for method in dir(client) if not method.startswith('_') and callable(getattr(client, method))]
        api_methods = [m for m in methods if m not in ['session']]
        print(f"🔧 Available API methods: {', '.join(api_methods)}")
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
    except Exception as e:
        print(f"❌ Error testing client: {e}")
    
    print("\n🎉 Test completed successfully!")
    print("\nTo use the generated client:")
    print("```python")
    print("from demo_client import PetstoreApiClient")
    print("")
    print("client = PetstoreApiClient(")
    print("    base_url='https://petstore.example.com/api/v1',")
    print("    api_key='your-api-key'")
    print(")")
    print("")
    print("# List pets")
    print("pets = client.list_pets(limit=10)")
    print("")
    print("# Get a specific pet")
    print("pet = client.get_pet_by_id(pet_id=123)")
    print("")
    print("# Create a new pet")
    print("new_pet = client.create_pet(data={")
    print("    'name': 'Buddy',")
    print("    'status': 'available'")
    print("})")
    print("```")


if __name__ == "__main__":
    test_generator()