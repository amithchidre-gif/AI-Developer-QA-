"""
Initialize project command.
"""

import click
from pathlib import Path
from datetime import datetime

from ..utils import (
    print_success, print_error, print_warning, print_info,
    confirm_action, prompt_input, handle_cli_error, with_spinner
)


@click.command()
@click.option('--name', '-n', help='Project name')
@click.option('--description', '-d', help='Project description')
@click.option('--output', '-o', default='plans/project.yaml', help='Output plan file path')
@click.option('--template', help='Template to use for initialization')
@click.option('--interactive', '-i', is_flag=True, help='Interactive mode')
@click.pass_context
@handle_cli_error
def init_project(ctx, name, description, output, template, interactive):
    """
    Initialize a new AI project.

    Creates a project plan YAML file with the specified configuration.
    """
    logger = ctx.obj['logger']
    quiet = ctx.obj['quiet']
    workspace = ctx.obj['workspace']

    # Interactive mode for missing arguments
    if interactive:
        if not name:
            name = prompt_input("Project name", required=True)
        if not description:
            description = prompt_input("Project description")

    # Validate required arguments
    if not name:
        print_error("Project name is required. Use --name or --interactive")
        return 1

    # Resolve output path relative to workspace
    output_path = workspace / output

    # Create output directory
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Check if file already exists
    if output_path.exists():
        if not confirm_action(f"File {output} already exists. Overwrite?", default=False):
            print_info("Operation cancelled")
            return 0

    logger.info(f"Initializing project: {name}")

    # Create basic project structure
    project_data = {
        "project": {
            "name": name,
            "version": "1.0.0",
            "description": description or f"AI project: {name}",
            "repository": "",
        },
        "environment": {
            "dev_server": {
                "command": "npm run dev",
                "port": 3000,
                "ready_signal": "Ready"
            },
            "build": {
                "command": "npm run build",
                "required_for_test": True
            }
        },
        "phases": [
            {
                "id": "setup",
                "name": "Project Setup",
                "description": "Initialize project structure and dependencies",
                "depends_on": [],
                "completion_criteria": "all_tasks_done",
                "tasks": [
                    {
                        "id": "init-structure",
                        "name": "Initialize Project Structure",
                        "description": "Create basic project directories and files",
                        "assigned_agent": "copilot",
                        "assigned_model": "grok-fast",
                        "depends_on": [],
                        "acceptance_criteria": [
                            "Project structure created",
                            "Basic files exist"
                        ],
                        "files_to_create": [
                            "README.md",
                            "package.json"
                        ],
                        "estimated_complexity": "low",
                        "outputs": {
                            "expected_files": [
                                "README.md",
                                "package.json"
                            ]
                        }
                    }
                ],
                "tests": [
                    {
                        "id": "setup-smoke-test",
                        "name": "Setup Smoke Test",
                        "type": "smoke",
                        "test_file": "tests/setup.test.js",
                        "description": "Verify basic project setup",
                        "test_scenarios": [
                            "Project builds without errors",
                            "Basic files exist"
                        ],
                        "critical": True
                    }
                ]
            }
        ],
        "config": {
            "default_agent": "copilot",
            "model_assignment": {
                "low": "grok-fast",
                "medium": "sonnet-4.5",
                "high": "opus-4.5"
            },
            "retry": {
                "max_attempts": 3,
                "auto_fix_enabled": True,
                "auto_fix_types": ["syntax", "import", "type", "logic"]
            },
            "testing": {
                "playwright_config": {
                    "headless": True,
                    "browser": "chromium",
                    "timeout": 30000,
                    "viewport": {
                        "width": 1280,
                        "height": 720
                    }
                }
            },
            "notifications": {}
        },
        "metadata": {
            "created_at": datetime.now().isoformat(),
            "created_by": "bashai-controller",
            "last_modified": datetime.now().isoformat(),
            "schema_version": "1.0"
        }
    }

    # Write YAML file
    try:
        import yaml
        with open(output_path, 'w', encoding='utf-8') as f:
            yaml.dump(project_data, f, default_flow_style=False, sort_keys=False)

        if not quiet:
            print_success(f"Project plan created: {output}")
            print_info(f"Project: {name}")
            print_info(f"Description: {description or 'N/A'}")
            print_info(f"Phases: {len(project_data['phases'])}")
            print_info(f"Tasks: {sum(len(p['tasks']) for p in project_data['phases'])}")

        logger.info(f"Project plan created: {output_path}")
        return 0

    except Exception as e:
        print_error(f"Failed to create project plan: {e}")
        logger.error(f"Project initialization failed: {e}")
        return 1