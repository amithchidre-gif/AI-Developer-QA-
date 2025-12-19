#!/usr/bin/env python3
"""
Interactive wizard for initializing new AI projects.
"""

import os
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

from .utils import (
    print_success, print_error, print_warning, print_info, print_info,
    prompt_input, select_option, confirm_action
)


class ProjectWizard:
    """Interactive wizard for creating project plans."""

    def __init__(self):
        self.project_data = {}
        self.templates = self._load_templates()

    def _load_templates(self) -> Dict[str, Dict[str, Any]]:
        """Load available project templates."""
        templates = {
            "web-app": {
                "name": "Web Application",
                "description": "Full-stack web application with frontend and backend",
                "phases": [
                    {
                        "id": "setup",
                        "name": "Project Setup",
                        "description": "Initialize project structure and dependencies",
                        "tasks": [
                            {
                                "id": "init-frontend",
                                "name": "Initialize Frontend",
                                "description": "Set up React/Next.js frontend",
                                "agent": "copilot",
                                "complexity": "medium"
                            },
                            {
                                "id": "init-backend",
                                "name": "Initialize Backend",
                                "description": "Set up Node.js/Express backend",
                                "agent": "roo",
                                "complexity": "medium"
                            }
                        ]
                    },
                    {
                        "id": "development",
                        "name": "Core Development",
                        "description": "Implement main application features",
                        "tasks": [
                            {
                                "id": "auth-system",
                                "name": "Authentication System",
                                "description": "Implement user login and registration",
                                "agent": "copilot",
                                "complexity": "high"
                            },
                            {
                                "id": "database",
                                "name": "Database Setup",
                                "description": "Design and implement database schema",
                                "agent": "roo",
                                "complexity": "high"
                            }
                        ]
                    }
                ]
            },
            "cli-tool": {
                "name": "CLI Tool",
                "description": "Command-line interface application",
                "phases": [
                    {
                        "id": "setup",
                        "name": "Project Setup",
                        "description": "Initialize CLI project structure",
                        "tasks": [
                            {
                                "id": "init-cli",
                                "name": "Initialize CLI Structure",
                                "description": "Set up Click-based CLI application",
                                "agent": "copilot",
                                "complexity": "low"
                            }
                        ]
                    },
                    {
                        "id": "core-features",
                        "name": "Core Features",
                        "description": "Implement main CLI functionality",
                        "tasks": [
                            {
                                "id": "commands",
                                "name": "CLI Commands",
                                "description": "Implement CLI commands and options",
                                "agent": "roo",
                                "complexity": "medium"
                            }
                        ]
                    }
                ]
            },
            "library": {
                "name": "Python Library",
                "description": "Reusable Python package/library",
                "phases": [
                    {
                        "id": "setup",
                        "name": "Package Setup",
                        "description": "Initialize Python package structure",
                        "tasks": [
                            {
                                "id": "package-structure",
                                "name": "Package Structure",
                                "description": "Create proper Python package layout",
                                "agent": "copilot",
                                "complexity": "low"
                            }
                        ]
                    },
                    {
                        "id": "core-api",
                        "name": "Core API",
                        "description": "Implement main library functionality",
                        "tasks": [
                            {
                                "id": "api-design",
                                "name": "API Design",
                                "description": "Design clean, intuitive API",
                                "agent": "roo",
                                "complexity": "high"
                            }
                        ]
                    }
                ]
            }
        }
        return templates

    def run_wizard(self) -> Optional[Dict[str, Any]]:
        """Run the complete project initialization wizard."""
        print_success("🚀 AI Project Controller - Project Initialization Wizard")
        print_info("=" * 60)

        try:
            # Template selection
            template = self._select_template()
            if template:
                self._load_template(template)

            # Project details
            self._collect_project_details()

            # Phases and tasks
            self._collect_phases_and_tasks()

            # Preview and confirm
            if self._preview_and_confirm():
                return self.project_data
            else:
                print_info("Project creation cancelled")
                return None

        except KeyboardInterrupt:
            print_warning("\nWizard cancelled by user")
            return None
        except Exception as e:
            print_error(f"Wizard error: {e}")
            return None

    def _select_template(self) -> Optional[str]:
        """Select a project template."""
        print_info("\n📋 Available Templates:")
        for key, template in self.templates.items():
            print(f"  • {key}: {template['name']} - {template['description']}")

        print_info("  • custom: Start with empty project")

        choice = select_option(
            "\nSelect a template (or 'custom' for empty project)",
            list(self.templates.keys()) + ["custom"],
            default="custom"
        )

        return None if choice == "custom" else choice

    def _load_template(self, template_key: str):
        """Load a template into the project data."""
        template = self.templates[template_key]
        print_success(f"Loaded template: {template['name']}")

        # Copy template phases
        self.project_data["phases"] = template["phases"]

    def _collect_project_details(self):
        """Collect basic project information."""
        print_info("\n📝 Project Details")
        print_info("-" * 20)

        # Suggest project name from current directory
        current_dir = Path.cwd().name
        suggested_name = current_dir.replace("-", " ").replace("_", " ").title()

        name = prompt_input("Project name", default=suggested_name, required=True)
        description = prompt_input("Project description", required=True)
        repository = prompt_input("Repository URL (optional)")

        self.project_data.update({
            "project": {
                "name": name,
                "version": "1.0.0",
                "description": description,
                "repository": repository or "",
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
            }
        })

    def _collect_phases_and_tasks(self):
        """Collect phase and task information."""
        if "phases" not in self.project_data:
            self.project_data["phases"] = []

        print_info("\n🏗️  Project Phases")
        print_info("-" * 15)

        if self.project_data["phases"]:
            print_info("Loaded from template:")
            for phase in self.project_data["phases"]:
                print(f"  • {phase['name']} ({len(phase.get('tasks', []))} tasks)")
            print()

        # Ask if user wants to modify phases
        if not confirm_action("Use current phases?", default=True):
            self.project_data["phases"] = []
            self._create_phases()

        # Add configuration
        self._add_project_config()

    def _create_phases(self):
        """Create phases interactively."""
        num_phases = int(prompt_input("Number of phases", default="2", required=True))

        for i in range(num_phases):
            print_info(f"\nPhase {i+1}:")
            phase_name = prompt_input("Phase name", required=True)
            phase_desc = prompt_input("Phase description", required=True)

            phase_id = self._generate_id(phase_name)

            # Create tasks for this phase
            tasks = self._create_tasks_for_phase(phase_name)

            phase = {
                "id": phase_id,
                "name": phase_name,
                "description": phase_desc,
                "depends_on": [],
                "completion_criteria": "all_tasks_done",
                "tasks": tasks,
                "tests": []
            }

            self.project_data["phases"].append(phase)

    def _create_tasks_for_phase(self, phase_name: str) -> List[Dict[str, Any]]:
        """Create tasks for a phase."""
        num_tasks = int(prompt_input(f"Number of tasks for '{phase_name}'", default="2", required=True))
        tasks = []

        for i in range(num_tasks):
            print_info(f"\n  Task {i+1} for {phase_name}:")
            task_name = prompt_input("Task name", required=True)
            task_desc = prompt_input("Task description", required=True)

            # Agent selection
            agent = select_option(
                "Assign to agent",
                ["copilot", "roo", "manual"],
                default="copilot"
            )

            # Complexity
            complexity = select_option(
                "Complexity level",
                ["low", "medium", "high"],
                default="medium"
            )

            task_id = self._generate_id(task_name)

            task = {
                "id": task_id,
                "name": task_name,
                "description": task_desc,
                "assigned_agent": agent,
                "assigned_model": self._get_model_for_complexity(complexity),
                "depends_on": [],
                "acceptance_criteria": [
                    f"{task_name} completed successfully"
                ],
                "files_to_create": [],
                "estimated_complexity": complexity,
                "outputs": {
                    "expected_files": []
                }
            }

            tasks.append(task)

        return tasks

    def _add_project_config(self):
        """Add project configuration."""
        self.project_data["config"] = {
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
        }

        self.project_data["metadata"] = {
            "created_at": datetime.now().isoformat(),
            "created_by": "ai-project-controller-wizard",
            "last_modified": datetime.now().isoformat(),
            "schema_version": "1.0"
        }

    def _generate_id(self, name: str) -> str:
        """Generate a URL-safe ID from a name."""
        return name.lower().replace(" ", "-").replace("_", "-")

    def _get_model_for_complexity(self, complexity: str) -> str:
        """Get appropriate model for complexity level."""
        models = {
            "low": "grok-fast",
            "medium": "sonnet-4.5",
            "high": "opus-4.5"
        }
        return models.get(complexity, "grok-fast")

    def _preview_and_confirm(self) -> bool:
        """Preview the project plan and confirm creation."""
        print_info("\n📋 Project Preview")
        print_info("=" * 20)

        project = self.project_data["project"]
        print_success(f"Name: {project['name']}")
        print_info(f"Description: {project['description']}")
        print_info(f"Repository: {project.get('repository', 'N/A')}")
        print_info(f"Phases: {len(self.project_data['phases'])}")

        for i, phase in enumerate(self.project_data["phases"], 1):
            print_info(f"\n  Phase {i}: {phase['name']}")
            print_info(f"    Description: {phase['description']}")
            print_info(f"    Tasks: {len(phase['tasks'])}")

            for j, task in enumerate(phase["tasks"], 1):
                print_info(f"      {j}. {task['name']} ({task['assigned_agent']}, {task['estimated_complexity']})")

        print_info("\n" + "=" * 60)

        return confirm_action("Create this project plan?", default=True)


def run_wizard() -> Optional[Dict[str, Any]]:
    """Run the project initialization wizard."""
    wizard = ProjectWizard()
    return wizard.run_wizard()


if __name__ == "__main__":
    project_data = run_wizard()
    if project_data:
        print_success("Wizard completed successfully!")
        # In real usage, this would be saved by the calling command
    else:
        print_warning("Wizard cancelled")