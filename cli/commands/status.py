"""
Show project status command.
"""

import click
from pathlib import Path
import json

from ..utils import (
    print_success, print_error, print_warning, print_info,
    load_controller, validate_state_path, handle_cli_error
)


@click.command()
@click.option('--state', '-s', default='.project-state', help='State directory path')
@click.option('--watch', '-w', is_flag=True, help='Watch mode - continuously update status')
@click.option('--interval', '-i', default=2, type=int, help='Watch interval in seconds')
@click.pass_context
@handle_cli_error
def status(ctx, state, watch, interval):
    """
    Show current project status.

    Displays execution progress, current phase, and overall project state.
    """
    logger = ctx.obj['logger']
    quiet = ctx.obj['quiet']
    workspace = ctx.obj['workspace']
    json_output = ctx.obj['json']

    # Resolve state path relative to workspace
    state = str(workspace / state)

    # Validate state path
    if not validate_state_path(state):
        return 1

    # Check if state file exists
    state_file = Path(state) / "project.json"
    if not state_file.exists():
        if json_output:
            click.echo(json.dumps({"error": f"No project state found at: {state_file}"}, indent=2))
            return 1
        else:
            print_error(f"No project state found at: {state_file}")
            print_info("Use 'start' command to begin project execution")
            return 1

    if not json_output:
        logger.info(f"Loading project status from: {state_file}")

    try:
        # Load state directly from file
        with open(state_file, 'r') as f:
            state_data = json.load(f)

        if watch:
            # Watch mode - not supported with JSON output
            if json_output:
                click.echo(json.dumps({"error": "Watch mode not supported with JSON output"}, indent=2), err=True)
                return 1
            # Watch mode
            import time
            print_info("Watching project status (Ctrl+C to stop)...")
            try:
                while True:
                    _display_status(state_data, json_output, quiet)
                    time.sleep(interval)
                    # Reload state
                    with open(state_file, 'r') as f:
                        state_data = json.load(f)
            except KeyboardInterrupt:
                print_info("\nStopped watching")
        else:
            # Single status display
            _display_status(state_data, json_output, quiet)

        return 0

    except Exception as e:
        if json_output:
            click.echo(json.dumps({"error": f"Failed to load project status: {str(e)}"}, indent=2))
            return 1
        else:
            print_error(f"Failed to load project status: {e}")
            logger.error(f"Status loading failed: {e}")
            return 1


def _display_status(state_data, json_output, quiet):
    """Display project status."""
    if json_output:
        click.echo(json.dumps(state_data, indent=2))
        return

    if quiet:
        return

    # Extract status information
    project_id = state_data.get('project_id', 'Unknown')
    status = state_data.get('status', 'UNKNOWN')
    current_phase = state_data.get('current_phase')
    started_at = state_data.get('started_at')

    # Calculate progress
    phases = state_data.get('phases', {})
    total_tasks = sum(len(phase.get('tasks', {})) for phase in phases.values())
    completed_tasks = sum(
        len([t for t in phase.get('tasks', {}).values() if t.get('status') == 'DONE'])
        for phase in phases.values()
    )

    total_tests = sum(len(phase.get('tests', {})) for phase in phases.values())
    passed_tests = sum(
        len([t for t in phase.get('tests', {}).values() if t.get('status') == 'PASSED'])
        for phase in phases.values()
    )

    # Status colors
    status_color = {
        'PENDING': print_info,
        'RUNNING': print_warning,
        'DONE': print_success,
        'ERROR': print_error,
        'PAUSED': print_warning
    }.get(status, print_info)

    print_success(f"Project: {project_id}")
    status_color(f"Status: {status}")
    if current_phase:
        print_info(f"Current Phase: {current_phase}")

    if started_at:
        print_info(f"Started: {started_at}")

    # Progress
    if total_tasks > 0:
        progress_pct = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        print_info(f"Tasks: {completed_tasks}/{total_tasks} ({progress_pct:.1f}%)")

    if total_tests > 0:
        print_info(f"Tests: {passed_tests}/{total_tests} passed")

    # Phase details
    if phases:
        print_info("Phases:")
        for phase_id, phase_data in phases.items():
            phase_status = phase_data.get('status', 'UNKNOWN')
            phase_color = {
                'PENDING': print_info,
                'IN_PROGRESS': print_warning,
                'DONE': print_success,
                'ERROR': print_error
            }.get(phase_status, print_info)

            phase_tasks = len(phase_data.get('tasks', {}))
            completed_phase_tasks = len([t for t in phase_data.get('tasks', {}).values() if t.get('status') == 'DONE'])

            phase_color(f"  {phase_id}: {phase_status} ({completed_phase_tasks}/{phase_tasks} tasks)")