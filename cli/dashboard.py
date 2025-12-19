#!/usr/bin/env python3
"""
Rich status dashboard for monitoring project execution.
"""

import click
from pathlib import Path

from .formatters import LiveDashboard
from .utils import validate_state_path, handle_cli_error


@click.command()
@click.option('--state', '-s', default='.project-state', help='State directory path')
@click.option('--watch', '-w', is_flag=True, help='Watch mode - continuously update')
@click.option('--interval', '-i', default=2, type=int, help='Watch interval in seconds')
@click.option('--detailed', '-d', is_flag=True, help='Show detailed view with all tasks and tests')
@click.pass_context
@handle_cli_error
def dashboard(ctx, state, watch, interval, detailed):
    """
    Rich status dashboard for project monitoring.

    Displays project execution status with progress bars, colors, and live updates.
    """
    logger = ctx.obj['logger']

    # Validate state path
    state_file = Path(state) / "project.json"
    if not validate_state_path(state):
        return 1

    if not state_file.exists():
        click.echo("No project state found. Use 'start' command to begin execution.")
        return 1

    logger.info(f"Starting dashboard for state: {state_file}")

    # Create dashboard
    dashboard = LiveDashboard(str(state_file), interval)

    if watch:
        click.echo("Starting live dashboard (Ctrl+C to stop)...")
        dashboard.watch()
    else:
        dashboard.show_once(detailed)

    return 0


# Integration with status command
def enhance_status_command():
    """Add dashboard option to status command."""
    # This would modify the status command to use the dashboard
    # For now, dashboard is a separate command
    pass


if __name__ == "__main__":
    dashboard()