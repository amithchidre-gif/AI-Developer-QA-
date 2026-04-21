"""
Resume project execution command.
"""

import click

from ..utils import (
    print_success, print_error, print_warning, print_info,
    load_controller, validate_plan_file, validate_state_path,
    handle_cli_error
)


@click.command()
@click.option('--state', '-s', default='.project-state', help='State directory path')
@click.pass_context
@handle_cli_error
def resume(ctx, state):
    """
    Resume paused project execution.

    Continues execution from the last paused state.
    """
    logger = ctx.obj['logger']
    quiet = ctx.obj['quiet']
    workspace = ctx.obj['workspace']

    # Resolve state path relative to workspace
    state = str(workspace / state)

    # Validate state path
    if not validate_state_path(state):
        return 1

    # Check if state file exists
    from pathlib import Path
    state_file = Path(state) / "project.json"
    if not state_file.exists():
        print_error(f"No project state found at: {state_file}")
        print_info("Use 'start' command to begin project execution")
        return 1

    logger.info(f"Resuming project execution from: {state_file}")

    try:
        # Load state to get plan path
        import json
        with open(state_file, 'r') as f:
            state_data = json.load(f)

        # Get plan path from state
        plan_path = state_data.get('plan_path')
        if not plan_path:
            print_error("Plan path not found in state. Cannot resume.")
            print_info("State file may be from an older version.")
            return 1

        if not Path(plan_path).exists():
            print_error(f"Plan file not found: {plan_path}")
            return 1

        if not quiet:
            print_info(f"Loading plan: {plan_path}")

        controller = load_controller(plan_path, state, 'INFO')

        # Initialize controller
        if not controller.initialize():
            print_error("Controller initialization failed")
            return 1

        # Check current status
        status = controller.get_status()
        if status['status'] in ['DONE', 'ERROR']:
            print_warning(f"Project has already completed (status: {status['status']})")
            if not click.confirm("Start fresh execution anyway?", default=False):
                return 0

        # Resume execution
        if not quiet:
            print_info("Resuming project execution...")

        if controller.start_execution():
            print_success("Project execution resumed successfully")
            logger.info("Project execution resumed")
            return 0
        else:
            print_error("Failed to resume execution")
            return 1

    except Exception as e:
        print_error(f"Failed to resume project: {e}")
        logger.error(f"Resume failed: {e}")
        return 1