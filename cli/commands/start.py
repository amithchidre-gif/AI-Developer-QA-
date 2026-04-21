"""
Start project execution command.
"""

import click
import time
from pathlib import Path

from ..utils import (
    print_success, print_error, print_warning, print_info,
    load_controller, validate_plan_file, validate_state_path,
    handle_cli_error, progress_bar
)


@click.command()
@click.option('--plan', '-p', help='Path to project plan YAML file')
@click.option('--preset', type=click.Choice(['web-app', 'api', 'test-only', 'regression']), help='Use a built-in preset')
@click.option('--project-name', help='Project name (required when using --preset)')
@click.option('--description', help='Project description')
@click.option('--port', default='3000', help='Port for dev server (default: 3000)')
@click.option('--state', '-s', default='.project-state', help='State directory path')
@click.option('--watch', '-w', is_flag=True, help='Watch mode - monitor progress')
@click.option('--async-mode', is_flag=True, help='Run in background (async)')
@click.option('--no-demo', is_flag=True, help='Run in real mode (disable demo simulation)')
@click.option('--events', is_flag=True, help='Stream JSON events to stdout')
@click.pass_context
@handle_cli_error
def start(ctx, plan, preset, project_name, description, port, state, watch, async_mode, no_demo, events):
    """
    Start project execution.

    Begins execution of the AI project orchestration plan.

    You can either provide a custom plan file with --plan, or use a built-in
    preset with --preset. When using presets, you must specify --project-name.

    Examples:
        # Using a custom plan
        python -m cli.main start --plan my-plan.yaml

        # Using a preset
        python -m cli.main start --preset web-app --project-name my-app

        # Using preset with custom options
        python -m cli.main start --preset api --project-name my-api \\
            --description "REST API for users" --port 8000
    """
    logger = ctx.obj['logger']
    quiet = ctx.obj['quiet']
    workspace = ctx.obj['workspace']

    # When events are enabled, redirect all output to stderr to avoid mixing with JSON
    if events:
        import logging
        import sys
        # Reconfigure root logger to use stderr
        root_logger = logging.getLogger()
        for handler in root_logger.handlers[:]:
            if hasattr(handler, 'stream') and handler.stream == sys.stdout:
                handler.stream = sys.stderr
                root_logger.removeHandler(handler)
                root_logger.addHandler(handler)

    # Use stderr for all print functions when events are enabled
    use_stderr = events

    # Resolve paths relative to workspace
    if plan:
        plan = str(workspace / plan)
    state = str(workspace / state)

    # Validate mutually exclusive options
    if plan and preset:
        print_error("Cannot specify both --plan and --preset. Use one or the other.")
        return 1
    if not plan and not preset:
        print_error("Must specify either --plan or --preset.")
        return 1

    # Validate preset options
    if preset:
        from controller.presets import PresetManager
        pm = PresetManager()
        
        # Check if preset exists
        available_presets = pm.list_presets()
        if preset not in available_presets:
            print_error(f"Unknown preset '{preset}'. Available presets: {', '.join(available_presets)}")
            return 1
        
        # Check required project name
        if not project_name:
            print_error("--project-name is required when using --preset")
            return 1
        
        # Validate preset
        if not pm.validate_preset(preset):
            print_error(f"Preset '{preset}' is invalid")
            return 1
        
        # Generate plan from preset
        variables = {
            'project_name': project_name,
            'description': description or f"A {preset} project",
            'port': port,
            'extension': 'tsx'    # Default extension
        }
        
        try:
            generated_plan = pm.generate_plan(preset, variables)
        except Exception as e:
            print_error(f"Failed to generate plan from preset: {e}")
            return 1
        
        # Save generated plan for reference
        import os
        state_path = Path(state)
        state_path.mkdir(parents=True, exist_ok=True)
        generated_plan_path = state_path / 'generated-plan.yaml'
        generated_plan.to_yaml(str(generated_plan_path))
        
        plan_data = generated_plan.dict()
        logger.info(f"Generated plan from preset '{preset}' saved to {generated_plan_path}")
    
    else:
        # Use provided plan file
        plan_data = plan

    # Validate inputs
    if isinstance(plan_data, str):
        if not validate_plan_file(plan_data):
            return 1
    # For dict plans (from presets), validation happens in load_controller

    if not validate_state_path(state):
        return 1

    logger.info(f"Starting project execution: {preset or 'custom plan'}")

    # Load controller
    try:
        demo_mode = not no_demo  # Default to demo mode unless --no-demo is specified
        controller = load_controller(plan_data, state, 'INFO', demo_mode=demo_mode, events=events)
    except Exception as e:
        print_error(f"Failed to load controller: {e}")
        return 1

    # Initialize controller
    if not quiet:
        print_info("Initializing controller...", err=use_stderr)

    if not controller.initialize():
        print_error("Controller initialization failed", err=True)
        return 1

    if not quiet:
        status = controller.get_status()
        print_success(f"Project loaded: {status['project_name']}", err=use_stderr)
        print_info(f"Tasks: {status['progress']['tasks_total']}", err=use_stderr)
        print_info(f"Tests: {status['progress']['tests_total']}", err=use_stderr)

    # Start execution
    if async_mode:
        # Start in background
        if not quiet:
            print_info("Starting execution in background...", err=use_stderr)

        if controller.start_execution():
            print_success("Execution started successfully", err=use_stderr)

            if watch:
                # Monitor progress
                if not quiet:
                    print_info("Monitoring progress (Ctrl+C to stop)...", err=use_stderr)

                try:
                    while True:
                        status = controller.get_status()
                        progress = status['progress']

                        if not quiet:
                            click.echo(f"\rProgress: {progress['tasks_completed']}/{progress['tasks_total']} tasks, "
                                     f"{progress['tests_passed']}/{progress['tests_total']} tests | "
                                     f"Status: {status['status']}", nl=False)

                        if status['status'] in ['DONE', 'ERROR']:
                            click.echo()  # New line
                            break

                        time.sleep(2)

                    if status['status'] == 'DONE':
                        print_success("Project completed successfully!", err=use_stderr)
                    else:
                        print_error(f"Project execution failed: {status['status']}", err=True)

                except KeyboardInterrupt:
                    print_warning("\nMonitoring stopped by user", err=True)
                    controller.stop_execution()

            return 0
        else:
            print_error("Failed to start execution", err=True)
            return 1

    else:
        # Execute synchronously
        if not quiet:
            print_info("Executing project synchronously...", err=use_stderr)

        if controller.execute_project():
            print_success("Project completed successfully!", err=use_stderr)
            return 0
        else:
            print_error("Project execution failed", err=True)
            return 1