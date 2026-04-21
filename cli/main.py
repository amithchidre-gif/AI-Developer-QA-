#!/usr/bin/env python3
"""
AI Project Controller CLI

A command-line interface for managing AI project orchestration.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import click
from colorama import init as colorama_init

from .utils import setup_logging, get_logger
from .commands import init_project, start, test_only, status, resume, validate, list_presets
from .dashboard import dashboard

# Initialize colorama for cross-platform colored output
colorama_init(autoreset=True)


@click.group()
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging')
@click.option('--quiet', '-q', is_flag=True, help='Minimal output')
@click.option('--log-file', help='Log to file')
@click.option('--workspace', '-w', default='.', help='Workspace directory (default: current directory)')
@click.option('--json', is_flag=True, help='Output in JSON format (for status, validate, test-only commands)')
@click.version_option(version='1.0.0')
@click.pass_context
def cli(ctx, verbose, quiet, log_file, workspace, json):
    """
    AI Project Controller CLI

    Orchestrate AI agent project execution with comprehensive monitoring
    and testing capabilities.
    """
    # Validate workspace
    workspace_path = Path(workspace).resolve()
    if not workspace_path.exists():
        click.echo(f"Error: Workspace directory '{workspace}' does not exist", err=True)
        sys.exit(1)
    if not workspace_path.is_dir():
        click.echo(f"Error: Workspace path '{workspace}' is not a directory", err=True)
        sys.exit(1)
    
    # Setup logging
    log_level = 'DEBUG' if verbose else 'WARNING' if quiet else 'INFO'
    setup_logging(log_level, log_file)

    # Store context for subcommands
    ctx.ensure_object(dict)
    ctx.obj['verbose'] = verbose
    ctx.obj['quiet'] = quiet
    ctx.obj['workspace'] = workspace_path
    ctx.obj['logger'] = get_logger('cli')
    ctx.obj['json'] = json


# Register commands
cli.add_command(init_project.init_project)
cli.add_command(start.start)
cli.add_command(test_only.test_only)
cli.add_command(status.status)
cli.add_command(resume.resume)
cli.add_command(validate.validate)
cli.add_command(list_presets.list_presets)
cli.add_command(dashboard)


if __name__ == '__main__':
    cli()