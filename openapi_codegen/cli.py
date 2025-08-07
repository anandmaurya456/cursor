"""
Command-line interface for OpenAPI Code Generator.
"""

import sys
from pathlib import Path
from typing import Optional
import click

from .generator import CodeGenerator


@click.command()
@click.argument('spec_source', type=str)
@click.option(
    '-o', '--output',
    type=click.Path(),
    default='./generated',
    help='Output directory for generated code (default: ./generated)'
)
@click.option(
    '-t', '--template',
    type=str,
    default='python_client',
    help='Template to use for code generation (default: python_client)'
)
@click.option(
    '--template-dir',
    type=click.Path(exists=True),
    help='Custom template directory'
)
@click.option(
    '--list-templates',
    is_flag=True,
    help='List available templates'
)
@click.option(
    '--package-name',
    type=str,
    help='Override package name for generated code'
)
@click.option(
    '--author',
    type=str,
    help='Author name for generated code'
)
@click.option(
    '--author-email',
    type=str,
    help='Author email for generated code'
)
@click.option(
    '-v', '--verbose',
    is_flag=True,
    help='Enable verbose output'
)
def main(
    spec_source: str,
    output: str,
    template: str,
    template_dir: Optional[str],
    list_templates: bool,
    package_name: Optional[str],
    author: Optional[str],
    author_email: Optional[str],
    verbose: bool
):
    """Generate code from OpenAPI specification.
    
    SPEC_SOURCE can be a local file path or a URL to an OpenAPI specification.
    
    Examples:
    
        # Generate Python client from local file
        openapi-codegen openapi.json
        
        # Generate with custom output directory
        openapi-codegen openapi.json -o ./my-client
        
        # Generate from URL
        openapi-codegen https://api.example.com/openapi.json
        
        # List available templates
        openapi-codegen --list-templates
    """
    try:
        # Initialize generator
        generator = CodeGenerator(template_dir=template_dir)
        
        # List templates if requested
        if list_templates:
            templates = generator.list_templates()
            if templates:
                click.echo("Available templates:")
                for tmpl in templates:
                    click.echo(f"  - {tmpl}")
            else:
                click.echo("No templates found.")
            return
        
        if not spec_source:
            click.echo("Error: SPEC_SOURCE is required when not listing templates.")
            sys.exit(1)
        
        # Prepare template variables
        template_vars = {}
        if package_name:
            template_vars['package_name'] = package_name
        if author:
            template_vars['author'] = author
        if author_email:
            template_vars['author_email'] = author_email
        
        # Generate code
        if verbose:
            click.echo(f"Loading OpenAPI specification from: {spec_source}")
            click.echo(f"Using template: {template}")
            click.echo(f"Output directory: {output}")
        
        generator.generate(
            spec_source=spec_source,
            output_dir=output,
            template_name=template,
            **template_vars
        )
        
        click.echo(f"Code generation completed successfully!")
        click.echo(f"Generated files are in: {Path(output).absolute()}")
        
    except FileNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        if verbose:
            import traceback
            traceback.print_exc()
        click.echo(f"Unexpected error: {e}", err=True)
        sys.exit(1)


@click.group()
def cli():
    """OpenAPI Code Generator CLI."""
    pass


@cli.command()
@click.argument('spec_source', type=str)
def validate(spec_source: str):
    """Validate an OpenAPI specification."""
    try:
        generator = CodeGenerator()
        spec = generator.load_spec(spec_source)
        
        click.echo("✅ OpenAPI specification is valid!")
        
        # Show basic info
        info = spec.get('info', {})
        click.echo(f"Title: {info.get('title', 'N/A')}")
        click.echo(f"Version: {info.get('version', 'N/A')}")
        click.echo(f"Description: {info.get('description', 'N/A')}")
        
        # Show paths count
        paths = spec.get('paths', {})
        click.echo(f"Endpoints: {len(paths)}")
        
        # Show schemas count
        components = spec.get('components', {})
        schemas = components.get('schemas', {})
        click.echo(f"Schemas: {len(schemas)}")
        
    except Exception as e:
        click.echo(f"❌ Invalid OpenAPI specification: {e}", err=True)
        sys.exit(1)


@cli.command()
def templates():
    """List available templates."""
    generator = CodeGenerator()
    templates = generator.list_templates()
    
    if templates:
        click.echo("Available templates:")
        for template in templates:
            click.echo(f"  - {template}")
    else:
        click.echo("No templates found.")


if __name__ == '__main__':
    main()